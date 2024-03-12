# Função para calcular o valor do ICMS com base na alíquota
def calcular_icms(base_calculo, aliquota):
    return base_calculo * (aliquota / 100)

# Abrir o arquivo de texto SPED para leitura e criar um novo arquivo para escrita das modificações
with open(r"C:\Users\thiag\OneDrive\Área de Trabalho\SPEDFISCAL_2024_02 - FEV.TXT", "r") as file, open(r"C:\Users\thiag\OneDrive\Área de Trabalho\SPEDFISCAL.TXT", "w") as output_file:
    c100_info = None  # Variável para armazenar informações do registro C100 atual
    
    # Iterar sobre cada linha do arquivo
    for line in file:
        # Remover espaços em branco e quebras de linha e, em seguida, separar cada campo usando o caractere '|'
        fields = line.strip().split("|")
        
        # Checar se a linha é um registro C100 e processar conforme necessário
        if fields[1] == "C100":
            # Modificar os campos especificados (21 e 22)
            base_calculo = float(fields[21].replace(",", "."))
            novo_icms = calcular_icms(base_calculo, 18)
            fields[21] = "{:.2f}".format(base_calculo).replace(".", ",")
            fields[22] = "{:.2f}".format(novo_icms).replace(".", ",")
            
            # Armazenar informações do registro C100 atual
            c100_info = fields
            
            # Escrever o registro C100 modificado no arquivo
            output_file.write("|".join(fields) + "\n")
            
        elif fields[1] == "C190":
            # Modificar os campos especificados (2, 4, 6 e 7)
            cst_icms = fields[2]
            if cst_icms == "000" and fields[4] == "12,00":
                fields[4] = "18,00"  # Modificar alíquota para 18%
                base_calculo = float(fields[6].replace(",", "."))
                novo_icms = calcular_icms(base_calculo, 18)
                fields[7] = "{:.2f}".format(novo_icms).replace(".", ",")
                
            # Escrever o registro C190 modificado no arquivo
            output_file.write("|".join(fields) + "\n")
            
        else:
            # Escrever outras linhas no arquivo modificado
            output_file.write("|".join(fields) + "\n")

# Mensagem de conclusão
print("Alterações realizadas com sucesso. Arquivo 'sped_modificado.txt' criado com as modificações.")
