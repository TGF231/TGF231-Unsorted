"""
sped_file.py
============
Carrega, faz o parsing e organiza a estrutura hierárquica de um arquivo SPED.

Responsabilidades
-----------------
- Ler o arquivo em ISO-8859-1 (Latin-1) com tratamento robusto de erros.
- Quebrar cada linha em campos pelo delimitador '|'.
- Detectar automaticamente o tipo de SPED:
      'icms_ipi'      -> EFD ICMS/IPI   (C190 / C195 / E110)
      'contribuicoes' -> EFD Contribuições (M100 / M200 / M600 / C175)
- Construir a hierarquia pai/filho dos registros (registro de detalhe
  pertence ao último registro "pai" lido).
- Fazer o parsing do cabeçalho (registro 0000) de acordo com o modelo.

Desacoplamento
--------------
SpedFile NÃO importa PyQt6, Database nem SpedProcessor. Para o parsing do
cabeçalho ele aceita, opcionalmente, um *layout provider* (um objeto com o
método ``field_index_map(model, register)`` — papel cumprido por Database),
mas funciona mesmo sem ele, usando mapas internos de fallback. Isso o torna
testável de forma totalmente independente.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from datetime import datetime
from typing import Iterable, Iterator, Optional, Protocol


# --------------------------------------------------------------------------- #
# Tipagem opcional do provedor de layout (duck typing — sem import de Database)
# --------------------------------------------------------------------------- #
class LayoutProvider(Protocol):
    def field_index_map(self, sped_type: str, register: str) -> dict[str, int]:
        ...


# --------------------------------------------------------------------------- #
# Estruturas de dados
# --------------------------------------------------------------------------- #
@dataclass
class SpedRecord:
    """Uma linha do arquivo SPED já tokenizada."""
    register: str               # ex.: 'C170'
    fields: list[str]           # resultado do split('|') (posição 0 é '')
    line_number: int            # linha original (1-based)
    raw: str                    # linha original sem o '\n'
    parent: Optional["SpedRecord"] = None
    children: list["SpedRecord"] = field(default_factory=list)

    def get(self, index: int, default: str = "") -> str:
        """Acesso seguro a um campo pelo índice do split."""
        if 0 <= index < len(self.fields):
            return self.fields[index]
        return default

    def to_line(self) -> str:
        """Reconstrói a linha no formato SPED (|a|b|c|)."""
        return "|".join(self.fields)


@dataclass
class SpedHeader:
    """Cabeçalho parseado a partir do registro 0000."""
    empresa: str = ""
    versao_layout: str = ""
    data_inicio: str = ""       # DDMMYYYY (como no arquivo)
    data_fim: str = ""
    data_modificacao: str = ""  # derivada do mtime do arquivo
    cnpj: str = ""
    uf: str = ""

    @staticmethod
    def fmt_data(ddmmyyyy: str) -> str:
        """Converte 'DDMMYYYY' em 'DD/MM/YYYY' (ou devolve original)."""
        if ddmmyyyy and len(ddmmyyyy) == 8 and ddmmyyyy.isdigit():
            return f"{ddmmyyyy[0:2]}/{ddmmyyyy[2:4]}/{ddmmyyyy[4:8]}"
        return ddmmyyyy


# --------------------------------------------------------------------------- #
# Classe principal
# --------------------------------------------------------------------------- #
class SpedFile:
    """Representa um arquivo SPED carregado em memória."""

    ENCODING = "ISO-8859-1"

    # Registros que sinalizam cada modelo (usados na detecção automática).
    _MARKERS_55 = {"C190", "C195", "E110", "E100"}
    _MARKERS_65 = {"M100", "M200", "M600", "M210", "C175"}

    # Fallback de índices do registro 0000 (caso não haja LayoutProvider).
    _HEADER_FALLBACK = {
        "icms_ipi": {"COD_VER": 2, "DT_INI": 4, "DT_FIN": 5, "NOME": 6,
                     "CNPJ": 7, "UF": 9},
        "contribuicoes": {"COD_VER": 2, "DT_INI": 6, "DT_FIN": 7, "NOME": 8,
                          "CNPJ": 9, "UF": 10},
    }

    def __init__(self, layout_provider: Optional[LayoutProvider] = None) -> None:
        self.layout_provider = layout_provider
        self.path: Optional[str] = None
        self.records: list[SpedRecord] = []
        self.sped_type: Optional[str] = None  # 'icms_ipi' | 'contribuicoes'
        self.header: SpedHeader = SpedHeader()
        self._index: dict[str, list[SpedRecord]] = {}  # register -> registros

    # ------------------------------------------------------------------ #
    # Carregamento
    # ------------------------------------------------------------------ #
    def load(self, path: str) -> None:
        """Lê e faz o parsing completo do arquivo no caminho informado."""
        if not path or not os.path.isfile(path):
            raise FileNotFoundError(f"Arquivo não encontrado: {path!r}")

        self.path = path
        self.records.clear()
        self._index.clear()

        try:
            with open(path, "r", encoding=self.ENCODING, newline="") as fh:
                raw_lines = fh.read().splitlines()
        except UnicodeDecodeError as exc:
            # Fallback tolerante: substitui bytes inválidos sem abortar.
            with open(path, "r", encoding=self.ENCODING,
                      errors="replace", newline="") as fh:
                raw_lines = fh.read().splitlines()
            # Registra o problema, mas não interrompe o MVP.
            print(f"[SpedFile] Aviso de encoding: {exc}")

        self._parse(raw_lines)
        self.sped_type = self._detect_type()
        self.header = self._parse_header()

    # ------------------------------------------------------------------ #
    # Parsing + hierarquia
    # ------------------------------------------------------------------ #
    def _parse(self, raw_lines: Iterable[str]) -> None:
        """Tokeniza linhas e monta a relação pai/filho.

        Regra de hierarquia (pragmática para o MVP): um registro de
        "detalhe" (que não termina em 001/990/999 e não é de bloco) é
        filho do último registro "âncora" lido. Âncoras típicas: 0000,
        C100, etc. Mantemos uma pilha simples baseada em prefixos comuns.
        """
        # Registros considient "pais" naturais quando aparecem.
        anchor_registers = {"0000", "C100", "C500", "D100", "D500"}
        current_anchor: Optional[SpedRecord] = None

        for i, line in enumerate(raw_lines, start=1):
            if not line:
                continue
            fields = line.split("|")
            # Linha válida começa e termina com '|', então fields[0] == ''.
            if len(fields) < 2:
                continue
            register = fields[1].strip()
            if not register:
                continue

            rec = SpedRecord(register=register, fields=fields,
                             line_number=i, raw=line)

            # Atualiza âncora atual quando encontra um registro pai.
            if register in anchor_registers:
                current_anchor = rec
            elif current_anchor is not None and register not in ("9999", "9900"):
                # Liga registros de detalhe à âncora vigente, quando o
                # layout marca esse registro como filho dela.
                if self._is_child_of(register, current_anchor.register):
                    rec.parent = current_anchor
                    current_anchor.children.append(rec)

            self.records.append(rec)
            self._index.setdefault(register, []).append(rec)

    def _is_child_of(self, register: str, parent_register: str) -> bool:
        """Consulta o layout (se houver) para decidir relação pai/filho."""
        if self.layout_provider is None or self.sped_type is None:
            # Heurística de fallback: itens C1xx pertencem a C100.
            if parent_register == "C100" and register.startswith("C1"):
                return True
            return False
        try:
            rows = self.layout_provider.field_index_map(self.sped_type, register)
        except Exception:
            return False
        return bool(rows)

    # ------------------------------------------------------------------ #
    # Detecção de modelo
    # ------------------------------------------------------------------ #
    def _detect_type(self) -> str:
        """Detecta 'icms_ipi' (EFD ICMS/IPI) ou 'contribuicoes'."""
        present = set(self._index.keys())
        if present & self._MARKERS_65:
            return "contribuicoes"
        if present & self._MARKERS_55:
            return "icms_ipi"
        # Desempate pelo 0000: EFD ICMS/IPI tem COD_FIN na posição 3
        # como dígito único e DT_INI já na posição 4 (8 dígitos).
        rec0 = self._index.get("0000", [None])[0]
        if rec0 is not None:
            pos4 = rec0.get(4)
            if len(pos4) == 8 and pos4.isdigit():
                return "icms_ipi"
        return "contribuicoes"

    # ------------------------------------------------------------------ #
    # Cabeçalho
    # ------------------------------------------------------------------ #
    def _header_index_map(self) -> dict[str, int]:
        """Obtém o mapa de índices do 0000 (via layout ou fallback)."""
        stype = self.sped_type or "contribuicoes"
        if self.layout_provider is not None:
            try:
                m = self.layout_provider.field_index_map(stype, "0000")
                if m:
                    return m
            except Exception:
                pass
        return self._HEADER_FALLBACK[stype]

    def _parse_header(self) -> SpedHeader:
        recs = self._index.get("0000")
        if not recs:
            return SpedHeader()
        rec = recs[0]
        m = self._header_index_map()

        h = SpedHeader(
            empresa=rec.get(m.get("NOME", -1)),
            versao_layout=rec.get(m.get("COD_VER", -1)),
            data_inicio=rec.get(m.get("DT_INI", -1)),
            data_fim=rec.get(m.get("DT_FIN", -1)),
            cnpj=rec.get(m.get("CNPJ", -1)),
            uf=rec.get(m.get("UF", -1)),
        )
        # "Data de modificação": o registro 0000 não a contém; usamos o
        # mtime do arquivo como interpretação prática para o MVP.
        if self.path and os.path.isfile(self.path):
            ts = datetime.fromtimestamp(os.path.getmtime(self.path))
            h.data_modificacao = ts.strftime("%d/%m/%Y %H:%M:%S")
        return h

    # ------------------------------------------------------------------ #
    # Consulta / utilidades
    # ------------------------------------------------------------------ #
    @property
    def total_records(self) -> int:
        return len(self.records)

    def count_by_register(self) -> dict[str, int]:
        return {reg: len(lst) for reg, lst in self._index.items()}

    def iter_register(self, register: str) -> Iterator[SpedRecord]:
        yield from self._index.get(register, [])

    def type_label(self) -> str:
        return {"icms_ipi": "EFD ICMS/IPI",
                "contribuicoes": "EFD Contribuições"}.get(
            self.sped_type or "", "Desconhecido")

    # ------------------------------------------------------------------ #
    # Gravação
    # ------------------------------------------------------------------ #
    def save(self, path: str) -> None:
        """Grava o arquivo (estado atual dos registros) em ISO-8859-1."""
        with open(path, "w", encoding=self.ENCODING, newline="") as fh:
            for rec in self.records:
                fh.write(rec.to_line() + "\r\n")


if __name__ == "__main__":
    # Teste isolado contra os arquivos de exemplo (se existirem).
    import glob
    for f in glob.glob("/mnt/user-data/uploads/SPED_*.txt"):
        sf = SpedFile()
        sf.load(f)
        print("=" * 60)
        print("Arquivo :", os.path.basename(f))
        print("Modelo  :", sf.type_label())
        print("Registros total:", sf.total_records)
        print("Empresa :", sf.header.empresa)
        print("Versao  :", sf.header.versao_layout)
        print("Periodo :", SpedHeader.fmt_data(sf.header.data_inicio),
              "a", SpedHeader.fmt_data(sf.header.data_fim))
        print("Modificacao:", sf.header.data_modificacao)
