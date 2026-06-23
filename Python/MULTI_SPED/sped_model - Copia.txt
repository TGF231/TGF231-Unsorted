import os
from datetime import datetime
from typing import List, Tuple, Dict, Optional, Set


class SpedRecord:
    """Representa um registro do SPED (linha + campos)"""

    def __init__(self, line: str, fields: List[str]):
        self.line = line
        self.fields = fields


class SpedFile:
    """Carrega e mantém a estrutura hierárquica do SPED"""

    def __init__(self, filepath: str):
        self.filepath = filepath
        self.records: List[SpedRecord] = []
        self.docs: List[Dict] = []  # documentos C100
        self.sped_type = None  # "ICMS" ou "PISCOFINS"
        self.company_name = ""
        self.start_date = None
        self.end_date = None
        self.file_mod_date = None
        self.load()

    def load(self):
        # Ler arquivo
        encodings = ["latin-1", "utf-8"]
        lines = None
        for enc in encodings:
            try:
                with open(self.filepath, "r", encoding=enc) as f:
                    lines = f.readlines()
                break
            except UnicodeDecodeError:
                continue
        if lines is None:
            raise ValueError(
                "Não foi possível decodificar o arquivo com latin-1 ou utf-8"
            )

        # Parsear registros
        self.records = []
        for line in lines:
            line = line.strip()
            if not line.startswith("|"):
                continue
            parts = line.split("|")
            fields = parts[1:-1]
            self.records.append(SpedRecord(line, fields))

        # Identificar tipo e metadados
        self._identify_type_and_metadata()
        # Construir hierarquia
        self._build_hierarchy()


    def _identify_type_and_metadata(self):
        # Primeiro, identificar o tipo SPED (ICMS ou PISCOFINS)
        # Faz isso antes de extrair os dados do 0000
        has_pis_cofins = False
        for rec in self.records:
            if rec.fields[0] == "C170" and len(rec.fields) > 12:
                has_pis_cofins = True
                break
        self.sped_type = "PISCOFINS" if has_pis_cofins else "ICMS"

        # Agora localizar o registro 0000 e extrair metadados conforme o layout correto
        for rec in self.records:
            if rec.fields[0] == "0000":
                fields = rec.fields
                if self.sped_type == "ICMS":
                    # Layout ICMS
                    if len(fields) > 3:
                        self.start_date = self._parse_date(fields[3])  # DT_INI
                    if len(fields) > 4:
                        self.end_date = self._parse_date(fields[4])  # DT_FIN
                    if len(fields) > 5:
                        self.company_name = fields[5].strip()  # NOME
                    else:
                        self.company_name = "Desconhecido"
                else:  # PISCOFINS
                    # Layout PIS/COFINS
                    if len(fields) > 5:
                        self.start_date = self._parse_date(fields[5])  # DT_INI
                    if len(fields) > 6:
                        self.end_date = self._parse_date(fields[6])  # DT_FIN
                    if len(fields) > 7:
                        self.company_name = fields[7].strip()  # NOME
                    else:
                        self.company_name = "Desconhecido"
                # Fallback: se o nome estiver vazio, tenta o CNPJ
                if not self.company_name:
                    if self.sped_type == "ICMS" and len(fields) > 6:
                        self.company_name = f"CNPJ: {fields[6]}"
                    elif self.sped_type == "PISCOFINS" and len(fields) > 8:
                        self.company_name = f"CNPJ: {fields[8]}"
                break  # só processa o primeiro 0000

    def _parse_date(self, ddmmyyyy: str) -> Optional[datetime]:
        try:
            return datetime.strptime(ddmmyyyy, "%d%m%Y")
        except:
            return None

    def _build_hierarchy(self):
        self.docs = []
        i = 0
        while i < len(self.records):
            rec = self.records[i]
            if rec.fields[0] == "C100":
                doc = {
                    "c100": (i, rec.fields),
                    "c170": [],
                    "c175": [],
                    "c190": [],
                    "others": [],
                }
                i += 1
                while i < len(self.records):
                    nxt = self.records[i]
                    reg = nxt.fields[0]
                    if reg == "C100":
                        break
                    if reg == "C170":
                        doc["c170"].append(i)
                    elif reg == "C175":
                        doc["c175"].append(i)
                    elif reg == "C190":
                        doc["c190"].append(i)
                    else:
                        doc["others"].append(i)
                    i += 1
                self.docs.append(doc)
            else:
                i += 1

    def get_file_mod_date(self) -> datetime:
        if self.file_mod_date is None:
            mod_time = os.path.getmtime(self.filepath)
            self.file_mod_date = datetime.fromtimestamp(mod_time)
        return self.file_mod_date

    def rebuild_hierarchy(self):
        self._build_hierarchy()

    def save(self, dest_path: str):
        with open(dest_path, "w", encoding="latin-1") as f:
            for rec in self.records:
                f.write(rec.line + "\n")
