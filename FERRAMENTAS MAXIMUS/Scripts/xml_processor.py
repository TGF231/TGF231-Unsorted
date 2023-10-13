from bs4 import BeautifulSoup

# Abrir o arquivo 1.xml para leitura
with open('1.xml', 'r') as xml_file1:
    xml_content1 = xml_file1.read()

# Analisar o conteúdo do arquivo 1.xml usando BeautifulSoup
soup1 = BeautifulSoup(xml_content1, 'xml')

# Encontrar todas as tags <cProd> em 1.xml
cprod_tags1 = soup1.find_all('cProd')

# Abrir o arquivo 2.xml para leitura
with open('2.xml', 'r') as xml_file2:
    xml_content2 = xml_file2.read()

# Analisar o conteúdo do arquivo 2.xml usando BeautifulSoup
soup2 = BeautifulSoup(xml_content2, 'xml')

# Encontrar todas as tags <cProd> em 2.xml
cprod_tags2 = soup2.find_all('cProd')

# Verificar se o número de tags <cProd> nos dois arquivos é o mesmo
if len(cprod_tags1) == len(cprod_tags2):
    # Substituir os valores das tags <cProd> em 2.xml pelos valores de 1.xml
    for i in range(len(cprod_tags1)):
        cprod_tags2[i].string = cprod_tags1[i].text

    # Salvar o resultado de volta em 2.xml
    with open('2.xml', 'w') as xml_file2:
        xml_file2.write(str(soup2))

    print("Valores das tags <cProd> em 2.xml foram substituídos com sucesso pelos valores de 1.xml.")
else:
    print("O número de tags <cProd> nos dois arquivos é diferente. Não é possível fazer a substituição.")
