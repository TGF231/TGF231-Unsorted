"""model.py — Lógica de negócio (camada Model do MVC).

Esta versão substitui os três métodos hardcoded antigos
(contar_c100 / extrair_c170 / extrair_c190 com leitura de arquivo
duplicada em cada um) por um motor genérico (SpedParser + LayoutSped),
mas MANTÉM os mesmos nomes de método que o control.py já chama — então
a troca é "drop-in": o Controller e a View não precisam saber que por
dentro a lógica mudou.

Mudanças importantes em relação ao código original:
- Encoding corrigido para latin-1 (leiaute SPED é, por definição,
  ISO-8859-1; o código original lia como utf-8 com errors="ignore",
  o que pode corromper acentos silenciosamente).
- A escrita do .xlsx (antes feita dentro do Controller) agora é
  responsabilidade do Model (exportar_xlsx) — corrige a violação de
  MVC apontada na revisão.
- validar_arquivo agora é efetivamente chamado antes de processar.
- Suporta múltiplos leiautes (ICMS/IPI, Contribuições, ou qualquer
  outro JSON colocado em layouts/) através do mesmo código.
"""
import os
from pathlib import Path

import pandas as pd

from layout import LayoutSped
from parser import SpedParser, SpedFormatError
from repository import RegistroRepository

BASE_DIR = Path(__file__).resolve().parent
LAYOUTS_DIR = BASE_DIR / "layouts"
CONFIG_PATH = BASE_DIR / "config" / "registros_customizados.json"

ENCODING_SPED = "latin-1"


class SpedModel:
    def __init__(self, nome_layout="icms_ipi"):
        self.repository = RegistroRepository(CONFIG_PATH)
        self.nome_layout = None
        self.layout = None
        self.parser = None
        self.trocar_layout(nome_layout)

    # ---- gestão de leiaute ----
    def trocar_layout(self, nome_layout):
        """Carrega um leiaute diferente (ex.: 'icms_ipi' <-> 'contribuicoes').
        Aplica também qualquer registro customizado salvo no repositório."""
        caminho = LAYOUTS_DIR / f"{nome_layout}.json"
        if not caminho.exists():
            raise FileNotFoundError(f"Leiaute '{nome_layout}' não encontrado em {LAYOUTS_DIR}.")
        layout = LayoutSped.carregar_de_arquivo(caminho)
        layout.mesclar(self.repository.listar())
        self.nome_layout = nome_layout
        self.layout = layout
        self.parser = SpedParser(layout)

    @staticmethod
    def listar_layouts_disponiveis():
        return sorted(p.stem for p in LAYOUTS_DIR.glob("*.json"))

    def registrar_novo_tipo(self, codigo, campos, pai, chave_agrupamento=None):
        """Persiste um novo tipo de registro e o disponibiliza imediatamente
        no leiaute atual, sem precisar reiniciar a aplicação."""
        self.repository.adicionar_registro(codigo, campos, pai, chave_agrupamento)
        self.layout.mesclar(self.repository.listar())

    # ---- utilidades ----
    @staticmethod
    def validar_arquivo(caminho):
        if not caminho or not os.path.exists(caminho):
            raise FileNotFoundError("Arquivo SPED não encontrado.")
        return caminho

    def validar_formato_sped(self, caminho):
        self.validar_arquivo(caminho)
        self.parser.validar_arquivo_sped(caminho, encoding=ENCODING_SPED)

    # ---- API genérica (recomendada para qualquer registro novo) ----
    def extrair_registros(self, caminho, codigos, codigo_pai_filtro=None,
                           campo_filtro=None, valor_filtro=None):
        """Extrai, em uma única passada pelo arquivo, todos os `codigos`
        pedidos. Retorna {codigo: (DataFrame|None, quantidade|None, orfaos)}."""
        self.validar_arquivo(caminho)
        filtro = None
        if valor_filtro is not None and codigo_pai_filtro and campo_filtro:
            filtro = (codigo_pai_filtro, campo_filtro, valor_filtro)

        resultados, orfaos = self.parser.extrair(caminho, codigos, filtro=filtro, encoding=ENCODING_SPED)

        saida = {}
        for codigo in codigos:
            linhas = resultados.get(codigo, [])
            qtd_orfaos = orfaos.get(codigo, 0)
            if not linhas:
                saida[codigo] = (None, None, qtd_orfaos)
                continue
            defn = self.layout.get(codigo)
            nomes_chave = self.parser._chaves_propagadas(defn.pai) if defn.pai else []
            colunas = list(nomes_chave) + list(defn.campos)
            # protege contra linhas com mais/menos campos do que o catálogo prevê
            tam_max = max(len(linha) for linha in linhas)
            if tam_max > len(colunas):
                colunas = colunas + [f"CAMPO_EXTRA_{i + 1}" for i in range(tam_max - len(colunas))]
            for linha in linhas:
                while len(linha) < len(colunas):
                    linha.append("")
            df = pd.DataFrame(linhas, columns=colunas)
            saida[codigo] = (df, len(df), qtd_orfaos)
        return saida

    def exportar_xlsx(self, df, caminho_saida):
        """Escrita do resultado em disco — responsabilidade de negócio,
        por isso vive no Model (antes estava, incorretamente, no Controller)."""
        if len(df) > 1_048_000:
            raise ValueError(
                f"O resultado tem {len(df)} linhas, próximo do limite do Excel "
                f"(1.048.576). Considere exportar em CSV ou particionar o resultado."
            )
        df.to_excel(caminho_saida, index=False)
        return caminho_saida

    # ---- API de compatibilidade (mesmos nomes que control.py já chama) ----
    def contar_c100(self, caminho):
        self.validar_arquivo(caminho)
        return self.parser.contar_registro_raiz(caminho, "C100", "IND_OPER", encoding=ENCODING_SPED)

    def extrair_c170(self, caminho, cod_filtro=None):
        resultado = self.extrair_registros(
            caminho, ["C170"],
            codigo_pai_filtro="C100", campo_filtro="IND_OPER", valor_filtro=cod_filtro,
        )
        df, qtd, _orfaos = resultado["C170"]
        return df, qtd

    def extrair_c190(self, caminho, cod_filtro=None):
        if self.layout.get("C190") is None:
            # leiaute atual (ex.: Contribuições) não tem C190 — não é um erro,
            # apenas esse registro não existe nesse leiaute.
            return None, None
        resultado = self.extrair_registros(
            caminho, ["C190"],
            codigo_pai_filtro="C100", campo_filtro="IND_OPER", valor_filtro=cod_filtro,
        )
        df, qtd, _orfaos = resultado["C190"]
        return df, qtd
