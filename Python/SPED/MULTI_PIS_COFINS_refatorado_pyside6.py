
from __future__ import annotations

import os
import sys
from dataclasses import dataclass, field
from datetime import date, datetime
from pathlib import Path
from typing import Callable, Dict, Iterable, List, Optional, Sequence, Set, Tuple

try:
    from PySide6.QtCore import Qt, QDate
    from PySide6.QtGui import QAction, QCloseEvent
    from PySide6.QtWidgets import (
        QApplication,
        QCheckBox,
        QComboBox,
        QDateEdit,
        QFileDialog,
        QFormLayout,
        QGroupBox,
        QHBoxLayout,
        QLabel,
        QLineEdit,
        QMainWindow,
        QMessageBox,
        QPushButton,
        QPlainTextEdit,
        QRadioButton,
        QSizePolicy,
        QVBoxLayout,
        QWidget,
        QButtonGroup,
    )
except ImportError as exc:  # pragma: no cover
    raise SystemExit(
        "PySide6 não está instalado. Instale com: pip install PySide6"
    ) from exc


# ============================================================
# UTILITÁRIOS
# ============================================================

def safe_strip(value: object) -> str:
    return "" if value is None else str(value).strip()


def safe_float(value: object, default: float = 0.0) -> float:
    text = safe_strip(value)
    if not text:
        return default
    try:
        return float(text.replace(",", "."))
    except ValueError:
        return default


def safe_int(value: object, default: Optional[int] = None) -> Optional[int]:
    text = safe_strip(value)
    if not text:
        return default
    try:
        return int(text)
    except ValueError:
        return default


def fmt_float(value: float, decimals: int = 2) -> str:
    return f"{value:.{decimals}f}"


def fmt_aliq(value: float) -> str:
    return f"{value:.4f}"


def parse_number_pattern(text: str) -> Set[int]:
    """
    Interpreta padrões como "1-200,300".
    """
    text = safe_strip(text)
    if not text:
        return set()

    numbers: Set[int] = set()
    for part in text.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            try:
                start, end = part.split("-", 1)
                a = int(start)
                b = int(end)
                if a <= b:
                    numbers.update(range(a, b + 1))
                else:
                    numbers.update(range(b, a + 1))
            except ValueError:
                continue
        else:
            try:
                numbers.add(int(part))
            except ValueError:
                continue
    return numbers


def parse_str_set(text: str) -> Set[str]:
    text = safe_strip(text)
    if not text:
        return set()
    return {item.strip() for item in text.split(",") if item.strip()}


def parse_float_set(text: str) -> Set[float]:
    text = safe_strip(text)
    if not text:
        return set()
    result: Set[float] = set()
    for item in text.split(","):
        item = item.strip()
        if not item:
            continue
        try:
            result.add(float(item.replace(",", ".")))
        except ValueError:
            continue
    return result


def parse_sped_date(text: str) -> Optional[date]:
    text = safe_strip(text)
    if not text:
        return None
    for fmt in ("%d%m%Y", "%d/%m/%Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(text, fmt).date()
        except ValueError:
            continue
    return None


def parse_sped_dt_from_c100(fields: Sequence[str], index: int) -> Optional[date]:
    if index >= len(fields):
        return None
    return parse_sped_date(fields[index])


def line_to_fields(line: str) -> List[str]:
    parts = line.rstrip("\n").split("|")
    if len(parts) >= 3 and parts[0] == "":
        return parts[1:-1]
    return []


def fields_to_line(fields: Sequence[str]) -> str:
    return "|" + "|".join("" if f is None else str(f) for f in fields) + "|"


def first_non_empty(values: Iterable[str]) -> str:
    for value in values:
        if safe_strip(value):
            return safe_strip(value)
    return ""


def file_modified_at(path: Path) -> Optional[datetime]:
    try:
        return datetime.fromtimestamp(path.stat().st_mtime)
    except OSError:
        return None


# ============================================================
# MODELOS
# ============================================================

@dataclass
class Record:
    raw: str
    fields: List[str]

    def reg(self) -> str:
        return self.fields[0] if self.fields else ""

    def to_line(self) -> str:
        return fields_to_line(self.fields)


@dataclass
class Document:
    c100_idx: int
    c170: List[int] = field(default_factory=list)
    c175: List[int] = field(default_factory=list)
    c190: List[int] = field(default_factory=list)
    others: List[int] = field(default_factory=list)


@dataclass
class SpedMetadata:
    sped_type: str = "Indefinido"
    company_name: str = ""
    period_start: Optional[date] = None
    period_end: Optional[date] = None
    source_path: str = ""
    modified_at: Optional[datetime] = None


@dataclass
class FilterConfig:
    movement: str = "Ambos"   # Entrada / Saída / Ambos
    date_enabled: bool = False
    date_type: str = "Emissão"  # Emissão / Entrada-Saída
    use_range: bool = False
    specific_date: Optional[date] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    num_doc_text: str = ""
    model_55: bool = False
    model_65: bool = False
    serie_text: str = ""
    cfop_text: str = ""
    cod_prod_text: str = ""
    ncm_text: str = ""

    def describe(self) -> str:
        pieces: List[str] = []

        pieces.append(f"Movimento: {self.movement}")
        if self.date_enabled:
            if self.use_range:
                ini = self.start_date.strftime("%d/%m/%Y") if self.start_date else "início livre"
                fim = self.end_date.strftime("%d/%m/%Y") if self.end_date else "fim livre"
                pieces.append(f"Data: {self.date_type} | Período {ini} até {fim}")
            else:
                dt = self.specific_date.strftime("%d/%m/%Y") if self.specific_date else "não definida"
                pieces.append(f"Data: {self.date_type} | Específica {dt}")
        else:
            pieces.append("Data: desativada")

        if self.num_doc_text.strip():
            pieces.append(f"Nº Doc: {self.num_doc_text.strip()}")
        models = []
        if self.model_55:
            models.append("55")
        if self.model_65:
            models.append("65")
        if models:
            pieces.append("Modelo: " + ",".join(models))
        if self.serie_text.strip():
            pieces.append(f"Série: {self.serie_text.strip()}")
        if self.cfop_text.strip():
            pieces.append(f"CFOP: {self.cfop_text.strip()}")
        if self.cod_prod_text.strip():
            pieces.append(f"Cód. Produto: {self.cod_prod_text.strip()}")
        if self.ncm_text.strip():
            pieces.append(f"NCM: {self.ncm_text.strip()}")

        return " | ".join(pieces)


@dataclass
class CorrectionConfig:
    cst_filter: Set[str] = field(default_factory=set)
    cst_dest: str = ""
    pis_filter: Set[float] = field(default_factory=set)
    pis_dest: Optional[float] = None
    cofins_filter: Set[float] = field(default_factory=set)
    cofins_dest: Optional[float] = None
    recalc_totalizers: bool = True

    def has_any(self) -> bool:
        return bool(
            (self.cst_filter and self.cst_dest)
            or (self.pis_filter and self.pis_dest is not None)
            or (self.cofins_filter and self.cofins_dest is not None)
        )


# ============================================================
# MOTOR SPED
# ============================================================

class SpedRepository:
    def __init__(self) -> None:
        self.path: Optional[Path] = None
        self.records: List[Record] = []
        self.documents: List[Document] = []
        self.metadata: SpedMetadata = SpedMetadata()
        self.loaded: bool = False

    def load(self, path: str) -> None:
        p = Path(path)
        self.path = p

        data = self._read_lines(p)
        self.records = []
        for line in data:
            line = line.strip("\r\n")
            if not line.startswith("|"):
                continue
            fields = line_to_fields(line)
            if fields:
                self.records.append(Record(raw=line, fields=fields))

        self.documents = self._build_documents()
        self.metadata = self._extract_metadata()
        self.loaded = True

    def _read_lines(self, path: Path) -> List[str]:
        for encoding in ("latin-1", "utf-8"):
            try:
                with path.open("r", encoding=encoding) as fh:
                    return fh.readlines()
            except UnicodeDecodeError:
                continue
        with path.open("r", encoding="latin-1", errors="replace") as fh:
            return fh.readlines()

    def _build_documents(self) -> List[Document]:
        docs: List[Document] = []
        i = 0
        while i < len(self.records):
            reg = self.records[i].reg()
            if reg == "C100":
                doc = Document(c100_idx=i)
                i += 1
                while i < len(self.records):
                    child_reg = self.records[i].reg()
                    if child_reg == "C100":
                        break
                    if child_reg == "C170":
                        doc.c170.append(i)
                    elif child_reg == "C175":
                        doc.c175.append(i)
                    elif child_reg == "C190":
                        doc.c190.append(i)
                    else:
                        doc.others.append(i)
                    i += 1
                docs.append(doc)
            else:
                i += 1
        return docs

    def rebuild_documents(self) -> None:
        self.documents = self._build_documents()

    def _extract_metadata(self) -> SpedMetadata:
        meta = SpedMetadata()
        meta.source_path = str(self.path) if self.path else ""
        meta.modified_at = file_modified_at(self.path) if self.path else None

        # Header 0000
        header = next((r.fields for r in self.records if r.reg() == "0000"), None)
        if header:
            # Layout clássico: 0000|cod_ver|cod_fin|dt_ini|dt_fin|nome|...
            meta.period_start = parse_sped_date(header[3]) if len(header) > 3 else None
            meta.period_end = parse_sped_date(header[4]) if len(header) > 4 else None
            meta.company_name = safe_strip(header[5]) if len(header) > 5 else ""

        meta.sped_type = self.detect_sped_type()
        return meta

    def detect_sped_type(self) -> str:
        regs = {record.reg() for record in self.records}
        contrib_markers = {"M100", "M200", "M210", "M600", "M610", "F100", "F500"}

        if regs & contrib_markers:
            return "Contribuições (PIS/COFINS)"
        if "C100" in regs or "C170" in regs or "C190" in regs:
            return "ICMS/IPI"
        return "Indefinido"

    def save(self, path: str) -> None:
        p = Path(path)
        with p.open("w", encoding="latin-1", newline="\n") as fh:
            for record in self.records:
                fh.write(record.to_line() + "\n")

    def doc_bounds(self, doc: Document) -> Tuple[int, int]:
        indices = [doc.c100_idx] + doc.c170 + doc.c175 + doc.c190 + doc.others
        return min(indices), max(indices)

    def doc_last_child_index(self, doc: Document, include_totalizers: bool = False) -> int:
        indices = [doc.c100_idx] + doc.c170 + doc.others
        if include_totalizers:
            indices += doc.c175 + doc.c190
        return max(indices)

    def get_document_snapshot(self, doc: Document) -> List[Record]:
        start, end = self.doc_bounds(doc)
        return self.records[start:end + 1]

    def replace_document_section(self, doc: Document, new_records: List[Record]) -> None:
        start, end = self.doc_bounds(doc)
        self.records[start:end + 1] = new_records
        self.rebuild_documents()


# ============================================================
# REGRAS DE PROCESSAMENTO
# ============================================================

class SpedProcessor:
    @staticmethod
    def _get_field(fields: Sequence[str], idx: int, default: str = "") -> str:
        return fields[idx] if idx < len(fields) else default

    @staticmethod
    def correct_cst(fields: List[str], cst_filter: Set[str], cst_dest: str) -> bool:
        changed = False
        if not (cst_filter and cst_dest):
            return False

        # compatibilidade com o arquivo original (C170 com dois campos CST)
        for idx in (5, 10):
            value = SpedProcessor._get_field(fields, idx, "")
            if safe_strip(value) in cst_filter:
                fields[idx] = cst_dest
                changed = True
        return changed

    @staticmethod
    def correct_pis_aliq(fields: List[str], aliq_filter: Set[float], aliq_dest: Optional[float]) -> bool:
        if not (aliq_filter and aliq_dest is not None):
            return False
        value = safe_float(SpedProcessor._get_field(fields, 7, ""))
        if value in aliq_filter:
            fields[7] = fmt_aliq(aliq_dest)
            return True
        return False

    @staticmethod
    def correct_cofins_aliq(fields: List[str], aliq_filter: Set[float], aliq_dest: Optional[float]) -> bool:
        if not (aliq_filter and aliq_dest is not None):
            return False
        value = safe_float(SpedProcessor._get_field(fields, 12, ""))
        if value in aliq_filter:
            fields[12] = fmt_aliq(aliq_dest)
            return True
        return False

    @staticmethod
    def recalc_item_values(fields: List[str]) -> bool:
        changed = False

        # PIS
        bc_pis = safe_float(SpedProcessor._get_field(fields, 6, ""))
        aliq_pis = safe_float(SpedProcessor._get_field(fields, 7, ""))
        if len(fields) > 9:
            fields[9] = fmt_float(bc_pis * aliq_pis / 100.0)
            changed = True

        # COFINS
        bc_cof = safe_float(SpedProcessor._get_field(fields, 11, ""))
        aliq_cof = safe_float(SpedProcessor._get_field(fields, 12, ""))
        if len(fields) > 14:
            fields[14] = fmt_float(bc_cof * aliq_cof / 100.0)
            changed = True

        return changed

    @staticmethod
    def adjust_base(fields: List[str]) -> bool:
        """
        Ajusta base de cálculo com base no valor da operação e ICMS.
        """
        try:
            vl_opr = safe_float(SpedProcessor._get_field(fields, 16, ""))
            vl_icms = safe_float(SpedProcessor._get_field(fields, 19, ""))
        except Exception:
            return False

        new_base = vl_opr - vl_icms if vl_icms != 0 else vl_opr
        changed = False

        if len(fields) > 6:
            fields[6] = fmt_float(new_base)
            changed = True
        if len(fields) > 11:
            fields[11] = fmt_float(new_base)
            changed = True

        # Recalcula tributos derivados
        SpedProcessor.recalc_item_values(fields)
        return changed

    @staticmethod
    def rebuild_totalizers_for_document(
        repo: SpedRepository,
        doc: Document,
        recalc_c175: bool = True,
        recalc_c190: bool = True,
    ) -> None:
        """
        Recalcula totalizadores após alterações nos C170.
        Mantém os registros independentes e atualiza qualquer totalizador presente.
        """
        # Remove totalizadores antigos, do fim para o início
        remove_indices = sorted(set(doc.c175 + doc.c190), reverse=True)
        for idx in remove_indices:
            del repo.records[idx]

        # Após deleção, reconstruir docs para recalcular índices com segurança
        repo.rebuild_documents()
        doc = next((d for d in repo.documents if d.c100_idx == doc.c100_idx), doc)

        insert_pos = repo.doc_last_child_index(doc, include_totalizers=False) + 1

        new_records: List[Record] = []
        if recalc_c175 and doc.c170:
            new_records.extend(SpedProcessor._build_c175(repo, doc))
        if recalc_c190 and doc.c170:
            new_records.extend(SpedProcessor._build_c190(repo, doc))

        if not new_records:
            return

        repo.records[insert_pos:insert_pos] = new_records
        repo.rebuild_documents()

    @staticmethod
    def _group_rows(repo: SpedRepository, doc: Document) -> List[List[str]]:
        rows: List[List[str]] = []
        for idx in doc.c170:
            if idx < 0 or idx >= len(repo.records):
                continue
            rows.append(repo.records[idx].fields)
        return rows

    @staticmethod
    def _build_c175(repo: SpedRepository, doc: Document) -> List[Record]:
        groups: Dict[Tuple[str, str, str, str, str], Dict[str, float | str]] = {}

        for fields in SpedProcessor._group_rows(repo, doc):
            cfop = SpedProcessor._get_field(fields, 4, "")
            cst_pis = SpedProcessor._get_field(fields, 5, "")
            cst_cof = SpedProcessor._get_field(fields, 10, "")
            aliq_pis = SpedProcessor._get_field(fields, 7, "")
            aliq_cof = SpedProcessor._get_field(fields, 12, "")
            key = (cfop, cst_pis, cst_cof, aliq_pis, aliq_cof)

            if key not in groups:
                groups[key] = {
                    "vl_opr": 0.0,
                    "vl_desc": 0.0,
                    "vl_bc_pis": 0.0,
                    "vl_pis": 0.0,
                    "vl_bc_cof": 0.0,
                    "vl_cof": 0.0,
                    "quant_bc_pis": 0.0,
                    "quant_bc_cof": 0.0,
                    "cod_cta": SpedProcessor._get_field(fields, 15, ""),
                }

            groups[key]["vl_opr"] += safe_float(SpedProcessor._get_field(fields, 16, ""))
            groups[key]["vl_desc"] += safe_float(SpedProcessor._get_field(fields, 17, ""))
            groups[key]["vl_bc_pis"] += safe_float(SpedProcessor._get_field(fields, 6, ""))
            groups[key]["vl_pis"] += safe_float(SpedProcessor._get_field(fields, 9, ""))
            groups[key]["vl_bc_cof"] += safe_float(SpedProcessor._get_field(fields, 11, ""))
            groups[key]["vl_cof"] += safe_float(SpedProcessor._get_field(fields, 14, ""))
            groups[key]["quant_bc_pis"] += safe_float(SpedProcessor._get_field(fields, 8, ""))
            groups[key]["quant_bc_cof"] += safe_float(SpedProcessor._get_field(fields, 13, ""))
            groups[key]["cod_cta"] = first_non_empty([groups[key]["cod_cta"], SpedProcessor._get_field(fields, 15, "")])

        result: List[Record] = []
        for (cfop, cst_pis, cst_cof, aliq_pis, aliq_cof), vals in groups.items():
            row = [
                "C175",
                cst_pis,
                cst_cof,
                cfop,
                fmt_float(float(vals["vl_opr"])),
                fmt_float(float(vals["vl_desc"])),
                fmt_float(float(vals["vl_bc_pis"])),
                aliq_pis,
                fmt_float(float(vals["quant_bc_pis"]), 6) if float(vals["quant_bc_pis"]) else "0",
                fmt_float(float(vals["vl_pis"])),
                fmt_float(float(vals["vl_bc_cof"])),
                aliq_cof,
                fmt_float(float(vals["quant_bc_cof"]), 6) if float(vals["quant_bc_cof"]) else "0",
                fmt_float(float(vals["vl_cof"])),
                str(vals["cod_cta"]),
            ]
            result.append(Record(raw=fields_to_line(row), fields=row))
        return result

    @staticmethod
    def _build_c190(repo: SpedRepository, doc: Document) -> List[Record]:
        groups: Dict[Tuple[str, str, str, str, str], Dict[str, float | str]] = {}

        for fields in SpedProcessor._group_rows(repo, doc):
            # Mantém a mesma lógica do arquivo original para não quebrar o fluxo legado
            cst_pis = SpedProcessor._get_field(fields, 5, "")
            cst_cof = SpedProcessor._get_field(fields, 10, "")
            cfop = SpedProcessor._get_field(fields, 4, "")
            aliq_pis = SpedProcessor._get_field(fields, 7, "")
            aliq_cof = SpedProcessor._get_field(fields, 12, "")
            key = (cst_pis, cst_cof, cfop, aliq_pis, aliq_cof)

            if key not in groups:
                groups[key] = {
                    "vl_opr": 0.0,
                    "vl_desc": 0.0,
                    "vl_bc_pis": 0.0,
                    "vl_pis": 0.0,
                    "vl_bc_cof": 0.0,
                    "vl_cof": 0.0,
                    "cod_cta": SpedProcessor._get_field(fields, 15, ""),
                }

            groups[key]["vl_opr"] += safe_float(SpedProcessor._get_field(fields, 16, ""))
            groups[key]["vl_desc"] += safe_float(SpedProcessor._get_field(fields, 17, ""))
            groups[key]["vl_bc_pis"] += safe_float(SpedProcessor._get_field(fields, 6, ""))
            groups[key]["vl_pis"] += safe_float(SpedProcessor._get_field(fields, 9, ""))
            groups[key]["vl_bc_cof"] += safe_float(SpedProcessor._get_field(fields, 11, ""))
            groups[key]["vl_cof"] += safe_float(SpedProcessor._get_field(fields, 14, ""))
            groups[key]["cod_cta"] = first_non_empty([groups[key]["cod_cta"], SpedProcessor._get_field(fields, 15, "")])

        result: List[Record] = []
        for (cst_pis, cst_cof, cfop, aliq_pis, aliq_cof), vals in groups.items():
            row = [
                "C190",
                cst_pis,
                cst_cof,
                cfop,
                fmt_float(float(vals["vl_opr"])),
                fmt_float(float(vals["vl_desc"])),
                fmt_float(float(vals["vl_bc_pis"])),
                aliq_pis,
                fmt_float(float(vals["vl_pis"])),
                fmt_float(float(vals["vl_bc_cof"])),
                aliq_cof,
                fmt_float(float(vals["vl_cof"])),
                str(vals["cod_cta"]),
            ]
            result.append(Record(raw=fields_to_line(row), fields=row))
        return result


# ============================================================
# INTERFACE PYSide6
# ============================================================

class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Corretor SPED PIS/COFINS")
        self.resize(1280, 820)

        self.repo = SpedRepository()
        self.filters = FilterConfig()
        self.corrections = CorrectionConfig()

        self._build_ui()
        self._connect_signals()
        self._update_filter_summary()
        self._update_metadata_panel()

    # ---------------- UI ----------------
    def _build_ui(self) -> None:
        central = QWidget(self)
        self.setCentralWidget(central)

        root = QVBoxLayout(central)

        # Arquivos
        file_box = QGroupBox("Arquivos")
        file_layout = QFormLayout(file_box)

        self.ed_source = QLineEdit()
        self.ed_dest = QLineEdit()
        self.btn_browse_source = QPushButton("Procurar...")
        self.btn_browse_dest = QPushButton("Procurar...")
        self.btn_load = QPushButton("Carregar")
        self.btn_save = QPushButton("Salvar no destino")

        def wrap(layout: QHBoxLayout) -> QWidget:
            widget = QWidget()
            layout.setContentsMargins(0, 0, 0, 0)
            widget.setLayout(layout)
            return widget

        row_source = QHBoxLayout()
        row_source.addWidget(self.ed_source)
        row_source.addWidget(self.btn_browse_source)
        row_source.addWidget(self.btn_load)

        row_dest = QHBoxLayout()
        row_dest.addWidget(self.ed_dest)
        row_dest.addWidget(self.btn_browse_dest)
        row_dest.addWidget(self.btn_save)

        file_layout.addRow("Origem:", wrap(row_source))
        file_layout.addRow("Destino:", wrap(row_dest))

        root.addWidget(file_box)

        # Resumo
        meta_box = QGroupBox("Resumo do arquivo")
        meta_layout = QVBoxLayout(meta_box)
        self.lbl_meta = QLabel("Nenhum arquivo carregado.")
        self.lbl_meta.setWordWrap(True)
        self.lbl_meta.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        meta_layout.addWidget(self.lbl_meta)
        root.addWidget(meta_box)

        # Painel central
        body = QHBoxLayout()
        root.addLayout(body, stretch=1)

        # Filtros
        left_box = QGroupBox("Filtros do documento")
        left_layout = QVBoxLayout(left_box)

        self.cmb_movement = QComboBox()
        self.cmb_movement.addItems(["Ambos", "Entrada", "Saída"])

        self.chk_date = QCheckBox("Aplicar filtro de data")
        self.cmb_date_type = QComboBox()
        self.cmb_date_type.addItems(["Emissão", "Entrada/Saída"])
        self.rb_specific = QRadioButton("Específica")
        self.rb_range = QRadioButton("Período")
        self.rb_specific.setChecked(True)
        self.date_group = QButtonGroup(self)
        self.date_group.addButton(self.rb_specific)
        self.date_group.addButton(self.rb_range)

        self.dt_specific = QDateEdit()
        self.dt_specific.setCalendarPopup(True)
        self.dt_specific.setDisplayFormat("dd/MM/yyyy")
        self.dt_specific.setDate(QDate.currentDate())

        self.dt_start = QDateEdit()
        self.dt_start.setCalendarPopup(True)
        self.dt_start.setDisplayFormat("dd/MM/yyyy")
        self.dt_start.setDate(QDate.currentDate())

        self.dt_end = QDateEdit()
        self.dt_end.setCalendarPopup(True)
        self.dt_end.setDisplayFormat("dd/MM/yyyy")
        self.dt_end.setDate(QDate.currentDate())

        self.ed_num_doc = QLineEdit()
        self.chk_model_55 = QCheckBox("55")
        self.chk_model_65 = QCheckBox("65")
        self.ed_serie = QLineEdit()
        self.ed_cfop = QLineEdit()
        self.ed_cod_prod = QLineEdit()
        self.ed_ncm = QLineEdit()

        form_filters = QFormLayout()

        def wrap(layout: QHBoxLayout) -> QWidget:
            widget = QWidget()
            layout.setContentsMargins(0, 0, 0, 0)
            widget.setLayout(layout)
            return widget

        form_filters.addRow("Tipo mov.:", self.cmb_movement)

        row_date_enable = QHBoxLayout()
        row_date_enable.addWidget(self.chk_date)
        row_date_enable.addStretch(1)
        form_filters.addRow("", wrap(row_date_enable))

        form_filters.addRow("Tipo data:", self.cmb_date_type)

        row_date_mode = QHBoxLayout()
        row_date_mode.addWidget(self.rb_specific)
        row_date_mode.addWidget(self.rb_range)
        row_date_mode.addStretch(1)
        form_filters.addRow("Modo:", wrap(row_date_mode))

        row_specific = QHBoxLayout()
        row_specific.addWidget(self.dt_specific)
        row_specific.addStretch(1)
        form_filters.addRow("Data específica:", wrap(row_specific))

        row_range = QHBoxLayout()
        row_range.addWidget(QLabel("De:"))
        row_range.addWidget(self.dt_start)
        row_range.addWidget(QLabel("Até:"))
        row_range.addWidget(self.dt_end)
        row_range.addStretch(1)
        form_filters.addRow("Período:", wrap(row_range))

        form_filters.addRow("Nº Doc:", self.ed_num_doc)

        row_model = QHBoxLayout()
        row_model.addWidget(self.chk_model_55)
        row_model.addWidget(self.chk_model_65)
        row_model.addStretch(1)
        form_filters.addRow("Modelo:", wrap(row_model))

        form_filters.addRow("Série:", self.ed_serie)
        form_filters.addRow("CFOP:", self.ed_cfop)
        form_filters.addRow("Cód. Produto:", self.ed_cod_prod)
        form_filters.addRow("NCM:", self.ed_ncm)

        left_layout.addLayout(form_filters)

        self.lbl_filter_summary = QLabel()
        self.lbl_filter_summary.setWordWrap(True)
        self.lbl_filter_summary.setStyleSheet("padding: 8px; border: 1px solid #888;")
        left_layout.addWidget(self.lbl_filter_summary)
        left_layout.addStretch(1)

        # Correções
        right_box = QGroupBox("Correções PIS/COFINS")
        right_layout = QVBoxLayout(right_box)

        form_corr = QFormLayout()
        self.ed_cst_filter = QLineEdit()
        self.ed_cst_dest = QLineEdit()
        self.ed_cst_dest.setMaxLength(2)

        self.ed_pis_filter = QLineEdit()
        self.ed_pis_dest = QLineEdit()
        self.ed_cof_filter = QLineEdit()
        self.ed_cof_dest = QLineEdit()
        self.chk_recalc_totalizers = QCheckBox("Recalcular totalizadores automaticamente")
        self.chk_recalc_totalizers.setChecked(True)

        form_corr.addRow("CST filtro:", self.ed_cst_filter)
        form_corr.addRow("CST destino:", self.ed_cst_dest)
        form_corr.addRow("Alíquota PIS filtro:", self.ed_pis_filter)
        form_corr.addRow("Alíquota PIS destino:", self.ed_pis_dest)
        form_corr.addRow("Alíquota COFINS filtro:", self.ed_cof_filter)
        form_corr.addRow("Alíquota COFINS destino:", self.ed_cof_dest)

        right_layout.addLayout(form_corr)

        self.btn_adjust_base = QPushButton("Ajustar base de cálculo")
        self.btn_execute = QPushButton("Executar correções")
        self.btn_recalc = QPushButton("Recalcular totalizadores agora")

        right_layout.addWidget(self.chk_recalc_totalizers)
        right_layout.addWidget(self.btn_adjust_base)
        right_layout.addWidget(self.btn_execute)
        right_layout.addWidget(self.btn_recalc)
        right_layout.addStretch(1)

        body.addWidget(left_box, 1)
        body.addWidget(right_box, 1)

        # Log
        log_box = QGroupBox("Log")
        log_layout = QVBoxLayout(log_box)
        self.log = QPlainTextEdit()
        self.log.setReadOnly(True)
        log_layout.addWidget(self.log)
        root.addWidget(log_box, 1)

        # Status
        self.statusBar().showMessage("Pronto.")

    def _connect_signals(self) -> None:
        self.btn_browse_source.clicked.connect(self.browse_source)
        self.btn_browse_dest.clicked.connect(self.browse_dest)
        self.btn_load.clicked.connect(self.load_source_from_field)
        self.btn_save.clicked.connect(self.save_to_destination)
        self.btn_execute.clicked.connect(self.execute_corrections)
        self.btn_adjust_base.clicked.connect(self.adjust_bases)
        self.btn_recalc.clicked.connect(self.recalc_selected_totalizers)

        for widget in [
            self.cmb_movement,
            self.chk_date,
            self.cmb_date_type,
            self.rb_specific,
            self.rb_range,
            self.dt_specific,
            self.dt_start,
            self.dt_end,
            self.ed_num_doc,
            self.chk_model_55,
            self.chk_model_65,
            self.ed_serie,
            self.ed_cfop,
            self.ed_cod_prod,
            self.ed_ncm,
        ]:
            if hasattr(widget, "currentTextChanged"):
                widget.currentTextChanged.connect(self._update_filter_summary)  # type: ignore[attr-defined]
            if hasattr(widget, "textChanged"):
                widget.textChanged.connect(self._update_filter_summary)  # type: ignore[attr-defined]
            if hasattr(widget, "toggled"):
                widget.toggled.connect(self._update_filter_summary)  # type: ignore[attr-defined]
            if hasattr(widget, "dateChanged"):
                widget.dateChanged.connect(self._update_filter_summary)  # type: ignore[attr-defined]

        self.chk_date.toggled.connect(self._toggle_date_enabled)
        self.rb_specific.toggled.connect(self._toggle_date_mode)
        self.rb_range.toggled.connect(self._toggle_date_mode)

    def _toggle_date_enabled(self, enabled: bool) -> None:
        self.cmb_date_type.setEnabled(enabled)
        self.rb_specific.setEnabled(enabled)
        self.rb_range.setEnabled(enabled)
        self.dt_specific.setEnabled(enabled and self.rb_specific.isChecked())
        self.dt_start.setEnabled(enabled and self.rb_range.isChecked())
        self.dt_end.setEnabled(enabled and self.rb_range.isChecked())
        self._update_filter_summary()

    def _toggle_date_mode(self) -> None:
        enabled = self.chk_date.isChecked()
        self.dt_specific.setEnabled(enabled and self.rb_specific.isChecked())
        self.dt_start.setEnabled(enabled and self.rb_range.isChecked())
        self.dt_end.setEnabled(enabled and self.rb_range.isChecked())
        self._update_filter_summary()

    # ---------------- Helpers UI ----------------
    def _capture_filters(self) -> FilterConfig:
        cfg = FilterConfig()
        cfg.movement = self.cmb_movement.currentText()
        cfg.date_enabled = self.chk_date.isChecked()
        cfg.date_type = self.cmb_date_type.currentText()
        cfg.use_range = self.rb_range.isChecked()
        if cfg.date_enabled:
            if cfg.use_range:
                cfg.start_date = self.dt_start.date().toPython()
                cfg.end_date = self.dt_end.date().toPython()
            else:
                cfg.specific_date = self.dt_specific.date().toPython()
        cfg.num_doc_text = self.ed_num_doc.text()
        cfg.model_55 = self.chk_model_55.isChecked()
        cfg.model_65 = self.chk_model_65.isChecked()
        cfg.serie_text = self.ed_serie.text()
        cfg.cfop_text = self.ed_cfop.text()
        cfg.cod_prod_text = self.ed_cod_prod.text()
        cfg.ncm_text = self.ed_ncm.text()
        return cfg

    def _capture_corrections(self) -> CorrectionConfig:
        cfg = CorrectionConfig()
        cfg.cst_filter = parse_str_set(self.ed_cst_filter.text())
        cfg.cst_dest = self.ed_cst_dest.text().strip()
        cfg.pis_filter = parse_float_set(self.ed_pis_filter.text())
        cfg.pis_dest = safe_float(self.ed_pis_dest.text(), default=0.0) if self.ed_pis_dest.text().strip() else None
        cfg.cofins_filter = parse_float_set(self.ed_cof_filter.text())
        cfg.cofins_dest = safe_float(self.ed_cof_dest.text(), default=0.0) if self.ed_cof_dest.text().strip() else None
        cfg.recalc_totalizers = self.chk_recalc_totalizers.isChecked()
        return cfg

    def _update_filter_summary(self) -> None:
        self.filters = self._capture_filters()
        self.lbl_filter_summary.setText(self.filters.describe())

    def _update_metadata_panel(self) -> None:
        meta = self.repo.metadata
        if not self.repo.loaded:
            self.lbl_meta.setText("Nenhum arquivo carregado.")
            return

        period = "-"
        if meta.period_start or meta.period_end:
            ini = meta.period_start.strftime("%d/%m/%Y") if meta.period_start else "?"
            fim = meta.period_end.strftime("%d/%m/%Y") if meta.period_end else "?"
            period = f"{ini} até {fim}"

        modified = meta.modified_at.strftime("%d/%m/%Y %H:%M:%S") if meta.modified_at else "-"
        company = meta.company_name or "-"
        self.lbl_meta.setText(
            f"Tipo: {meta.sped_type} | Empresa: {company} | Período: {period} | "
            f"Modificado em: {modified} | Registros: {len(self.repo.records)} | Documentos: {len(self.repo.documents)}"
        )

    def _append_log(self, message: str) -> None:
        self.log.appendPlainText(message)
        self.statusBar().showMessage(message, 8000)

    def _ensure_loaded(self) -> bool:
        if not self.repo.loaded:
            QMessageBox.warning(self, "Aviso", "Carregue um arquivo de origem primeiro.")
            return False
        return True

    # ---------------- File actions ----------------
    def browse_source(self) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self,
            "Selecione o arquivo SPED de origem",
            "",
            "Arquivos SPED (*.txt *.sped);;Todos os arquivos (*.*)",
        )
        if path:
            self.ed_source.setText(path)
            self.load_source(path)

    def browse_dest(self) -> None:
        path, _ = QFileDialog.getSaveFileName(
            self,
            "Selecione o arquivo de destino",
            "",
            "Arquivos SPED (*.txt);;Todos os arquivos (*.*)",
        )
        if path:
            self.ed_dest.setText(path)

    def load_source_from_field(self) -> None:
        path = self.ed_source.text().strip()
        if not path:
            QMessageBox.warning(self, "Aviso", "Selecione ou informe o arquivo de origem.")
            return
        self.load_source(path)

    def load_source(self, path: str) -> None:
        try:
            self.repo.load(path)
        except Exception as exc:
            QMessageBox.critical(self, "Erro", f"Não foi possível carregar o arquivo:\n{exc}")
            return

        self._update_metadata_panel()
        self._append_log(f"Arquivo carregado: {path}")
        self._append_log(f"Tipo identificado: {self.repo.metadata.sped_type}")
        self._append_log(f"Registros carregados: {len(self.repo.records)}")

        QMessageBox.information(
            self,
            "Arquivo carregado",
            f"Tipo: {self.repo.metadata.sped_type}\n"
            f"Empresa: {self.repo.metadata.company_name or '-'}\n"
            f"Período: {self._metadata_period_text()}\n"
            f"Modificado em: {self._modified_text()}",
        )

    def _metadata_period_text(self) -> str:
        meta = self.repo.metadata
        ini = meta.period_start.strftime("%d/%m/%Y") if meta.period_start else "?"
        fim = meta.period_end.strftime("%d/%m/%Y") if meta.period_end else "?"
        return f"{ini} até {fim}"

    def _modified_text(self) -> str:
        return self.repo.metadata.modified_at.strftime("%d/%m/%Y %H:%M:%S") if self.repo.metadata.modified_at else "-"

    def save_to_destination(self) -> None:
        if not self._ensure_loaded():
            return

        path = self.ed_dest.text().strip()
        if not path:
            path, _ = QFileDialog.getSaveFileName(
                self,
                "Salvar arquivo corrigido",
                "",
                "Arquivos SPED (*.txt);;Todos os arquivos (*.*)",
            )
            if not path:
                return
            self.ed_dest.setText(path)

        try:
            self.repo.save(path)
        except Exception as exc:
            QMessageBox.critical(self, "Erro", f"Falha ao salvar:\n{exc}")
            return

        self._append_log(f"Arquivo salvo em: {path}")
        QMessageBox.information(self, "Concluído", "Arquivo salvo com sucesso.")

    # ---------------- Filters ----------------
    def _document_passes(self, doc: Document, cfg: FilterConfig) -> bool:
        if not self.repo.records:
            return False

        c100 = self.repo.records[doc.c100_idx].fields
        ind_oper = c100[1] if len(c100) > 1 else ""

        if cfg.movement == "Entrada" and ind_oper != "0":
            return False
        if cfg.movement == "Saída" and ind_oper != "1":
            return False

        if cfg.date_enabled:
            dt_doc = parse_sped_dt_from_c100(c100, 9)
            dt_es = parse_sped_dt_from_c100(c100, 10)
            ref = dt_doc if cfg.date_type == "Emissão" else dt_es

            if cfg.use_range:
                if cfg.start_date and (ref is None or ref < cfg.start_date):
                    return False
                if cfg.end_date and (ref is None or ref > cfg.end_date):
                    return False
            else:
                if cfg.specific_date and (ref is None or ref != cfg.specific_date):
                    return False

        if cfg.num_doc_text.strip():
            nums = parse_number_pattern(cfg.num_doc_text)
            if nums:
                num_doc = safe_int(c100[7] if len(c100) > 7 else None, default=None)
                if num_doc is None or num_doc not in nums:
                    return False

        if cfg.model_55 or cfg.model_65:
            model = c100[4] if len(c100) > 4 else ""
            ok = False
            if cfg.model_55 and model == "55":
                ok = True
            if cfg.model_65 and model == "65":
                ok = True
            if not ok:
                return False

        if cfg.serie_text.strip():
            series_set = parse_number_pattern(cfg.serie_text)
            serie_value = c100[6] if len(c100) > 6 else ""
            if series_set:
                serie_num = safe_int(serie_value, default=None)
                if serie_num is not None:
                    if serie_num not in series_set:
                        return False
                else:
                    # aceita comparação textual preservando zeros à esquerda
                    padded = {str(v).zfill(len(serie_value)) for v in series_set}
                    if serie_value not in padded:
                        return False

        cfop_filter = parse_str_set(cfg.cfop_text)
        cod_prod_filter = parse_str_set(cfg.cod_prod_text)
        ncm_filter = parse_str_set(cfg.ncm_text)

        if cfop_filter or cod_prod_filter or ncm_filter:
            found_cfop = not cfop_filter
            found_cod = not cod_prod_filter
            found_ncm = not ncm_filter

            for idx in doc.c170:
                item = self.repo.records[idx].fields
                if cfop_filter and len(item) > 4 and item[4] in cfop_filter:
                    found_cfop = True
                if cod_prod_filter and len(item) > 2 and item[2] in cod_prod_filter:
                    found_cod = True
                # NCM geralmente vem de cadastro; mantido como filtro textual por compatibilidade
                if ncm_filter and len(item) > 2 and item[2] in ncm_filter:
                    found_ncm = True

            if not (found_cfop and found_cod and found_ncm):
                return False

        return True

    def get_filtered_docs(self) -> List[Document]:
        cfg = self._capture_filters()
        return [doc for doc in self.repo.documents if self._document_passes(doc, cfg)]

    # ---------------- Correções ----------------
    def execute_corrections(self) -> None:
        if not self._ensure_loaded():
            return

        cfg = self._capture_corrections()
        if not cfg.has_any():
            QMessageBox.information(
                self,
                "Aviso",
                "Preencha ao menos uma correção: CST, PIS ou COFINS.",
            )
            return

        docs = self.get_filtered_docs()
        if not docs:
            QMessageBox.information(self, "Aviso", "Nenhum documento corresponde aos filtros.")
            return

        modified = 0
        for doc in reversed(docs):
            changed_doc = False
            for idx in doc.c170:
                if idx >= len(self.repo.records):
                    continue
                fields = self.repo.records[idx].fields
                changed = False

                changed |= SpedProcessor.correct_cst(fields, cfg.cst_filter, cfg.cst_dest)
                changed |= SpedProcessor.correct_pis_aliq(fields, cfg.pis_filter, cfg.pis_dest)
                changed |= SpedProcessor.correct_cofins_aliq(fields, cfg.cofins_filter, cfg.cofins_dest)

                if changed:
                    SpedProcessor.recalc_item_values(fields)
                    self.repo.records[idx].raw = fields_to_line(fields)
                    changed_doc = True
                    modified += 1

            if changed_doc and cfg.recalc_totalizers:
                SpedProcessor.rebuild_totalizers_for_document(
                    self.repo,
                    doc,
                    recalc_c175=True,
                    recalc_c190=True,
                )

        self.repo.rebuild_documents()
        self.repo.metadata = self.repo._extract_metadata()
        self._update_metadata_panel()

        if modified:
            self._append_log(f"Correções aplicadas em {modified} item(ns).")
            QMessageBox.information(self, "Concluído", "Correções aplicadas com sucesso.")
        else:
            QMessageBox.information(self, "Aviso", "Nenhum registro foi modificado.")

    def adjust_bases(self) -> None:
        if not self._ensure_loaded():
            return

        docs = self.get_filtered_docs()
        if not docs:
            QMessageBox.information(self, "Aviso", "Nenhum documento corresponde aos filtros.")
            return

        modified = 0
        for doc in reversed(docs):
            changed_doc = False
            for idx in doc.c170:
                if idx >= len(self.repo.records):
                    continue
                fields = self.repo.records[idx].fields
                changed = SpedProcessor.adjust_base(fields)
                if changed:
                    self.repo.records[idx].raw = fields_to_line(fields)
                    changed_doc = True
                    modified += 1
            if changed_doc and self.chk_recalc_totalizers.isChecked():
                SpedProcessor.rebuild_totalizers_for_document(
                    self.repo,
                    doc,
                    recalc_c175=True,
                    recalc_c190=True,
                )

        self.repo.rebuild_documents()
        self.repo.metadata = self.repo._extract_metadata()
        self._update_metadata_panel()

        if modified:
            self._append_log(f"Base ajustada em {modified} item(ns).")
            QMessageBox.information(self, "Concluído", "Base de cálculo ajustada.")
        else:
            QMessageBox.information(self, "Aviso", "Nenhum ajuste necessário.")

    def recalc_selected_totalizers(self) -> None:
        if not self._ensure_loaded():
            return

        docs = self.get_filtered_docs()
        if not docs:
            QMessageBox.information(self, "Aviso", "Nenhum documento corresponde aos filtros.")
            return

        count = 0
        for doc in reversed(docs):
            if doc.c170 and (doc.c175 or doc.c190):
                SpedProcessor.rebuild_totalizers_for_document(
                    self.repo,
                    doc,
                    recalc_c175=bool(doc.c175),
                    recalc_c190=bool(doc.c190),
                )
                count += 1

        self.repo.rebuild_documents()
        self.repo.metadata = self.repo._extract_metadata()
        self._update_metadata_panel()

        QMessageBox.information(self, "Concluído", f"Totalizadores recalculados em {count} documento(s).")

    # ---------------- Qt lifecycle ----------------
    def closeEvent(self, event: QCloseEvent) -> None:  # pragma: no cover
        event.accept()


def main() -> int:
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
