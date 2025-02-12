import pandas as pd
import tkinter as tk
from tkinter import filedialog, messagebox
from tkinter import ttk
import os

def selecionar_arquivo_sped():
    caminho_arquivo = filedialog.askopenfilename(
        title="Selecione o arquivo SPED",
        filetypes=[("Arquivos de texto", "*.txt"), ("Todos os arquivos", "*.*")]
    )
    entrada_arquivo_sped.delete(0, tk.END)
    entrada_arquivo_sped.insert(0, caminho_arquivo)

def selecionar_local_salvar():
    caminho_pasta = filedialog.askdirectory(
        title="Selecione o local para salvar o arquivo Excel"
    )
    entrada_local_salvar.delete(0, tk.END)
    entrada_local_salvar.insert(0, caminho_pasta)

def processar_arquivo():
    caminho_sped = entrada_arquivo_sped.get()
    local_salvar = entrada_local_salvar.get()
    tipo_registro = combobox_tipo.get()

    if not caminho_sped or not local_salvar or not tipo_registro:
        messagebox.showerror("Erro", "Por favor, selecione o arquivo SPED, o local para salvar e o tipo de registro.")
        return

    c100_records = []

    try:
        with open(caminho_sped, 'r', encoding='latin-1') as file:
            for line in file:
                line = line.strip()
                if not line:
                    continue

                partes = line.split('|')

                if partes[1] == 'C100':
                    registro = partes[1:]
                    c100_records.append(registro)

        if c100_records:
            headers = [
                'REG', 'IND_OPER', 'IND_EMIT', 'COD_PART', 'COD_MOD', 'COD_SIT',
                'SER', 'NUM_DOC', 'CHV_NFE', 'DT_DOC', 'DT_E_S', 'VL_DOC', 'IND_PGTO',
                'VL_DESC', 'VL_ABAT_NT', 'VL_MERC', 'IND_FRT', 'VL_FRT', 'VL_SEG',
                'VL_OUT_DA', 'VL_BC_ICMS', 'VL_ICMS', 'VL_BC_ICMS_ST', 'VL_ICMS_ST',
                'VL_IPI', 'VL_PIS', 'VL_COFINS', 'VL_PIS_ST', 'VL_COFINS_ST', ''
            ]
            df = pd.DataFrame(c100_records, columns=headers)

            # Filtra os registros conforme o tipo selecionado
            if tipo_registro == 'Entradas':
                df_filtrado = df[df['IND_OPER'] == '0']
            elif tipo_registro == 'Saídas':
                df_filtrado = df[df['IND_OPER'] == '1']
            else:
                df_filtrado = df

            # Converte campos numéricos
            colunas_numericas = [
                'VL_DOC', 'VL_DESC', 'VL_ABAT_NT', 'VL_MERC', 'VL_FRT',
                'VL_SEG', 'VL_OUT_DA', 'VL_BC_ICMS', 'VL_ICMS', 'VL_BC_ICMS_ST',
                'VL_ICMS_ST', 'VL_IPI', 'VL_PIS', 'VL_COFINS', 'VL_PIS_ST', 'VL_COFINS_ST'
            ]

            for col in colunas_numericas:
                if col in df_filtrado.columns:
                    df_filtrado.loc[:, col] = df_filtrado[col].str.replace(',', '.').astype(float)

            nome_base_sped = os.path.splitext(os.path.basename(caminho_sped))[0]
            nome_arquivo_excel = os.path.join(local_salvar, f'{nome_base_sped}_{tipo_registro}.xlsx')

            df_filtrado.to_excel(nome_arquivo_excel, index=False, engine='openpyxl')
            messagebox.showinfo("Sucesso", f"Arquivo Excel gerado com sucesso em:\n{nome_arquivo_excel}")
        else:
            messagebox.showinfo("Informação", "Nenhum registro C100 encontrado no arquivo SPED.")
    except Exception as e:
        messagebox.showerror("Erro", f"Ocorreu um erro ao processar o arquivo:\n{e}")

app = tk.Tk()
app.title("Processador de Arquivo SPED")

tk.Label(app, text="Arquivo SPED:").grid(row=0, column=0, padx=10, pady=10, sticky="e")
entrada_arquivo_sped = tk.Entry(app, width=50)
entrada_arquivo_sped.grid(row=0, column=1, padx=10, pady=10)
botao_selecionar_arquivo = tk.Button(app, text="Selecionar", command=selecionar_arquivo_sped)
botao_selecionar_arquivo.grid(row=0, column=2, padx=10, pady=10)

tk.Label(app, text="Local para salvar o Excel:").grid(row=1, column=0, padx=10, pady=10, sticky="e")
entrada_local_salvar = tk.Entry(app, width=50)
entrada_local_salvar.grid(row=1, column=1, padx=10, pady=10)
botao_selecionar_local = tk.Button(app, text="Selecionar", command=selecionar_local_salvar)
botao_selecionar_local.grid(row=1, column=2, padx=10, pady=10)

tk.Label(app, text="Tipo de Registro:").grid(row=2, column=0, padx=10, pady=10, sticky="e")
combobox_tipo = ttk.Combobox(app, values=["Entradas", "Saídas"], state="readonly")
combobox_tipo.grid(row=2, column=1, padx=10, pady=10)
combobox_tipo.set("Entradas")

botao_processar = tk.Button(app, text="Processar Arquivo", command=processar_arquivo)
botao_processar.grid(row=3, column=0, columnspan=3, pady=20)

app.mainloop()
