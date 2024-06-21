import fdb
from lxml import etree


def connect_to_firebird(database_path):
    return fdb.connect(dsn=database_path, user='sysdba', password='masterkey')


def get_empresa_data(cursor):
    query = "SELECT * FROM EMPRESA WHERE EMPRESA_ID = 1"  # Exemplo de consulta para empresa específica
    cursor.execute(query)
    return cursor.fetchone()


def get_pessoa_data(cursor, pessoas_id):
    query = f"SELECT * FROM PESSOAS WHERE PESSOAS_ID = {pessoas_id}" # type: ignore
    cursor.execute(query)
    return cursor.fetchone()


def get_saida_data(cursor, saida_nota_fiscal):
    query = f"SELECT * FROM SAIDAS WHERE SAIDA_NOTA_FISAL = {saida_nota_fiscal}" # type: ignore
    cursor.execute(query)
    return cursor.fetchone()


def get_saidas_itens_data(cursor, saidas_id):
    query = f"SELECT * FROM SAIDASITENS WHERE SAIDAS_ID = {saidas_id}" # type: ignore
    cursor.execute(query)
    return cursor.fetchall()


def create_nfe_xml(empresa_data, emitente_data, destinatario_data, saida_data, saidas_itens_data):
    # Aqui você deve implementar a lógica para criar a estrutura XML da NF-e com base nos dados fornecidos
    # A implementação específica depende da estrutura do XML que você precisa gerar
    # Exemplo básico:
    root = etree.Element("NFe") # type: ignore
    empresa_element = etree.SubElement(root, "Empresa") # type: ignore
    emitente_element = etree.SubElement(root, "Emitente") # type: ignore
    destinatario_element = etree.SubElement(root, "Destinatario") # type: ignore
    saida_element = etree.SubElement(root, "Saida") # type: ignore
    # Adicione mais subelementos conforme necessário

    return etree.ElementTree(root)


def validate_xml(xml_file_path, xsd_file_path):
    xmlschema_doc = etree.parse(xsd_file_path) # type: ignore
    xmlschema = etree.XMLSchema(xmlschema_doc)
    xml_doc = etree.parse(xml_file_path) # type: ignore
    xmlschema.assertValid(xml_doc)


def main():
    database_path = input("Digite o caminho do banco de dados Firebird: ")
    saida_documento_fiscal = input("Digite o número do documento fiscal (saída) que deseja reconstruir: ")

    conn = None
    cursor = None

    try:
        conn = connect_to_firebird(database_path)
        cursor = conn.cursor()

        empresa_data = get_empresa_data(cursor)
        if empresa_data:
            emitente_data = get_pessoa_data(cursor, empresa_data[1])  # Ajuste para acessar pelo índice correto
        else:
            raise ValueError("Empresa não encontrada ou não há dados associados.")

        saida_data = get_saida_data(cursor, saida_documento_fiscal)
        if saida_data:
            destinatario_data = get_pessoa_data(cursor, saida_data[14])  # Ajuste para acessar pelo índice correto
            saidas_itens_data = get_saidas_itens_data(cursor, saida_data[0])  # Ajuste para acessar pelo índice correto
        else:
            raise ValueError(f"Saída com documento fiscal {saida_documento_fiscal} não encontrada.")

        xml_tree = create_nfe_xml(empresa_data, emitente_data, destinatario_data, saida_data, saidas_itens_data)
        xml_file_path = f"NFe_{saida_documento_fiscal}.xml"
        xml_tree.write(xml_file_path, encoding="UTF-8", xml_declaration=True)

        # Validar XML gerado com o schema XSD
        xsd_file_path = "leiauteNFe_v4.00.xsd"  # Substituir pelo caminho correto do seu arquivo XSD
        validate_xml(xml_file_path, xsd_file_path)

        print(f"Arquivo XML gerado com sucesso: {xml_file_path}")

    except Exception as e:
        print(f"Erro ao gerar XML da NF-e: {e}")

    finally:
        try:
            if cursor:
                cursor.close()
        except fdb.fbcore.DatabaseError as e: # type: ignore
            print(f"Erro ao fechar cursor: {e}")
        
        try:
            if conn:
                conn.close()
        except fdb.fbcore.DatabaseError as e: # type: ignore
            print(f"Erro ao fechar conexão: {e}")


if __name__ == "__main__":
    main()
