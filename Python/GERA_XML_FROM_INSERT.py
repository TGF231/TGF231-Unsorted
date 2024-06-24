import fdb
from lxml import etree
import xmlschema


def connect_to_firebird(database_path):
    return fdb.connect(dsn=database_path, user='sysdba', password='masterkey')


def get_data(cursor, query):
    cursor.execute(query)
    return cursor.fetchone()


def get_multiple_data(cursor, query):
    cursor.execute(query)
    return cursor.fetchall()


def interpret_xsd(xsd_file_path):
    schema = xmlschema.XMLSchema(xsd_file_path)
    return schema


def generate_example_xml(schema):
    example_xml = schema.to_etree()
    return etree.ElementTree(example_xml)


def create_nfe_xml(schema, cursor, tag_to_query_map):
    root = schema.to_etree()
    infNFe = root.find(".//{http://www.portalfiscal.inf.br/nfe}infNFe")

    for tag, query in tag_to_query_map.items():
        elements = infNFe.findall(f".//{tag}")
        for element in elements:
            if query.get("multiple"):
                data = get_multiple_data(cursor, query["sql"])
                for item in data:
                    sub_element = etree.SubElement(element, query["sub_element"])
                    for col_name, value in zip(query["columns"], item):
                        etree.SubElement(sub_element, col_name).text = str(value)
            else:
                data = get_data(cursor, query["sql"])
                if data:
                    for col_name, value in zip(query["columns"], data):
                        etree.SubElement(element, col_name).text = str(value)

    return etree.ElementTree(root)


def validate_xml(xml_file_path, xsd_file_path):
    xmlschema_doc = etree.parse(xsd_file_path)
    xmlschema = etree.XMLSchema(xmlschema_doc)
    xml_doc = etree.parse(xml_file_path)
    xmlschema.assertValid(xml_doc)


def main():
    database_path = input("Digite o caminho do banco de dados Firebird: ")
    saida_documento_fiscal = input("Digite o número do documento fiscal (saída) que deseja reconstruir: ")
    xsd_file_path = "leiauteNFe_v4.00.xsd"  # Substituir pelo caminho correto do seu arquivo XSD

    # Definir o mapeamento de tags para tabelas/consultas
    tag_to_query_map = {
        "ide": {
            "sql": f"SELECT * FROM NFCE_IDE WHERE NFES.NF = {saida_documento_fiscal}",
            "columns": ["cUF", "cNF", "natOp", "mod", "serie", "nNF", "dhEmi", "dhSaiEnt", "tpNF", "idDest", "cMunFG", "tpImp", "tpEmis", "cDV", "tpAmb", "finNFe", "indFinal", "indPres", "procEmi", "verProc", "dhCont", "xJust"],
        },
        }
        # Adicione mais mapeamentos conforme necessário

    conn = None
    cursor = None

    try:
        conn = connect_to_firebird(database_path)
        cursor = conn.cursor()

        schema = interpret_xsd(xsd_file_path)

        # Para verificar a estrutura do XSD e gerar um XML de exemplo
        example_xml_tree = generate_example_xml(schema)
        example_xml_tree.write("example_NFe.xml", encoding="UTF-8", xml_declaration=True, pretty_print=True)
        print("Exemplo de XML gerado com sucesso: example_NFe.xml")

        # Gerar o XML da NFe com base nos dados e mapeamento
        xml_tree = create_nfe_xml(schema, cursor, tag_to_query_map)
        xml_file_path = f"NFe_{saida_documento_fiscal}.xml"
        xml_tree.write(xml_file_path, encoding="UTF-8", xml_declaration=True, pretty_print=True)

        # Validar XML gerado com o schema XSD
        validate_xml(xml_file_path, xsd_file_path)

        print(f"Arquivo XML gerado com sucesso: {xml_file_path}")

    except Exception as e:
        print(f"Erro ao gerar XML da NF-e: {e}")

    finally:
        try:
            if cursor:
                cursor.close()
        except fdb.fbcore.DatabaseError as e:
            print(f"Erro ao fechar cursor: {e}")
        
        try:
            if conn:
                conn.close()
        except fdb.fbcore.DatabaseError as e:
            print(f"Erro ao fechar conexão: {e}")


if __name__ == "__main__":
    main()
