"""parser.py — Motor genérico de leitura de arquivos SPED.

Substitui os métodos hardcoded contar_c100 / extrair_c170 / extrair_c190
por um único caminho de código, parametrizado por um LayoutSped.

Características:
- Lê o arquivo UMA única vez e extrai, simultaneamente, todos os tipos de
  registro pedidos (evita reabrir/reler o arquivo do disco a cada operação).
- Suporta hierarquia de N níveis: qualquer registro pode servir de "pai"
  para outro, não apenas C100 — o contexto de cada registro encontrado é
  guardado e fica disponível para os registros abaixo dele no arquivo.
- Suporta mais de um campo de chave de agrupamento (ex.: SER + NUM_DOC).
- Reporta registros "órfãos" (filho encontrado antes de qualquer pai
  válido) em vez de descartá-los silenciosamente.
- Não depende de pandas/PyQt — pode ser testado isoladamente (ver
  testar_parsers.py), só com a biblioteca padrão do Python.
"""
import logging
from collections import defaultdict

logger = logging.getLogger(__name__)


class SpedFormatError(Exception):
    """Levantado quando o arquivo não parece ser um SPED válido."""


class SpedParser:
    def __init__(self, layout):
        self.layout = layout

    # ---- utilidades internas ----
    def _tokenizar(self, linha):
        linha = linha.rstrip("\r\n")
        if not linha.startswith("|"):
            return None
        campos = linha.split("|")
        if campos and campos[0] == "":
            campos = campos[1:]
        if campos and campos[-1] == "":
            campos = campos[:-1]
        return campos or None

    def _mapear_valores(self, defn, valores):
        return {
            nome: (valores[i] if i < len(valores) else "")
            for i, nome in enumerate(defn.campos)
        }

    def _chaves_propagadas(self, codigo_pai):
        defn_pai = self.layout.get(codigo_pai)
        return list(defn_pai.chave_agrupamento) if defn_pai else []

    # ---- validação ----
    def validar_arquivo_sped(self, caminho, encoding="latin-1"):
        """Confere que a primeira linha não vazia é o registro de abertura
        |0000|...|. Lança SpedFormatError se não for."""
        with open(caminho, "r", encoding=encoding, errors="strict") as f:
            for linha in f:
                linha = linha.strip()
                if not linha:
                    continue
                if not linha.startswith("|0000|"):
                    raise SpedFormatError(
                        "O arquivo selecionado não parece ser um SPED válido "
                        "(a primeira linha deveria ser o registro |0000|)."
                    )
                return
        raise SpedFormatError("Arquivo vazio.")

    # ---- extração genérica ----
    def extrair(self, caminho, codigos_desejados, filtro=None, encoding="latin-1"):
        """
        Lê o arquivo uma única vez e extrai todos os códigos pedidos.

        codigos_desejados: lista/iterável de códigos de registro a coletar
                            (ex.: ["C170", "C190"]).
        filtro: tupla opcional (codigo_registro_pai, nome_campo, valor_esperado).
                Ex.: ("C100", "IND_OPER", "0") só mantém filhos diretos de
                C100 cujo C100 correspondente tinha IND_OPER == "0".
        encoding: leiautes SPED são, por definição, latin-1 (ISO-8859-1).

        Retorna: (resultados, orfaos)
            resultados: {codigo: [ [valores_chave..., valores_proprios...], ... ]}
            orfaos:     {codigo: quantidade de linhas descartadas por falta de pai}
        """
        codigos_desejados = set(codigos_desejados)
        resultados = defaultdict(list)
        orfaos = defaultdict(int)
        contexto = {}  # {codigo_registro: dict_de_valores_mapeados_por_nome}

        with open(caminho, "r", encoding=encoding, errors="strict") as f:
            for num_linha, linha in enumerate(f, start=1):
                campos = self._tokenizar(linha)
                if not campos:
                    continue
                codigo = campos[0]
                defn = self.layout.get(codigo)
                if defn is None:
                    continue  # registro fora do layout carregado (ignorado, não é erro)

                valores = campos[1:]

                if defn.pai is not None and codigo in codigos_desejados:
                    ctx_pai = contexto.get(defn.pai)
                    if ctx_pai is None:
                        orfaos[codigo] += 1
                        logger.warning(
                            "Registro %s órfão na linha %d (sem %s anterior).",
                            codigo, num_linha, defn.pai,
                        )
                    else:
                        passa_filtro = True
                        if filtro is not None:
                            cod_pai_filtro, nome_campo_filtro, valor_esperado = filtro
                            if defn.pai == cod_pai_filtro and ctx_pai.get(nome_campo_filtro) != valor_esperado:
                                passa_filtro = False
                        if passa_filtro:
                            chave = [ctx_pai.get(nome) for nome in self._chaves_propagadas(defn.pai)]
                            resultados[codigo].append(chave + valores)

                # Sempre atualiza o contexto deste registro — assim ele pode
                # servir de "pai" para outro registro mais abaixo no arquivo
                # (suporta hierarquia de mais de 2 níveis, ex. C100 -> C170 -> C171).
                contexto[codigo] = self._mapear_valores(defn, valores)

        return dict(resultados), dict(orfaos)

    def contar_registro_raiz(self, caminho, codigo_raiz, campo_indicador, encoding="latin-1"):
        """Conta ocorrências de um registro raiz (ex.: C100), separando por
        um campo indicador binário (ex.: IND_OPER: 0=entrada, 1=saída)."""
        defn = self.layout.get(codigo_raiz)
        if defn is None:
            raise KeyError(f"Registro raiz '{codigo_raiz}' não está definido no layout '{self.layout.nome}'.")
        idx_campo = defn.indice_campo(campo_indicador)
        total = entradas = saidas = 0
        with open(caminho, "r", encoding=encoding, errors="strict") as f:
            for linha in f:
                campos = self._tokenizar(linha)
                if not campos or campos[0] != codigo_raiz:
                    continue
                valores = campos[1:]
                if idx_campo < len(valores):
                    total += 1
                    if valores[idx_campo] == "0":
                        entradas += 1
                    elif valores[idx_campo] == "1":
                        saidas += 1
        return total, entradas, saidas
