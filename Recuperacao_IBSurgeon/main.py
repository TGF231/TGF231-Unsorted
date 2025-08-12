import sys
import os
import re
import pandas as pd
from bs4 import BeautifulSoup
from PySide6.QtWidgets import (
    QApplication,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QPushButton,
    QFileDialog,
    QMessageBox,
    QLabel,
    QTableView,
    QComboBox,
    QInputDialog,
)
from PySide6.QtCore import Qt, QAbstractTableModel, QModelIndex
import fdb


# Modelo genérico para exibir DataFrame
class DataFrameModel(QAbstractTableModel):
    def __init__(self, df=pd.DataFrame(), parent=None):
        super().__init__(parent)
        self._df = df

    def headerData(self, section, orientation, role=Qt.DisplayRole):
        if role != Qt.DisplayRole:
            return None
        if orientation == Qt.Horizontal:
            return self._df.columns[section]
        return str(self._df.index[section])

    def rowCount(self, parent=QModelIndex()):
        return len(self._df.index)

    def columnCount(self, parent=QModelIndex()):
        return len(self._df.columns)

    def data(self, index, role=Qt.DisplayRole):
        if not index.isValid() or role != Qt.DisplayRole:
            return None
        return str(self._df.iat[index.row(), index.column()])


class HTMLTableEditor(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Editor de Tabela HTML com Firebird")
        self.setMinimumSize(1000, 600)

        main_layout = QVBoxLayout(self)
        btn_layout = QHBoxLayout()

        # Status e visualização
        self.lbl_status = QLabel("Nenhum HTML carregado")
        self.view = QTableView()

        # Combo de esquemas
        self.combo_schemes = QComboBox()
        self.combo_schemes.addItem("-- Selecionar Esquema --")
        self.combo_schemes.currentTextChanged.connect(self.select_stored_schema)

        # Botões
        btn_open = QPushButton("Abrir HTML")
        btn_add_schema = QPushButton("Adicionar Esquema")
        btn_excel = QPushButton("Exportar para Excel")
        btn_db = QPushButton("Exportar para BD")

        btn_open.clicked.connect(self.load_html)
        btn_add_schema.clicked.connect(self.load_schema)
        btn_excel.clicked.connect(self.export_excel)
        btn_db.clicked.connect(self.export_to_db)

        for w in (btn_open, self.combo_schemes, btn_add_schema, btn_excel, btn_db):
            btn_layout.addWidget(w)

        main_layout.addWidget(self.lbl_status)
        main_layout.addLayout(btn_layout)
        main_layout.addWidget(self.view)

        # Dados
        self.df = pd.DataFrame()
        self.schema = None
        self.stored_schemes = {}
        # Carregar esquemas de 'schemas' folder
        schemapath = os.path.join(os.path.dirname(__file__), "schemas")
        if os.path.isdir(schemapath):
            for file in os.listdir(schemapath):
                if file.lower().endswith(".txt"):
                    name = os.path.splitext(file)[0]
                    cols = [
                        line.strip()
                        for line in open(
                            os.path.join(schemapath, file), encoding="utf-8"
                        )
                        if line.strip()
                    ]
                    self.stored_schemes[name] = cols
                    self.combo_schemes.addItem(name)

    def _clean_headers(self, headers):
        return [re.sub(r"^\s*\d+\s*:\s*", "", h) for h in headers]

    def load_html(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Selecionar HTML", "", "HTML (*.html *.htm)"
        )
        if not path:
            return
        try:
            with open(path, encoding="utf-8") as f:
                soup = BeautifulSoup(f, "html.parser")
            tbl = soup.find("table")
            if not tbl:
                raise ValueError("Nenhuma tabela encontrada no HTML.")
            rows = tbl.find_all("tr")
            headers = self._clean_headers(
                [th.get_text(strip=True) for th in rows[0].find_all("th")]
            )
            data = [
                [td.get_text(strip=True) for td in row.find_all("td")]
                for row in rows[1:]
            ]
            # remove Rec #
            if "Rec #" in headers:
                idx = headers.index("Rec #")
                headers.pop(idx)
                for r in data:
                    r.pop(idx)
            self.df = pd.DataFrame(data, columns=headers)
            self.lbl_status.setText(f"Carregado: {os.path.basename(path)}")
            # aplicar esquema automático
            base = os.path.splitext(os.path.basename(path))[0]
            if base in self.stored_schemes:
                self.schema = self.stored_schemes[base]
                self.combo_schemes.setCurrentText(base)
            self.apply_schema()
        except Exception as e:
            QMessageBox.critical(self, "Erro", f"Falha ao carregar HTML:\n{e}")

    def load_schema(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Selecionar Esquema", "", "Textos (*.txt)"
        )
        if not path:
            return
        try:
            name = os.path.splitext(os.path.basename(path))[0]
            cols = [
                line.strip() for line in open(path, encoding="utf-8") if line.strip()
            ]
            self.stored_schemes[name] = cols
            if self.combo_schemes.findText(name) < 0:
                self.combo_schemes.addItem(name)
            self.combo_schemes.setCurrentText(name)
            QMessageBox.information(
                self, "Esquema", f"Esquema '{name}' adicionado: {len(cols)} colunas."
            )
        except Exception as e:
            QMessageBox.critical(self, "Erro", f"Falha ao carregar esquema:\n{e}")

    def select_stored_schema(self, name):
        if name in self.stored_schemes:
            self.schema = self.stored_schemes[name]
            if not self.df.empty:
                self.apply_schema()

    def apply_schema(self):
        if self.df.empty:
            return
        df = self.df.copy()
        if self.schema:
            cols = [c for c in self.schema if c in df.columns]
            extra = [c for c in df.columns if c not in cols]
            df = df[cols + extra]
        self._update_view(df)
        self.df = df

    def _update_view(self, df):
        model = DataFrameModel(df)
        self.view.setModel(model)
        self.view.resizeColumnsToContents()

    def export_excel(self):
        if self.df.empty:
            QMessageBox.warning(self, "Aviso", "Nenhuma tabela carregada.")
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "Salvar Excel", "", "Excel (*.xlsx)"
        )
        if not path:
            return
        if not path.lower().endswith(".xlsx"):
            path += ".xlsx"
        try:
            self.df.to_excel(path, index=False)
            QMessageBox.information(self, "Sucesso", "Exportado com sucesso!")
        except Exception as e:
            QMessageBox.critical(self, "Erro", f"Falha na exportação:\n{e}")

    def export_to_db(self):
        if self.df.empty:
            QMessageBox.warning(self, "Aviso", "Nenhuma tabela carregada.")
            return
        # Selecionar arquivo FDB
        db_path, _ = QFileDialog.getOpenFileName(
            self, "Selecionar banco Firebird", "", "Banco Firebird (*.fdb)"
        )
        if not db_path:
            return
        user = "SYSDBA"
        password = "masterkey"
        try:
            con = fdb.connect(dsn=db_path, user=user, password=password)
        except Exception as e:
            QMessageBox.critical(self, "Erro BD", f"Falha ao conectar:\n{e}")
            return
        # Tabela destino pelo esquema
        table = self.combo_schemes.currentText()
        if table not in self.stored_schemes:
            QMessageBox.warning(self, "Aviso", "Selecione um esquema válido antes.")
            return
        # Comando UPDATE OR INSERT
        cols = list(self.df.columns)
        cols_str = ", ".join(cols)
        placeholders = ", ".join("?" for _ in cols)

        pk, ok = QInputDialog.getText(self, "Chave Primária", "Coluna chave primária:")
        if not ok or pk not in cols:
            QMessageBox.warning(self, "Aviso", "Chave primária inválida.")
            return
        
        sql = (
            f"UPDATE OR INSERT INTO {table} ({cols_str})\n"
            f"VALUES ({placeholders})\n"
            f"MATCHING ({pk});"
        )

        cursor = con.cursor()

        try:
            for _, row in self.df.iterrows():
                params = []
                for c in cols:
                    val = row[c]
                    if isinstance(val, str):
                        # datetime completo dd/MM/YYYY HH:MM:SS
                        m = re.match(
                            r"^(\d{2})/(\d{2})/(\d{4}) (\d{2}:\d{2}:\d{2})$", val
                        )
                        if m:
                            # monta ISO 'YYYY-MM-DD HH:MM:SS'
                            d, mth, y = m.group(1), m.group(2), m.group(3)
                            ts = m.group(4)
                            val = f"{y}-{mth}-{d} {ts}"
                        else:
                            # só data dd/MM/YYYY
                            m2 = re.match(r"^(\d{2})/(\d{2})/(\d{4})$", val)
                            if m2:
                                d, mth, y = m2.group(1), m2.group(2), m2.group(3)
                                val = f"{y}-{mth}-{d}"
                    params.append(val)
                cursor.execute(sql, params)
            con.commit()
            QMessageBox.information(self, "Firebird", "Dados exportados com sucesso!")
        except Exception as e:
            QMessageBox.critical(self, "Firebird", f"Erro no comando UPsert:\n{e}")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = HTMLTableEditor()
    win.show()
    sys.exit(app.exec())
