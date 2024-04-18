import os
import re

def extrair_nNF(arquivo_xml):
    try:
        with open(arquivo_xml, 'r', encoding='utf-8') as file:
            xml_content = file.read()

        # Buscar o texto entre as tags <nNF> e </nNF>
        nNF_texts = re.findall(r'<chNFe>(.*?)</chNFe>', xml_content, re.DOTALL)

        if nNF_texts:
            return nNF_texts
        else:
            print(f"Nenhum texto foi encontrado entre as tags <nNF> e </nNF> no arquivo {arquivo_xml}")
            return None
    except Exception as e:
        print(f"Erro ao processar o arquivo {arquivo_xml}: {e}")
        return None

def main(diretorio):
    # Verificar se o diretório existe
    if not os.path.isdir(diretorio):
        print("O diretório especificado não existe.")
        return
    
    # Lista todos os arquivos no diretório
    arquivos_xml = [arquivo for arquivo in os.listdir(diretorio) if arquivo.endswith('.xml')]
    
    # Itera sobre os arquivos XML e extrai os valores de nNF
    for arquivo_xml in arquivos_xml:
        caminho_arquivo = os.path.join(diretorio, arquivo_xml)
        nNF = extrair_nNF(caminho_arquivo)
        if nNF:
            print(f"Arquivo: {arquivo_xml}, Textos entre as tags <nNF> e </nNF>: {nNF}")

if __name__ == "__main__":
    diretorio = input("Digite o caminho para o diretório contendo os arquivos XML: ")
    main(diretorio)
