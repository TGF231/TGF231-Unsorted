"""layout.py — Camada de definição de leiautes SPED.

Carrega catálogos de registros (quais campos cada registro possui, qual é
seu registro pai e qual chave de agrupamento usar para repassar aos
filhos) a partir de arquivos JSON.

Isso desacopla completamente "o que é um registro C170" (dados, em JSON)
de "como ler um arquivo .txt linha a linha" (código, em parser.py).
Adicionar um novo registro, ou um novo leiaute inteiro, deixa de exigir
qualquer alteração neste arquivo ou no parser — só um novo JSON.
"""
import json
from pathlib import Path
from typing import Optional


class RegistroDefinicao:
    """Descreve um único tipo de registro SPED (ex.: C100, C170, C190)."""

    def __init__(self, codigo, campos, pai=None, chave_agrupamento=None):
        self.codigo = codigo
        # Nomes dos campos, na ordem em que aparecem no arquivo, SEM contar
        # a posição 0 (que é sempre o código do registro, ex. "C100").
        self.campos = list(campos)
        # Código do registro pai, ou None se este registro for "raiz"
        # (não depende de nenhum outro registro para existir, ex. C100).
        self.pai = pai
        # Nomes de campos DESTE registro que devem ser repassados para os
        # registros filhos como "chave de agrupamento" (pode ser mais de
        # um campo, ex.: ["SER", "NUM_DOC"]).
        self.chave_agrupamento = list(chave_agrupamento or [])

    def indice_campo(self, nome_campo):
        try:
            return self.campos.index(nome_campo)
        except ValueError:
            raise KeyError(
                f"Campo '{nome_campo}' não existe na definição do registro "
                f"{self.codigo}. Campos disponíveis: {self.campos}"
            )

    def __repr__(self):
        return f"RegistroDefinicao({self.codigo!r}, pai={self.pai!r}, campos={len(self.campos)})"


class LayoutSped:
    """Catálogo completo de registros de um leiaute (ex.: 'icms_ipi', 'contribuicoes')."""

    def __init__(self, nome, registros: dict):
        self.nome = nome
        self.registros = registros  # {codigo: RegistroDefinicao}

    @classmethod
    def carregar_de_arquivo(cls, caminho_json):
        with open(caminho_json, "r", encoding="utf-8") as f:
            dados = json.load(f)
        return cls.carregar_de_dict(dados)

    @classmethod
    def carregar_de_dict(cls, dados: dict):
        registros = {}
        for codigo, defn in dados.get("registros", {}).items():
            registros[codigo] = RegistroDefinicao(
                codigo=codigo,
                campos=defn.get("campos", []),
                pai=defn.get("pai"),
                chave_agrupamento=defn.get("chave_agrupamento", []),
            )
        return cls(nome=dados.get("layout", "sem_nome"), registros=registros)

    def mesclar(self, registros_extra: dict):
        """Acrescenta/sobrescreve registros customizados (ex.: vindos do
        RegistroRepository) por cima dos registros embutidos no JSON."""
        for codigo, defn in registros_extra.items():
            self.registros[codigo] = RegistroDefinicao(
                codigo=codigo,
                campos=defn.get("campos", []),
                pai=defn.get("pai"),
                chave_agrupamento=defn.get("chave_agrupamento", []),
            )

    def get(self, codigo) -> Optional[RegistroDefinicao]:
        return self.registros.get(codigo)

    def registros_raiz(self):
        return [r for r in self.registros.values() if r.pai is None]

    def filhos_de(self, codigo_pai):
        return [r for r in self.registros.values() if r.pai == codigo_pai]
