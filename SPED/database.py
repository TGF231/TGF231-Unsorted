# database.py

import sqlite3


def create_connection(db_file):
    """Cria uma conexão com o banco de dados SQLite."""
    conn = sqlite3.connect(db_file)
    return conn


def create_tables(conn):
    drop_tables(conn)
    create_table_hierarchy(conn)
    create_table_C100(conn)
    create_table_C170(conn)
    # Adicione outras tabelas conforme necessário


def drop_tables(conn):
    cursor = conn.cursor()
    cursor.execute("DROP TABLE IF EXISTS HIERARCHY")
    cursor.execute("DROP TABLE IF EXISTS C100")
    cursor.execute("DROP TABLE IF EXISTS C170")
    # Adicione outros comandos DROP TABLE para as tabelas adicionais
    conn.commit()


def create_table_hierarchy(conn):
    sql_create_hierarchy_table = """
    CREATE TABLE IF NOT EXISTS HIERARCHY (
        ID INTEGER PRIMARY KEY,
        RECORD_TYPE TEXT NOT NULL,
        PARENT_ID INTEGER,
        ORDER_ID INTEGER NOT NULL,
        FOREIGN KEY(PARENT_ID) REFERENCES HIERARCHY(ID)
    );
    """
    cursor = conn.cursor()
    cursor.execute(sql_create_hierarchy_table)
    conn.commit()


def create_table_C100(conn):
    sql_create_C100_table = """
    CREATE TABLE IF NOT EXISTS C100 (
        ID INTEGER PRIMARY KEY,
        IND_OPER TEXT,
        IND_EMIT TEXT,
        COD_PART TEXT,
        COD_MOD TEXT,
        COD_SIT TEXT,
        SER TEXT,
        NUM_DOC TEXT,
        CHV_NFE TEXT,
        DT_DOC TEXT,
        DT_E_S TEXT,
        VL_DOC REAL,
        IND_PGTO TEXT,
        VL_DESC REAL,
        VL_ABAT_NT REAL,
        VL_MERC REAL,
        IND_FRT TEXT,
        VL_FRT REAL,
        VL_SEG REAL,
        VL_OUT_DA REAL,
        VL_BC_ICMS REAL,
        VL_ICMS REAL,
        VL_BC_ICMS_ST REAL,
        VL_ICMS_ST REAL,
        VL_IPI REAL,
        VL_PIS REAL,
        VL_COFINS REAL,
        VL_PIS_ST REAL,
        VL_COFINS_ST REAL,
        FOREIGN KEY(ID) REFERENCES HIERARCHY(ID)
    );
    """
    cursor = conn.cursor()
    cursor.execute(sql_create_C100_table)
    conn.commit()



def create_table_C170(conn):
    sql_create_C170_table = """
    CREATE TABLE IF NOT EXISTS C170 (
        ID INTEGER PRIMARY KEY,
        NUM_ITEM TEXT,
        COD_ITEM TEXT,
        DESCR_COMPL TEXT,
        QTD REAL,
        UNID TEXT,
        VL_ITEM REAL,
        VL_DESC REAL,
        IND_MOV TEXT,
        CST_ICMS TEXT,
        CFOP TEXT,
        COD_NAT TEXT,
        VL_BC_ICMS REAL,
        ALIQ_ICMS REAL,
        VL_ICMS REAL,
        VL_BC_ICMS_ST REAL,
        ALIQ_ST REAL,
        VL_ICMS_ST REAL,
        IND_APUR TEXT,
        CST_IPI TEXT,
        COD_ENQ TEXT,
        VL_BC_IPI REAL,
        ALIQ_IPI REAL,
        VL_IPI REAL,
        CST_PIS TEXT,
        VL_BC_PIS REAL,
        ALIQ_PIS REAL,
        QUANT_BC_PIS REAL,
        ALIQ_PIS_REAIS REAL,
        VL_PIS REAL,
        CST_COFINS TEXT,
        VL_BC_COFINS REAL,
        ALIQ_COFINS REAL,
        QUANT_BC_COFINS REAL,
        ALIQ_COFINS_REAIS REAL,
        VL_COFINS REAL,
        COD_CTA TEXT,
        VL_ABAT_NT REAL,
        FOREIGN KEY(ID) REFERENCES HIERARCHY(ID)
    );
    """
    cursor = conn.cursor()
    cursor.execute(sql_create_C170_table)
    conn.commit()
