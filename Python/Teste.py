import re


def reescrever_pessoas_id(arquivo_entrada, arquivo_saida, id_inicial=1):
    """
    Reescreve o campo PESSOAS_ID no script SQL de um arquivo de entrada e salva no arquivo de saída.

    :param arquivo_entrada: Caminho do arquivo de entrada contendo as cláusulas SQL.
    :param arquivo_saida: Caminho do arquivo de saída para salvar o script atualizado.
    :param id_inicial: Número inicial para PESSOAS_ID.
    """
    # Lê o conteúdo do arquivo de entrada
    with open(arquivo_entrada, 'r', encoding='utf-8') as file:
        linhas = file.readlines()

    # Expressão regular para encontrar as cláusulas SQL e o campo PESSOAS_ID
    padrao = r"(UPDATE OR INSERT INTO PESSOAS.*?VALUES \()\d+"

    novo_id = id_inicial

    linhas_atualizadas = []

    for linha in linhas:
        if "UPDATE OR INSERT INTO PESSOAS" in linha:
            # Substituir o ID apenas em linhas relevantes
            linha_atualizada = re.sub(
                padrao, lambda m: f"{m.group(1)}{novo_id}", linha)
            novo_id += 1
        else:
            linha_atualizada = linha

        linhas_atualizadas.append(linha_atualizada)

    # Salva as linhas atualizadas no arquivo de saída
    with open(arquivo_saida, 'w', encoding='utf-8') as file:
        file.writelines(linhas_atualizadas)

    print(f"Script atualizado salvo em: {arquivo_saida}")


# Caminhos dos arquivos
arquivo_entrada = r"C:\\Users\\User\\Documents\\Github\\pessoal\\Python\\input.txt"
arquivo_saida = r"C:\\Users\\User\\Documents\\Github\\pessoal\\Python\\results.txt"

# Chamada da função
reescrever_pessoas_id(arquivo_entrada, arquivo_saida, id_inicial=1)
