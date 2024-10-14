import re
import os

# Função para corrigir o WHERE de cada UPDATE statement
def corrigir_where(sql_file):
    with open(sql_file, 'r', encoding='utf-8') as file:
        sql_content = file.read()

    # Padrão regex para encontrar o WHERE seguido por uma condição numérica (e.g., WHERE id = 1)
    pattern = re.compile(r"(WHERE\s+\w+\s*=\s*)(\d+)", re.IGNORECASE)
    
    # Substituindo os números no WHERE com uma sequência começando de 100, pulando o número 179
    nova_sequencia = 100
    def substitui(match):
        nonlocal nova_sequencia
        # Pular o número 179
        if nova_sequencia == 179:
            nova_sequencia += 1
        result = f"{match.group(1)}{nova_sequencia}"
        nova_sequencia += 1
        return result

    # Usar a função substitui para cada padrão encontrado
    sql_corrigido = re.sub(pattern, substitui, sql_content)

    # Salvar o arquivo SQL corrigido
    novo_arquivo = sql_file.replace(".sql", "_corrigido.sql")
    with open(novo_arquivo, 'w', encoding='utf-8') as file:
        file.write(sql_corrigido)

    print(f"Arquivo corrigido salvo como: {novo_arquivo}")

# Obter o caminho do diretório do script atual
script_dir = os.path.dirname(os.path.abspath(__file__))

# Definir o caminho do arquivo SQL dentro do diretório do script
arquivo_sql = os.path.join(script_dir, 'atualizacoes.sql')

# Corrigir o arquivo
corrigir_where(arquivo_sql)
