import os
import re
import openpyxl
import customtkinter as ctk
from tkinter import filedialog, messagebox

def extrair_conteudo_entre_tags(arquivo_xml, tag_agrupamento_inicio, tag_agrupamento_fim, tags_inicio, tags_final):
    try:
        with open(arquivo_xml, 'r', encoding='utf-8-sig') as file:
            xml_content = file.read()

        # Busca o número de agrupamento (tag_agrupamento)
        num_agrupamento = re.search(fr'{tag_agrupamento_inicio}(.*?){tag_agrupamento_fim}', xml_content).group(1).strip()
        caminho_arquivo = os.path.join(diretorio, arquivo_xml)

        # Inicializa dicionários para armazenar as contagens e os conteúdos
        contagens_tags = {}
        conteudos = []

        # Itera sobre os textos de início e fim especificados
        for texto_inicio, texto_final in zip(tags_inicio, tags_final):
            # Busca o conteúdo entre os textos especificados
            padrao = re.escape(texto_inicio) + r'(.*?)' + re.escape(texto_final)
            conteudos_temporarios = re.findall(padrao, xml_content, re.DOTALL)

            # Atualiza as contagens
            for _ in conteudos_temporarios:
                if texto_inicio in contagens_tags:
                    contagens_tags[texto_inicio] += 1
                else:
                    contagens_tags[texto_inicio] = 1

            # Adiciona os conteúdos temporários à lista principal
            conteudos.extend(conteudos_temporarios)

        # Retorna o número de agrupamento, as contagens das tags e os conteúdos
        return num_agrupamento, contagens_tags, conteudos
    
    except Exception as e:
        print(f"Erro ao processar o arquivo {arquivo_xml}: {e}")
        return None, None, None

def contar_arquivos_xml(diretorio):
    # Conta quantos arquivos XML existem no diretório
    arquivos_xml = [arquivo for arquivo in os.listdir(diretorio) if arquivo.lower().endswith('.xml')]
    return len(arquivos_xml)

def criar_tabela_xlsx(diretorio, tag_agrupamento_inicio, tag_agrupamento_fim, tags_inicio, tags_final, contagens_tags):
    # Verifica se o arquivo Excel existente precisa ser excluído
    excel_file = os.path.join(diretorio, "conteudo_entre_tags.xlsx")
    if os.path.exists(excel_file):
        os.remove(excel_file)

    # Cria um novo arquivo Excel
    workbook = openpyxl.Workbook()
    worksheet = workbook.active
    worksheet.title = "Conteúdo entre Tags"

    # Cabeçalhos dinâmicos
    headers = [tag_agrupamento_inicio]
    for tag, count in sorted(contagens_tags.items(), key=lambda item: item[1], reverse=True):
        headers.append(tag)
        headers.append(f"{tag}2")

    for col, header in enumerate(headers, start=1):
        worksheet.cell(row=1, column=col, value=header)

    # Itera sobre os arquivos XML e extrai os valores de cada tag
    row = 2
    for arquivo_xml in os.listdir(diretorio):
        if not arquivo_xml.lower().endswith('.xml'):
            continue
        caminho_arquivo = os.path.join(diretorio, arquivo_xml)
        num_agrupamento, contagens_tags, conteudos = extrair_conteudo_entre_tags(caminho_arquivo, tag_agrupamento_inicio, tag_agrupamento_fim, tags_inicio, tags_final)
        if num_agrupamento and conteudos:
            # Insere o número de agrupamento na primeira coluna
            worksheet.cell(row=row, column=1, value=num_agrupamento.strip())

            # Insere os conteúdos de cada tag/texto de início em colunas subsequentes
            for i, conteudo in enumerate(conteudos, start=2):
                worksheet.cell(row=row, column=i, value=conteudo.strip())
                
            row += 1

    # Salva o arquivo Excel
    workbook.save(excel_file)
    messagebox.showinfo("Concluído", f"Tabela Excel criada com sucesso em: {excel_file}")

def selecionar_diretorio(entry_widget, qtd_arquivos_label):
    diretorio = filedialog.askdirectory()
    entry_widget.delete(0, ctk.END)
    entry_widget.insert(0, diretorio)

    # Verifica quantos arquivos XML existem no diretório selecionado
    qtd_arquivos = contar_arquivos_xml(diretorio)
    qtd_arquivos_label.configure(text=f"Quantidade de arquivos XML: {qtd_arquivos}")

def verificar_leitura_arquivos(diretorio, tag_agrupamento_inicio, tag_agrupamento_fim, tags_inicio, tags_final):
    for arquivo_xml in os.listdir(diretorio):
        if not arquivo_xml.lower().endswith('.xml'):
            continue
        caminho_arquivo = os.path.join(diretorio, arquivo_xml)
        _, _, conteudos = extrair_conteudo_entre_tags(diretorio, tag_agrupamento_inicio, tag_agrupamento_fim, tags_inicio, tags_final)  # Ajuste aqui
        if conteudos is None:
            messagebox.showerror("Erro", f"Erro ao ler o arquivo '{arquivo_xml}'. Verifique se o conteúdo está correto.")
            return False
    return True

def iniciar_extracao(diretorio_entry, tag_agrupamento_inicio_entry, tag_agrupamento_fim_entry, tags_inicio_entry, tags_final_entry, qtd_arquivos_label):
    diretorio = diretorio_entry.get().strip()
    caminho_arquivo = os.path.join(diretorio, arquivo_xml)
    tag_agrupamento_inicio = tag_agrupamento_inicio_entry.get().strip()
    tag_agrupamento_fim = tag_agrupamento_fim_entry.get().strip()
    tags_inicio = tags_inicio_entry.get().strip().split(',')
    tags_final = tags_final_entry.get().strip().split(',')
    _, contagens_tags, _ = extrair_conteudo_entre_tags(caminho_arquivo, tag_agrupamento_inicio, tag_agrupamento_fim, tags_inicio, tags_final)

    # Verifica se os arquivos XML estão sendo lidos corretamente
    if not verificar_leitura_arquivos(caminho_arquivo, tag_agrupamento_inicio, tag_agrupamento_fim, tags_inicio, tags_final):
        return

    criar_tabela_xlsx(diretorio, tag_agrupamento_inicio, tag_agrupamento_fim, tags_inicio, tags_final, contagens_tags)

def abrir_janela_ajuda():
    ajuda_janela = ctk.CTkToplevel()
    ajuda_janela.title("Ajuda")
    ajuda_janela.geometry("570x240")
    ajuda_janela.resizable(False, False)
    ajuda_janela.grab_set()  # Torna a janela modal
    
    descricao = ("Esta ferramenta extrai conteúdos específicos de arquivos XML e guarda em uma tabela XLSX.\n\n\n"
                 "Como utilizar:\n\n"
                 "1. Selecione o diretório/pasta contendo os arquivos XML.\n\n"
                 "2. Insira o texto de início e fim para capturar o grupo de agrupamento.\n"
                 "Este agrupamento serve para manter os dados de um mesmo xml em ordem na tabela.\n\n"
                 "3. Insira o texto de início e fim para selecionar os conteúdos que deseja extrair.\n"
                 "O conteúdo extraído será encontrar entre o início e fim, não irá constar o texto de início ou fim.\n\n"
                 "4. Clique em 'Extrair' para gerar a tabela com os dados.\n\n")
    
    ctk.CTkLabel(ajuda_janela, text=descricao, justify="left").place(x=20, y=20)

def criar_interface_grafica():
    root = ctk.CTk()
    root.title("WyuMeg - XML Scrapper")
    icon_path = os.path.join(os.path.dirname(__file__), "W-blackbg.ico")
    root.iconbitmap(default=icon_path)
    root.iconbitmap(icon_path)
    root.resizable(False, False)
    ctk.CTkLabel(root, text="XML Scrapper", font=("Helvetica", 20)).place(x=20, y=20)
    ctk.CTkButton(root, text="Help", command=abrir_janela_ajuda).place(x=360, y=20)

    # Label e Entry para o diretório
    ctk.CTkLabel(root, text="Caminho do diretório:").place(x=20, y=60)
    diretorio_entry = ctk.CTkEntry(root, width=300)
    diretorio_entry.place(x=200, y=60)
    ctk.CTkButton(root, text="Selecionar Diretório", command=lambda: selecionar_diretorio(diretorio_entry, qtd_arquivos_label)).place(x=360, y=100)

    # Label para a quantidade de arquivos XML
    qtd_arquivos_label = ctk.CTkLabel(root, text="Quantidade de arquivos XML: 0")
    qtd_arquivos_label.place(x=20, y=100)

    # Label e Entry para a texto de agrupamento início
    ctk.CTkLabel(root, text="Agrupamento início:").place(x=20, y=140)
    tag_agrupamento_inicio_entry = ctk.CTkEntry(root, width=300)
    tag_agrupamento_inicio_entry.place(x=200, y=140)

    # Label e Entry para a tag de agrupamento fim
    ctk.CTkLabel(root, text="Agrupamento fim:").place(x=20, y=180)
    tag_agrupamento_fim_entry = ctk.CTkEntry(root, width=300)
    tag_agrupamento_fim_entry.place(x=200, y=180)

    # Label e Entry para as texto de início
    ctk.CTkLabel(root, text="Texto de início\n(separado por vírgula):").place(x=20, y=220)
    tags_inicio_entry = ctk.CTkEntry(root, width=300)
    tags_inicio_entry.place(x=200, y=220)

    # Label e Entry para as texto de fim
    ctk.CTkLabel(root, text="Texto de fim\n(separado por vírgula):").place(x=20, y=260)
    tags_final_entry = ctk.CTkEntry(root, width=300)
    tags_final_entry.place(x=200, y=260)

    # Botão para iniciar a extração
    ctk.CTkButton(root, text="Iniciar Extração", command=lambda: iniciar_extracao(diretorio_entry, tag_agrupamento_inicio_entry, tag_agrupamento_fim_entry, tags_inicio_entry, tags_final_entry, qtd_arquivos_label)).place(x=360, y=300)

    root.geometry("530x360")
    root.mainloop()

if __name__ == "__main__":
    criar_interface_grafica()
