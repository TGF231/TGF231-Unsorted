"""
database.py
===========
Camada de persistência (SQLite3) da aplicação SPED.

Conceitos (corrigidos)
----------------------
- TIPO de SPED (coluna ``sped_type``): o que distingue os ARQUIVOS.
      'icms_ipi'      -> EFD ICMS/IPI
      'contribuicoes' -> EFD Contribuições
- MODELO do DOCUMENTO: é o campo ``COD_MOD`` do registro C100, NÃO o tipo
  do SPED. Ex.: 55 = NF-e, 65 = NFC-e. (Aparece como filtro, não como
  discriminador de arquivo.)

Responsabilidades
-----------------
- Criar/abrir o banco SQLite e garantir o schema (com migração do schema
  antigo que usava a coluna 'sped_model').
- Armazenar layouts de registros, procedimentos e funções.
- Fornecer API CRUD usada pelas demais camadas.

Desacoplamento: este módulo só importa a biblioteca padrão.

Modelo de dados
---------------
Tabela ``layouts``
    id, sped_type, register, field_number, field_name, field_index,
    parent_register
Tabela ``procedures``
    id, name (UNIQUE), sped_type ('icms_ipi'|'contribuicoes'|'both'),
    description, code  (deve definir ``def executar(ctx): ...``)
Tabela ``functions``
    id, name (UNIQUE), description, code (deve definir função homônima)
"""

from __future__ import annotations

import os
import sqlite3
from typing import Any, Optional

DEFAULT_DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sped_app.db")

# Rótulos legíveis dos tipos de SPED.
SPED_TYPES = {
    "icms_ipi": "EFD ICMS/IPI",
    "contribuicoes": "EFD Contribuições",
}


class Database:
    """Encapsula a conexão SQLite e expõe operações CRUD de alto nível."""

    def __init__(self, db_path: str = DEFAULT_DB_PATH) -> None:
        self.db_path = db_path
        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys = ON;")
        self._migrate_if_needed()
        self._create_schema()
        self._seed_if_empty()

    # ------------------------------------------------------------------ #
    # Migração de schema antigo (coluna 'sped_model' -> 'sped_type')
    # ------------------------------------------------------------------ #
    def _migrate_if_needed(self) -> None:
        cols = [r[1] for r in self.conn.execute(
            "PRAGMA table_info(layouts)").fetchall()]
        if cols and "sped_type" not in cols:
            # Schema antigo: descarta as tabelas (serão reconstruídas e
            # re-semeadas). Aceitável no escopo do MVP.
            self.conn.executescript(
                "DROP TABLE IF EXISTS layouts;"
                "DROP TABLE IF EXISTS procedures;"
                "DROP TABLE IF EXISTS functions;"
            )
            self.conn.commit()

    # ------------------------------------------------------------------ #
    # Schema
    # ------------------------------------------------------------------ #
    def _create_schema(self) -> None:
        self.conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS layouts (
                id              INTEGER PRIMARY KEY AUTOINCREMENT,
                sped_type       TEXT    NOT NULL,
                register        TEXT    NOT NULL,
                field_number    INTEGER NOT NULL,
                field_name      TEXT    NOT NULL,
                field_index     INTEGER NOT NULL,
                parent_register TEXT,
                UNIQUE (sped_type, register, field_number)
            );

            CREATE TABLE IF NOT EXISTS procedures (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                name        TEXT NOT NULL UNIQUE,
                sped_type   TEXT NOT NULL DEFAULT 'both',
                description TEXT,
                code        TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS functions (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                name        TEXT NOT NULL UNIQUE,
                description TEXT,
                code        TEXT NOT NULL
            );
            """
        )
        self.conn.commit()

    # ------------------------------------------------------------------ #
    # LAYOUTS
    # ------------------------------------------------------------------ #
    def get_layout(self, sped_type: str, register: str) -> list[sqlite3.Row]:
        cur = self.conn.execute(
            "SELECT * FROM layouts WHERE sped_type=? AND register=? "
            "ORDER BY field_number",
            (sped_type, register),
        )
        return cur.fetchall()

    def get_registers(self, sped_type: str) -> list[str]:
        cur = self.conn.execute(
            "SELECT DISTINCT register FROM layouts WHERE sped_type=? "
            "ORDER BY register",
            (sped_type,),
        )
        return [r["register"] for r in cur.fetchall()]

    def field_index_map(self, sped_type: str, register: str) -> dict[str, int]:
        return {
            row["field_name"]: row["field_index"]
            for row in self.get_layout(sped_type, register)
        }

    def upsert_field(self, sped_type: str, register: str, field_number: int,
                     field_name: str, field_index: int,
                     parent_register: Optional[str]) -> None:
        self.conn.execute(
            """
            INSERT INTO layouts
                (sped_type, register, field_number, field_name,
                 field_index, parent_register)
            VALUES (?,?,?,?,?,?)
            ON CONFLICT(sped_type, register, field_number)
            DO UPDATE SET field_name=excluded.field_name,
                          field_index=excluded.field_index,
                          parent_register=excluded.parent_register
            """,
            (sped_type, register, field_number, field_name,
             field_index, parent_register),
        )
        self.conn.commit()

    def delete_field(self, sped_type: str, register: str,
                     field_number: int) -> None:
        self.conn.execute(
            "DELETE FROM layouts WHERE sped_type=? AND register=? "
            "AND field_number=?",
            (sped_type, register, field_number),
        )
        self.conn.commit()

    def delete_register(self, sped_type: str, register: str) -> None:
        self.conn.execute(
            "DELETE FROM layouts WHERE sped_type=? AND register=?",
            (sped_type, register),
        )
        self.conn.commit()

    # ------------------------------------------------------------------ #
    # PROCEDURES
    # ------------------------------------------------------------------ #
    def list_procedures(self, sped_type: Optional[str] = None) -> list[sqlite3.Row]:
        if sped_type is None:
            cur = self.conn.execute("SELECT * FROM procedures ORDER BY name")
        else:
            cur = self.conn.execute(
                "SELECT * FROM procedures WHERE sped_type IN (?, 'both') "
                "ORDER BY name",
                (sped_type,),
            )
        return cur.fetchall()

    def get_procedure(self, name: str) -> Optional[sqlite3.Row]:
        cur = self.conn.execute("SELECT * FROM procedures WHERE name=?", (name,))
        return cur.fetchone()

    def save_procedure(self, name: str, code: str, sped_type: str = "both",
                       description: str = "") -> None:
        self.conn.execute(
            """
            INSERT INTO procedures (name, sped_type, description, code)
            VALUES (?,?,?,?)
            ON CONFLICT(name) DO UPDATE SET
                sped_type=excluded.sped_type,
                description=excluded.description,
                code=excluded.code
            """,
            (name, sped_type, description, code),
        )
        self.conn.commit()

    def delete_procedure(self, name: str) -> None:
        self.conn.execute("DELETE FROM procedures WHERE name=?", (name,))
        self.conn.commit()

    # ------------------------------------------------------------------ #
    # FUNCTIONS
    # ------------------------------------------------------------------ #
    def list_functions(self) -> list[sqlite3.Row]:
        return self.conn.execute(
            "SELECT * FROM functions ORDER BY name").fetchall()

    def get_function(self, name: str) -> Optional[sqlite3.Row]:
        return self.conn.execute(
            "SELECT * FROM functions WHERE name=?", (name,)).fetchone()

    def save_function(self, name: str, code: str, description: str = "") -> None:
        self.conn.execute(
            """
            INSERT INTO functions (name, description, code)
            VALUES (?,?,?)
            ON CONFLICT(name) DO UPDATE SET
                description=excluded.description,
                code=excluded.code
            """,
            (name, description, code),
        )
        self.conn.commit()

    def delete_function(self, name: str) -> None:
        self.conn.execute("DELETE FROM functions WHERE name=?", (name,))
        self.conn.commit()

    # ------------------------------------------------------------------ #
    def close(self) -> None:
        try:
            self.conn.close()
        except Exception:
            pass

    # ------------------------------------------------------------------ #
    # Seed inicial
    # ------------------------------------------------------------------ #
    def _seed_if_empty(self) -> None:
        if self.conn.execute("SELECT COUNT(*) AS n FROM layouts").fetchone()["n"] == 0:
            self._seed_layouts()
        if self.conn.execute("SELECT COUNT(*) AS n FROM procedures").fetchone()["n"] == 0:
            self._seed_procedures()
        if self.conn.execute("SELECT COUNT(*) AS n FROM functions").fetchone()["n"] == 0:
            self._seed_functions()

    def _seed_layouts(self) -> None:
        """Layouts mínimos por TIPO de SPED. ``field_index`` é a posição no
        array de ``linha.split('|')`` (posição 0 vazia; posição 1 = registro).
        Conferidos contra arquivos reais."""
        seed: dict[str, dict[str, list[tuple]]] = {
            "icms_ipi": {
                "0000": [
                    (1, "REG", 1, None), (2, "COD_VER", 2, None),
                    (3, "COD_FIN", 3, None), (4, "DT_INI", 4, None),
                    (5, "DT_FIN", 5, None), (6, "NOME", 6, None),
                    (7, "CNPJ", 7, None), (8, "CPF", 8, None),
                    (9, "UF", 9, None), (10, "IE", 10, None),
                    (11, "COD_MUN", 11, None), (12, "IM", 12, None),
                    (13, "SUFRAMA", 13, None), (14, "IND_PERFIL", 14, None),
                    (15, "IND_ATIV", 15, None),
                ],
                "C100": [
                    (1, "REG", 1, "0000"), (2, "IND_OPER", 2, "0000"),
                    (3, "IND_EMIT", 3, "0000"), (4, "COD_PART", 4, "0000"),
                    (5, "COD_MOD", 5, "0000"), (6, "COD_SIT", 6, "0000"),
                    (7, "SER", 7, "0000"), (8, "NUM_DOC", 8, "0000"),
                    (9, "CHV_NFE", 9, "0000"), (10, "DT_DOC", 10, "0000"),
                    (11, "DT_E_S", 11, "0000"), (12, "VL_DOC", 12, "0000"),
                ],
                "C170": [
                    (1, "REG", 1, "C100"), (2, "NUM_ITEM", 2, "C100"),
                    (3, "COD_ITEM", 3, "C100"), (4, "DESCR_COMPL", 4, "C100"),
                    (5, "QTD", 5, "C100"), (6, "UNID", 6, "C100"),
                    (7, "VL_ITEM", 7, "C100"), (8, "VL_DESC", 8, "C100"),
                    (9, "IND_MOV", 9, "C100"), (10, "CST_ICMS", 10, "C100"),
                    (11, "CFOP", 11, "C100"), (12, "COD_NAT", 12, "C100"),
                    (13, "VL_BC_ICMS", 13, "C100"), (14, "ALIQ_ICMS", 14, "C100"),
                    (15, "VL_ICMS", 15, "C100"), (16, "VL_BC_ICMS_ST", 16, "C100"),
                    (17, "ALIQ_ST", 17, "C100"), (18, "VL_ICMS_ST", 18, "C100"),
                ],
                "C190": [
                    (1, "REG", 1, "C100"), (2, "CST_ICMS", 2, "C100"),
                    (3, "CFOP", 3, "C100"), (4, "ALIQ_ICMS", 4, "C100"),
                    (5, "VL_OPR", 5, "C100"), (6, "VL_BC_ICMS", 6, "C100"),
                    (7, "VL_ICMS", 7, "C100"),
                ],
                "E110": [
                    (1, "REG", 1, None), (2, "VL_TOT_DEBITOS", 2, None),
                    (3, "VL_AJ_DEBITOS", 3, None), (4, "VL_TOT_AJ_DEBITOS", 4, None),
                    (5, "VL_ESTORNOS_CRED", 5, None), (6, "VL_TOT_CREDITOS", 6, None),
                    (7, "VL_AJ_CREDITOS", 7, None), (8, "VL_TOT_AJ_CREDITOS", 8, None),
                    (9, "VL_ESTORNOS_DEB", 9, None), (10, "VL_SLD_CREDOR_ANT", 10, None),
                    (11, "VL_SLD_APURADO", 11, None),
                ],
            },
            "contribuicoes": {
                "0000": [
                    (1, "REG", 1, None), (2, "COD_VER", 2, None),
                    (3, "TIPO_ESCRIT", 3, None), (4, "IND_SIT_ESP", 4, None),
                    (5, "NUM_REC_ANTERIOR", 5, None), (6, "DT_INI", 6, None),
                    (7, "DT_FIN", 7, None), (8, "NOME", 8, None),
                    (9, "CNPJ", 9, None), (10, "UF", 10, None),
                    (11, "COD_MUN", 11, None), (12, "SUFRAMA", 12, None),
                    (13, "IND_NAT_PJ", 13, None), (14, "IND_ATIV", 14, None),
                ],
                "C100": [
                    (1, "REG", 1, "0000"), (2, "IND_OPER", 2, "0000"),
                    (3, "IND_EMIT", 3, "0000"), (4, "COD_PART", 4, "0000"),
                    (5, "COD_MOD", 5, "0000"), (6, "COD_SIT", 6, "0000"),
                    (7, "SER", 7, "0000"), (8, "NUM_DOC", 8, "0000"),
                    (9, "CHV_NFE", 9, "0000"), (10, "DT_DOC", 10, "0000"),
                    (11, "DT_E_S", 11, "0000"), (12, "VL_DOC", 12, "0000"),
                ],
                "C170": [
                    (1, "REG", 1, "C100"), (2, "NUM_ITEM", 2, "C100"),
                    (3, "COD_ITEM", 3, "C100"), (4, "DESCR_COMPL", 4, "C100"),
                    (5, "QTD", 5, "C100"), (6, "UNID", 6, "C100"),
                    (7, "VL_ITEM", 7, "C100"), (8, "VL_DESC", 8, "C100"),
                    (9, "IND_MOV", 9, "C100"), (10, "CST_ICMS", 10, "C100"),
                    (11, "CFOP", 11, "C100"), (12, "COD_NAT", 12, "C100"),
                    (13, "VL_BC_ICMS", 13, "C100"), (14, "ALIQ_ICMS", 14, "C100"),
                    (15, "VL_ICMS", 15, "C100"), (16, "VL_BC_ICMS_ST", 16, "C100"),
                    (17, "ALIQ_ST", 17, "C100"), (18, "VL_ICMS_ST", 18, "C100"),
                    (19, "IND_APUR", 19, "C100"), (20, "CST_IPI", 20, "C100"),
                    (21, "COD_ENQ", 21, "C100"), (22, "VL_BC_IPI", 22, "C100"),
                    (23, "ALIQ_IPI", 23, "C100"), (24, "VL_IPI", 24, "C100"),
                    (25, "CST_PIS", 25, "C100"), (26, "VL_BC_PIS", 26, "C100"),
                    (27, "ALIQ_PIS", 27, "C100"), (28, "QUANT_BC_PIS", 28, "C100"),
                    (29, "ALIQ_PIS_QUANT", 29, "C100"), (30, "VL_PIS", 30, "C100"),
                    (31, "CST_COFINS", 31, "C100"), (32, "VL_BC_COFINS", 32, "C100"),
                    (33, "ALIQ_COFINS", 33, "C100"), (34, "QUANT_BC_COFINS", 34, "C100"),
                    (35, "ALIQ_COFINS_QUANT", 35, "C100"), (36, "VL_COFINS", 36, "C100"),
                    (37, "COD_CTA", 37, "C100"),
                ],
                "M100": [
                    (1, "REG", 1, None), (2, "COD_CRED", 2, None),
                    (3, "IND_CRED_ORI", 3, None), (4, "VL_BC_PIS", 4, None),
                    (5, "ALIQ_PIS", 5, None), (6, "QUANT_BC_PIS", 6, None),
                    (7, "ALIQ_PIS_QUANT", 7, None), (8, "VL_CRED", 8, None),
                ],
                "M200": [
                    (1, "REG", 1, None), (2, "VL_TOT_CONT_NC_PER", 2, None),
                    (3, "VL_TOT_CRED_DESC", 3, None),
                    (4, "VL_TOT_CRED_DESC_ANT", 4, None),
                    (5, "VL_TOT_CONT_NC_DEV", 5, None),
                ],
                "M600": [
                    (1, "REG", 1, None), (2, "VL_TOT_CONT_NC_PER", 2, None),
                    (3, "VL_TOT_CRED_DESC", 3, None),
                    (4, "VL_TOT_CRED_DESC_ANT", 4, None),
                    (5, "VL_TOT_CONT_NC_DEV", 5, None),
                ],
            },
        }
        for stype, registers in seed.items():
            for register, fields in registers.items():
                for (fnum, fname, fidx, parent) in fields:
                    self.upsert_field(stype, register, fnum, fname, fidx, parent)

    def _seed_procedures(self) -> None:
        self.save_procedure(
            name="Resumo de Registros",
            sped_type="both",
            description="Conta os registros por tipo e cria um filtro dinâmico.",
            code=(
                "def executar(ctx):\n"
                "    contagem = ctx.call('contar_por_registro', ctx.sped)\n"
                "    ctx.log('Total de tipos de registro: %d' % len(contagem))\n"
                "    ctx.add_text_field('Filtrar registro (ex.: C170)')\n"
                "    ctx.add_checkbox('Mostrar somente com contagem > 100')\n"
                "    linhas = ['%-6s : %d' % (r, n) for r, n in sorted(contagem.items())]\n"
                "    ctx.show_result('\\n'.join(linhas))\n"
            ),
        )
        self.save_procedure(
            name="Recalcular PIS/COFINS (C170)",
            sped_type="contribuicoes",
            description=("Recalcula VL_PIS e VL_COFINS dos itens C170 "
                         "(base x alíquota) e mostra divergências."),
            code=(
                "def executar(ctx):\n"
                "    rel = ctx.call('recalcular_pis_cofins', ctx.sped, ctx.processor)\n"
                "    ctx.log('Itens analisados: %d' % rel['analisados'])\n"
                "    ctx.log('Divergencias: %d' % len(rel['divergencias']))\n"
                "    ctx.add_checkbox('Aplicar correcoes ao salvar')\n"
                "    txt = []\n"
                "    for d in rel['divergencias'][:200]:\n"
                "        txt.append('item %s: VL_PIS %s -> %s | VL_COFINS %s -> %s'\n"
                "                   % (d['item'], d['vl_pis_orig'], d['vl_pis_calc'],\n"
                "                      d['vl_cofins_orig'], d['vl_cofins_calc']))\n"
                "    ctx.show_result('\\n'.join(txt) or 'Sem divergencias.')\n"
            ),
        )
        # NOVO: zerar ICMS normal com filtros (movimento, modelo doc., CFOP).
        self.save_procedure(
            name="Zerar ICMS normal (C170)",
            sped_type="both",
            description=("Zera VL_BC_ICMS, ALIQ_ICMS e VL_ICMS dos itens C170, "
                         "filtrando por movimento, modelo do documento e CFOP."),
            code=(
                "def executar(ctx):\n"
                "    mov = ctx.add_filter('Tipo de movimento',\n"
                "                         ['Ambos', 'Entradas', 'Saidas'])\n"
                "    mod = ctx.add_filter('Modelo do documento (COD_MOD)',\n"
                "                         ['Todos', '55', '65'])\n"
                "    cfop = ctx.add_text_field('CFOPs (virgula; vazio = todos)')\n"
                "    salvar = ctx.add_checkbox('Salvar arquivo de saida apos aplicar')\n"
                "\n"
                "    def aplicar():\n"
                "        ind = {'Ambos': None, 'Entradas': '0', 'Saidas': '1'}[mov.currentText()]\n"
                "        cm = None if mod.currentText() == 'Todos' else mod.currentText()\n"
                "        lst = [c.strip() for c in cfop.text().split(',') if c.strip()]\n"
                "        rel = ctx.call('zerar_icms_normal', ctx.sped,\n"
                "                       ind_oper=ind, cod_mod=cm, cfops=lst or None)\n"
                "        ctx.log('Itens no filtro: %d | ICMS normal zerado em: %d'\n"
                "                % (rel['analisados'], rel['alterados']))\n"
                "        linhas = ['%-4s %-6s mod=%-2s %s %-5s BC=%s ALIQ=%s VL=%s'\n"
                "                  % (it['item'], it['linha'], it['cod_mod'],\n"
                "                     it['mov'], it['cfop'], it['vl_bc_orig'],\n"
                "                     it['aliq_orig'], it['vl_icms_orig'])\n"
                "                  for it in rel['itens'][:300]]\n"
                "        ctx.show_result('\\n'.join(linhas) or 'Nenhum item no filtro.')\n"
                "        if salvar.isChecked():\n"
                "            ok = ctx.save_output()\n"
                "            ctx.log('Arquivo salvo.' if ok\n"
                "                    else 'Defina o caminho de saida para salvar.')\n"
                "\n"
                "    ctx.add_button('Aplicar (zerar ICMS normal)', aplicar)\n"
                "    ctx.log('Defina os filtros e clique em Aplicar.')\n"
            ),
        )

    def _seed_functions(self) -> None:
        self.save_function(
            name="contar_cfop",
            description="Conta itens C170 agrupados por CFOP.",
            code=(
                "def contar_cfop(sped):\n"
                "    from collections import Counter\n"
                "    c = Counter()\n"
                "    idx = 11  # CFOP em C170\n"
                "    for rec in sped.iter_register('C170'):\n"
                "        if len(rec.fields) > idx:\n"
                "            c[rec.fields[idx]] += 1\n"
                "    return dict(c)\n"
            ),
        )


if __name__ == "__main__":
    db = Database(db_path=os.path.join(os.path.dirname(__file__), "_test.db"))
    print("Tipos:", list(SPED_TYPES.items()))
    print("Registros ICMS/IPI:", db.get_registers("icms_ipi"))
    print("Registros Contribuições:", db.get_registers("contribuicoes"))
    print("Procedimentos:", [p["name"] for p in db.list_procedures()])
    print("Funcoes:", [f["name"] for f in db.list_functions()])
    db.close()
    os.remove(os.path.join(os.path.dirname(__file__), "_test.db"))
