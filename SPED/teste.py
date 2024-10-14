import pandas as pd

def SPEDReplace(sped_lines, df_excel):
    sped_modificado = []
    nf_atual = None
    modificando = False
    for line in sped_lines:
        split_line = line.split('|')
        
        if split_line[1] == 'C100':
            nf_atual = split_line[8]
            modelo_atual = split_line[5]
            modificando = False 
            
            # Verificar se existe essa NF e Modelo no Excel
            if not df_excel[(df_excel['N NF'] == int(nf_atual)) & (df_excel['Modelo'] == int(modelo_atual))].empty:
                modificando = True
        
        # Verificar se estamos modificando o bloco corrente
        if modificando and split_line[1] in ['C170', 'C175']:
            codigo_produto = split_line[3].replace(',', '').strip()  # Limpar o código do produto
            
            # Tentar converter o código para inteiro, ignorar se não for possível
            try:
                codigo_produto_int = int(codigo_produto)
            except ValueError:
                sped_modificado.append(line)  # Mantém a linha inalterada se não for possível
                continue
            
            # Filtrar as linhas do Excel com base na NF, Modelo e Código do Produto
            linha_excel = df_excel[
                (df_excel['N NF'] == int(nf_atual)) &
                (df_excel['Modelo'] == int(modelo_atual)) &
                (df_excel['Código'] == codigo_produto_int)
            ]
            
            if not linha_excel.empty:
                quantidade = float(linha_excel.iloc[0]['Quantidade'].replace(',', '.'))
                valor_unitario = float(linha_excel.iloc[0]['Valor Un'].replace(',', '.'))
                
                # Inicializar desconto como 0.0
                desconto = 0.0

                # Verificar se a coluna Desconto existe e tem valor válido
                if 'Desconto' in linha_excel.columns and pd.notna(linha_excel.iloc[0]['Desconto']):
                    desconto = linha_excel.iloc[0]['Desconto']

                    # Se for string, substituir a vírgula por ponto e converter para float
                    if isinstance(desconto, str):
                        desconto = float(desconto.replace(',', '.'))
                    else:
                        desconto = float(desconto)
                
                valor_total = quantidade * valor_unitario - desconto
                
                # Formatar o valor total para string com vírgula como separador decimal
                valor_total_formatado = f"{valor_total:.2f}".replace('.', ',')
                
                # Alterando quantidade pelo valor do Excel
                split_line[7] = valor_total_formatado
            
            # Recombinar a linha modificada
            sped_modificado.append('|'.join(split_line))
        else:
            # Manter a linha sem modificação
            sped_modificado.append(line)

    return sped_modificado

# Carregar o arquivo Excel
df_excel = pd.read_excel(r'C:\\Users\\User\\Desktop\\mirante\\sped.xlsx', sheet_name='Relatório NF-e')

# Carregar o arquivo SPED em formato de texto
with open(r'C:\\Users\\User\\Desktop\\mirante\\sped.txt', 'r', encoding='latin1') as file:
    sped_lines = file.readlines()

# Aplicar as modificações
sped_modificado = SPEDReplace(sped_lines, df_excel)

# Salvar o arquivo SPED modificado
with open(r'C:\\Users\\User\\Desktop\\mirante\\teste.txt', 'w', encoding='latin1') as file:
    file.writelines(sped_modificado)
