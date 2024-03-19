from bs4 import BeautifulSoup

# Abrir o arquivo XML para leitura
with open('test.xml', 'r') as xml_file:
    xml_content = xml_file.read()

# Analisar o conteúdo do XML usando BeautifulSoup
soup = BeautifulSoup(xml_content, 'xml')

# Encontrar todas as tags <det nItem="x">
det_tags = soup.find_all(lambda tag: tag.name == 'det' and tag.has_attr('nItem'))

# Contador para os números
numero = 1

# Substituir os números nas tags <det nItem="x">
for det_tag in det_tags:
    det_tag['nItem'] = str(numero)
    numero += 1

# Salvar o resultado de volta no arquivo XML
with open('seuarquivo_modificado.xml', 'w') as modified_xml_file:
    modified_xml_file.write(str(soup))

print("Números nas tags <det nItem=\"x\"> foram substituídos com sucesso.")
