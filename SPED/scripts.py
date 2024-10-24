# scripts.py

def remove_empty_fields(fields):
    # Remove campos vazios no início e no fim
    if fields and fields[0] == '':
        fields = fields[1:]
    while fields and fields[-1] == '':
        fields.pop()
    return fields


def get_hierarchy_level(record_type):
    hierarchy_map = {
        'C100': 1,
        'C170': 2,
        # Adicione outros tipos de registros conforme necessário
    }
    return hierarchy_map.get(record_type, 0)


def insert_record(cursor, record_type, record_id, fields):
    if record_type == 'C100':
        fields = remove_empty_fields(fields)
        data_fields = fields[1:]  # Exclui o campo 'REG' (fields[0])
        total_fields_expected = 28  # Número de campos após o 'REG'
        missing_fields = total_fields_expected - len(data_fields)
        if missing_fields > 0:
            data_fields.extend([None] * missing_fields)
        if len(data_fields) != total_fields_expected:
            raise ValueError(f"O registro C100 esperado contém {
                             total_fields_expected} campos, mas {len(data_fields)} foram encontrados.")
        values = (record_id,) + tuple(data_fields)
        cursor.execute(
            """
            INSERT INTO C100 (ID, IND_OPER, IND_EMIT, COD_PART, COD_MOD, COD_SIT, SER, NUM_DOC, CHV_NFE, DT_DOC,
                              DT_E_S, VL_DOC, IND_PGTO, VL_DESC, VL_ABAT_NT, VL_MERC, IND_FRT, VL_FRT, VL_SEG,
                              VL_OUT_DA, VL_BC_ICMS, VL_ICMS, VL_BC_ICMS_ST, VL_ICMS_ST, VL_IPI, VL_PIS, VL_COFINS,
                              VL_PIS_ST, VL_COFINS_ST)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            values
        )
    elif record_type == 'C170':
        fields = remove_empty_fields(fields)
        data_fields = fields[1:]  # Exclui o campo 'REG' (fields[0])
        total_fields_expected = 36  # Número de campos após o 'REG'
        missing_fields = total_fields_expected - len(data_fields)
        if missing_fields > 0:
            data_fields.extend([None] * missing_fields)
        if len(data_fields) != total_fields_expected:
            raise ValueError(f"O registro C170 esperado contém {
                             total_fields_expected} campos, mas {len(data_fields)} foram encontrados.")
        values = (record_id,) + tuple(data_fields)
        cursor.execute(
            """
            INSERT INTO C170 (ID, NUM_ITEM, COD_ITEM, DESCR_COMPL, QTD, UNID, VL_ITEM, VL_DESC, IND_MOV, CST_ICMS,
                              CFOP, COD_NAT, VL_BC_ICMS, ALIQ_ICMS, VL_ICMS, VL_BC_ICMS_ST, ALIQ_ST, VL_ICMS_ST,
                              IND_APUR, CST_IPI, COD_ENQ, VL_BC_IPI, ALIQ_IPI, VL_IPI, CST_PIS, VL_BC_PIS, ALIQ_PIS,
                              QUANT_BC_PIS, ALIQ_PIS_REAIS, VL_PIS, CST_COFINS, VL_BC_COFINS, ALIQ_COFINS,
                              QUANT_BC_COFINS, ALIQ_COFINS_REAIS, VL_COFINS, COD_CTA)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            values
        )
    else:
        # Trate outros tipos de registros conforme necessário
        pass


def load_sped_file(file_path, conn):
    cursor = conn.cursor()
    parent_stack = []
    order_id = 0
    record_id = 1

    with open(file_path, 'r', encoding='latin-1') as file:
        for line in file:
            line = line.strip()
            if line:
                fields = line.split('|')
                fields = remove_empty_fields(fields)
                if len(fields) > 1:
                    record_type = fields[0]
                    hierarchy_level = get_hierarchy_level(record_type)

                    while parent_stack and parent_stack[-1]['level'] >= hierarchy_level:
                        parent_stack.pop()
                    parent_id = parent_stack[-1]['id'] if parent_stack else None

                    cursor.execute(
                        "INSERT INTO HIERARCHY (ID, RECORD_TYPE, PARENT_ID, ORDER_ID) VALUES (?, ?, ?, ?)",
                        (record_id, record_type, parent_id, order_id)
                    )

                    insert_record(cursor, record_type, record_id, fields)

                    parent_stack.append(
                        {'id': record_id, 'level': hierarchy_level})

                    record_id += 1
                    order_id += 1

    conn.commit()
    

def load_sped_process(file_path, conn_pipe):
    try:
        # Criar uma nova conexão com o banco de dados no processo filho
        conn = sqlite3.connect('sped.db')  # type: ignore
        load_sped_file(file_path, conn)
        conn.close()
        # Enviar mensagem de sucesso
        conn_pipe.send('success')
    except Exception as e:
        # Enviar mensagem de erro
        conn_pipe.send(f'error:{e}')
    finally:
        conn_pipe.close()