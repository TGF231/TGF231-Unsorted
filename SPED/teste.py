import contextlib
import pandas as pd


def EmptyValue(valor):
    # Se o valor for NaN, retornar string vazia, caso contrário retornar o valor como string
    return '' if pd.isna(valor) else str(valor).zfill(2)


def corrigir_C170(sped_lines, df_excel):
    sped_modificado = []
    c100_anterior = None  # Para armazenar o registro C100 anterior
    nf_atual = 0
    modelo_atual = 0
    modificando = False
    totalizadores = {'VL_MERC': 0.0, 'VL_DESC': 0.0, 'VL_PIS': 0.0, 'VL_COFINS': 0.0}
    encontrou_c170 = False

    for idx, line in enumerate(sped_lines):
        split_line = line.strip().split('|')

        if len(split_line) < 2:
            # Linha inválida ou vazia, ignorar
            continue

        # Detecta o início de um novo bloco C100
        if split_line[1] == 'C100':
            # Atualizar o C100 anterior, se houver
            if c100_anterior:
                if encontrou_c170:
                    c100_anterior[16] = f"{totalizadores['VL_MERC']:.2f}".replace(
                        '.', ',')  # VL_MERC
                    c100_anterior[14] = f"{totalizadores['VL_DESC']:.2f}".replace(
                        '.', ',')  # VL_DESC
                    c100_anterior[26] = f"{
                        totalizadores['VL_PIS']:.2f}".replace('.', ',')  # VL_PIS
                    c100_anterior[27] = f"{totalizadores['VL_COFINS']:.2f}".replace(
                        '.', ',')  # VL_COFINS

                sped_modificado.append('|'.join(c100_anterior))
            # Resetar totalizadores e indicadores
            totalizadores = {'VL_MERC': 0.0, 'VL_DESC': 0.0, 'VL_PIS': 0.0, 'VL_COFINS': 0.0}
            encontrou_c170 = False

            # Armazenar o novo C100
            c100_anterior = split_line.copy()
            nf_atual = split_line[8]
            modelo_atual = split_line[5]
            modificando = not df_excel[
                (df_excel['N NF'] == int(nf_atual)) & (
                    df_excel['Modelo'] == int(modelo_atual))
            ].empty

        elif modificando and split_line[1] == 'C170':
            codigo_produto = split_line[3].replace(',', '').strip()

            try:
                codigo_produto_int = int(codigo_produto)
            except ValueError:
                # Manter a linha inalterada se não for possível converter
                sped_modificado.append(line)
                continue

            # Filtrar a linha do Excel correspondente
            linha_excel = df_excel[
                (df_excel['N NF'] == int(nf_atual)) &
                (df_excel['Modelo'] == int(modelo_atual)) &
                (df_excel['Código'] == codigo_produto_int)
            ]

            if not linha_excel.empty:
                linha_excel = linha_excel.iloc[0]

                CST_PIS = EmptyValue(linha_excel['CST PIS'])
                CST_COFINS = EmptyValue(linha_excel['CST COFINS'])
                BC_PIS = EmptyValue(linha_excel['BC PIS'])
                BC_COFINS = EmptyValue(linha_excel['BC COFINS'])
                VL_PIS = EmptyValue(linha_excel['VL PIS'])
                VL_COFINS = EmptyValue(linha_excel['VL COFINS'])
                AL_PIS = '0,6500'
                AL_COFINS = '3,0000'

                # Acumular os valores para o C100
                with contextlib.suppress(ValueError):
                    totalizadores['VL_MERC'] += float(
                        split_line[7].replace(',', '.'))
                with contextlib.suppress(ValueError):
                    totalizadores['VL_DESC'] += float(
                        split_line[8].replace(',', '.'))
                with contextlib.suppress(ValueError):
                    totalizadores['VL_PIS'] += float(
                        split_line[30].replace(',', '.'))
                with contextlib.suppress(ValueError):
                    totalizadores['VL_COFINS'] += float(
                        split_line[36].replace(',', '.'))

                encontrou_c170 = True

                # Atualizar o registro C170
                split_line[25] = str(CST_PIS)
                split_line[26] = str(BC_PIS)
                split_line[27] = AL_PIS
                split_line[30] = str(VL_PIS)
                split_line[31] = str(CST_COFINS)
                split_line[32] = str(BC_COFINS)
                split_line[33] = AL_COFINS
                split_line[36] = str(VL_COFINS)

                sped_modificado.append('|'.join(split_line))
            else:
                # Manter a linha inalterada se não encontrar correspondência
                sped_modificado.append(line)
        else:
            # Manter a linha inalterada
            if split_line[1] != 'C100':
                sped_modificado.append(line)

    # Após o loop, não esquecer de processar o último C100
    if c100_anterior:
        if encontrou_c170:
            c100_anterior[16] = f"{totalizadores['VL_MERC']:.2f}".replace(
                '.', ',')  # VL_MERC
            c100_anterior[14] = f"{totalizadores['VL_DESC']:.2f}".replace(
                '.', ',')  # VL_DESC
            c100_anterior[26] = f"{totalizadores['VL_PIS']                                   :.2f}".replace('.', ',')  # VL_PIS
            c100_anterior[27] = f"{totalizadores['VL_COFINS']:.2f}".replace(
                '.', ',')  # VL_COFINS

        sped_modificado.append('|'.join(c100_anterior))

    return sped_modificado



def corrigir_C175(sped_lines, df_excel):
    sped_modificado = []
    nf_atual = None  # Para rastrear o registro |C100| corrente
    modelo_atual = None  # Para rastrear o modelo da NF atual
    modificando = False  # Controla se estamos dentro de um grupo C100
    # Dicionário para armazenar somas por combinação de CST + CFOP por NF e Modelo
    valores_c175 = {}
    # Dicionário para rastrear CFOP + CST já processados para cada NF
    cfop_cst_encontrados = {}
    posicoes_c100 = {}  # Para armazenar as posições dos blocos C100 e seus C175 correspondentes
    indice_atual = 0  # Para rastrear a posição no SPED modificado

    for line in sped_lines:
        split_line = line.split('|')

        # Detecta o início de um novo bloco C100
        if split_line[1] == 'C100':
            nf_atual = split_line[8]  # Número da NF
            modelo_atual = split_line[5]  # Modelo da NF
            c100_key = (nf_atual, modelo_atual)
            
            # Ignorar modelo 55
            if modelo_atual == '55':
                modificando = False
                sped_modificado.append(line)
                indice_atual += 1
                continue  # Pular para a próxima linha
            
            modificando = not df_excel[
                (df_excel['N NF'] == int(nf_atual)) & (
                    df_excel['Modelo'] == int(modelo_atual))
            ].empty

            # Armazenar a posição inicial do bloco C100
            if modificando:
                posicoes_c100[c100_key] = {
                    'inicio': indice_atual,
                    'c175_fim': indice_atual
                }

                # Agrupar os valores do Excel por CFOP e CST apenas para esta NF e modelo
                linhas_excel = df_excel[
                    (df_excel['N NF'] == int(nf_atual)) & (
                        df_excel['Modelo'] == int(modelo_atual))
                ]

                # Resetar o dicionário de somas para esta nota fiscal
                valores_c175[c100_key] = {}

                for _, linha_excel in linhas_excel.iterrows():
                    cfop = linha_excel['CFOP']
                    cst_pis = linha_excel['CST PIS']
                    # Verifica se o valor é string e converte para float
                    quantidade = float(str(linha_excel['Quantidade']).replace(
                        ',', '.')) if pd.notna(linha_excel['Quantidade']) else 0.0
                    VL_UN = float(str(linha_excel['Valor Un']).replace(
                        ',', '.')) if pd.notna(linha_excel['Valor Un']) else 0.0
                    VL_DESC = float(str(linha_excel['Desconto']).replace(
                        ',', '.')) if pd.notna(linha_excel['Desconto']) else 0.0
                    BC_PIS = float(str(linha_excel['BC PIS']).replace(
                        ',', '.')) if pd.notna(linha_excel['BC PIS']) else 0.0
                    BC_COFINS = float(str(linha_excel['BC COFINS']).replace(
                        ',', '.')) if pd.notna(linha_excel['BC COFINS']) else 0.0
                    VL_PIS = float(str(linha_excel['VL PIS']).replace(
                        ',', '.')) if pd.notna(linha_excel['VL PIS']) else 0.0
                    VL_COFINS = float(str(linha_excel['VL COFINS']).replace(
                        ',', '.')) if pd.notna(linha_excel['VL COFINS']) else 0.0
                    
                    VL_OPER = quantidade * VL_UN

                    # Criar chave de agrupamento por CFOP + CST_PIS
                    cst_cfop_classe = (cfop, cst_pis)

                    if cst_cfop_classe not in valores_c175[c100_key]:
                        # Inicializa os valores somados para a combinação CFOP + CST
                        valores_c175[c100_key][cst_cfop_classe] = {
                            'BC_PIS': 0.0, 'BC_COFINS': 0.0, 'VL_PIS': 0.0, 'VL_COFINS': 0.0, 'VL_OPER': 0.0, 'VL_DESC': 0.0
                        }

                    # Somar os valores para cada combinação CFOP + CST
                    valores_c175[c100_key][cst_cfop_classe]['BC_PIS'] += BC_PIS
                    valores_c175[c100_key][cst_cfop_classe]['BC_COFINS'] += BC_COFINS
                    valores_c175[c100_key][cst_cfop_classe]['VL_PIS'] += VL_PIS
                    valores_c175[c100_key][cst_cfop_classe]['VL_COFINS'] += VL_COFINS
                    valores_c175[c100_key][cst_cfop_classe]['VL_OPER'] += VL_OPER
                    valores_c175[c100_key][cst_cfop_classe]['VL_DESC'] += VL_DESC

        # Verificar se estamos no registro correto (C175)
        if modificando and split_line[1] == 'C175':
            cfop_c175 = split_line[2]  # CFOP no registro C175
            cst_pis_c175 = split_line[5]  # CST PIS no registro C175
            cst_cfop_classe = (cfop_c175, cst_pis_c175)

            # Se a combinação existir, atualizar o registro
            if cst_cfop_classe in valores_c175[c100_key]:
                # Atualiza os valores no registro C175 com as somas acumuladas
                split_line[6] = f"{valores_c175[c100_key][cst_cfop_classe]['BC_PIS']:.2f}".replace(
                    '.', ',') if valores_c175[c100_key][cst_cfop_classe]['BC_PIS'] != 0 else ''
                split_line[10] = f"{valores_c175[c100_key][cst_cfop_classe]['VL_PIS']:.2f}".replace(
                    '.', ',') if valores_c175[c100_key][cst_cfop_classe]['VL_PIS'] != 0 else ''
                split_line[12] = f"{valores_c175[c100_key][cst_cfop_classe]['BC_COFINS']:.2f}".replace(
                    '.', ',') if valores_c175[c100_key][cst_cfop_classe]['BC_COFINS'] != 0 else ''
                split_line[16] = f"{valores_c175[c100_key][cst_cfop_classe]['VL_COFINS']:.2f}".replace(
                    '.', ',') if valores_c175[c100_key][cst_cfop_classe]['VL_COFINS'] != 0 else ''

                # Marcar como encontrado
                cfop_cst_encontrados.setdefault(
                    c100_key, set()).add(cst_cfop_classe)

                # Atualizar a posição do último C175 dentro do bloco C100
                posicoes_c100[c100_key]['c175_fim'] = indice_atual

            # Adicionar a linha modificada
            sped_modificado.append('|'.join(split_line))

        else:
            # Manter a linha sem modificação
            sped_modificado.append(line)

        indice_atual += 1  # Atualizar o índice para cada linha processada

    # Após processar todas as linhas, adicionar registros C175 faltantes
    for c100_key, posicoes in posicoes_c100.items():
        nf_atual, modelo_atual = c100_key
        for cst_cfop_classe, valores in valores_c175[c100_key].items():
            if cst_cfop_classe not in cfop_cst_encontrados.get(c100_key, set()):
                cfop, cst_pis = cst_cfop_classe
                cst_cofins = cst_pis  # Assumindo que o CST COFINS é o mesmo que o CST PIS

                # Criar o novo registro C175 conforme o layout fornecido
                novo_registro_c175 = [
                    "|C175",  # Campo 1: REG
                    cfop,  # Campo 2: CFOP
                    f"{valores['VL_OPER']:.2f}".replace(
                        '.', ','),  # Campo 3: VL_OPR
                    f"{valores['VL_DESC']:.2f}".replace(
                        '.', ','),  # Campo 4: VL_DESC
                    cst_pis,  # Campo 5: CST_PIS
                    f"{valores['BC_PIS']:.2f}".replace(
                        '.', ','),  # Campo 6: VL_BC_PIS
                    "0,6500",  # Campo 7: ALIQ_PIS
                    "",  # Campo 8: QUANT_BC_PIS
                    "",  # Campo 9: ALIQ_PIS_QUANT
                    f"{valores['VL_PIS']:.2f}".replace(
                        '.', ','),  # Campo 10: VL_PIS
                    cst_cofins,  # Campo 11: CST_COFINS
                    f"{valores['BC_COFINS']:.2f}".replace(
                        '.', ','),  # Campo 12: VL_BC_COFINS
                    "3,0000",  # Campo 13: ALIQ_COFINS
                    "",  # Campo 14: QUANT_BC_COFINS
                    "",  # Campo 15: ALIQ_COFINS_QUANT
                    f"{valores['VL_COFINS']:.2f}".replace(
                        '.', ','),  # Campo 16: VL_COFINS
                    "",  # Campo 17: COD_CTA
                    "",  # Campo 18: INFO_COMPL
                    f"\n"
                ]

                # Inserir o novo registro logo após o último C175 correspondente ao C100
                posicao_insercao = posicoes['c175_fim'] + 1
                sped_modificado.insert(
                    posicao_insercao, '|'.join(novo_registro_c175))

                # Atualizar a posição do último C175 para a próxima inserção
                posicoes_c100[c100_key]['c175_fim'] = posicao_insercao

    return sped_modificado

# Carregar o arquivo Excel, forçando as colunas a serem strings
df_excel = pd.read_excel(
    r'C:\\Users\\User\\Desktop\\mirante\\sped.xlsx',
    sheet_name='Relatório NF-e',
    # Garantir que essas colunas sejam strings
    dtype={'CST PIS': str, 'CST COFINS': str, 'CFOP': str}
)

# Carregar o arquivo SPED em formato de texto
with open(r'C:\\Users\\User\\Desktop\\mirante\\sped.txt', 'r', encoding='latin1') as file:
    sped_lines = file.readlines()

# Aplicar as modificações 1 (C170)
sped_modificado_c170 = corrigir_C170(sped_lines, df_excel)

# Aplicar as modificações 2 (C175) sobre o resultado da primeira modificação
sped_modificado = corrigir_C175(sped_modificado_c170, df_excel)

# Aplicar as modificações 3 (C100) sobre o resultado da segunda modificação

# Salvar o arquivo SPED modificado
with open(r'C:\\Users\\User\\Desktop\\mirante\\teste.txt', 'w', encoding='latin1') as file:
    file.writelines(sped_modificado)