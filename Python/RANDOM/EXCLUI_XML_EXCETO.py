import os
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
import xml.etree.ElementTree as ET
from send2trash import send2trash
import threading

NS = {'ns': 'http://www.portalfiscal.inf.br/nfe'}

# Variáveis globais
pasta_atual = ""
arquivos_para_excluir = []  # lista de NOMES de arquivos (não caminho completo)

def selecionar_pasta():
    global pasta_atual
    pasta = filedialog.askdirectory(title="Selecione a pasta com os XMLs")
    if pasta:
        pasta_atual = os.path.normpath(pasta)  # normaliza o caminho
        entry_pasta.delete(0, tk.END)
        entry_pasta.insert(0, pasta_atual)
        txt_resultado.delete(1.0, tk.END)
        lbl_contagem.config(text="")
        btn_executar.config(state='disabled')
        global arquivos_para_excluir
        arquivos_para_excluir = []

def extrair_nNF(arquivo_xml):
    try:
        tree = ET.parse(arquivo_xml)
        root = tree.getroot()
        elem = root.find('.//ns:nNF', NS)
        if elem is not None:
            return elem.text.strip()
        else:
            # fallback sem namespace
            for el in root.iter():
                if el.tag.endswith('nNF'):
                    return el.text.strip()
            return None
    except Exception:
        return None

def analisar():
    global pasta_atual, arquivos_para_excluir
    pasta = entry_pasta.get().strip()
    if not pasta or not os.path.isdir(pasta):
        messagebox.showerror("Erro", "Selecione uma pasta válida.")
        return
    pasta_atual = os.path.normpath(pasta)

    numeros_texto = entry_numeros.get().strip()
    if not numeros_texto:
        messagebox.showerror("Erro", "Digite pelo menos um número.")
        return

    # separa por vírgula ou ponto e vírgula
    numeros = numeros_texto.replace(',', ';').split(';')
    numeros = [n.strip() for n in numeros if n.strip()]
    if not numeros:
        messagebox.showerror("Erro", "Nenhum número válido.")
        return

    # lista todos os arquivos .xml na pasta (não recursivo)
    arquivos = [f for f in os.listdir(pasta) 
                if os.path.isfile(os.path.join(pasta, f)) and f.lower().endswith('.xml')]
    if not arquivos:
        messagebox.showinfo("Aviso", "Nenhum arquivo XML encontrado na pasta.")
        return

    txt_resultado.delete(1.0, tk.END)
    arquivos_para_excluir.clear()
    arquivos_na_lista = []
    arquivos_sem_nNF = []

    for nome in arquivos:
        caminho = os.path.join(pasta, nome)
        nNF = extrair_nNF(caminho)
        if nNF is None:
            arquivos_sem_nNF.append(nome)
            continue
        if nNF in numeros:
            arquivos_na_lista.append(nome)
        else:
            arquivos_para_excluir.append(nome)  # guarda só o nome

    # exibe relatório
    txt_resultado.insert(tk.END, f"Arquivos que serão mantidos (nNF na lista): {len(arquivos_na_lista)}\n")
    if arquivos_na_lista:
        txt_resultado.insert(tk.END, "\n".join(arquivos_na_lista) + "\n\n")
    
    txt_resultado.insert(tk.END, f"Arquivos a serem enviados à lixeira (nNF não listado): {len(arquivos_para_excluir)}\n")
    if arquivos_para_excluir:
        txt_resultado.insert(tk.END, "\n".join(arquivos_para_excluir) + "\n\n")
    
    if arquivos_sem_nNF:
        txt_resultado.insert(tk.END, f"Arquivos sem tag <nNF> (ignorados): {len(arquivos_sem_nNF)}\n")
        txt_resultado.insert(tk.END, "\n".join(arquivos_sem_nNF) + "\n")

    lbl_contagem.config(text=f"Total XML: {len(arquivos)} | A excluir: {len(arquivos_para_excluir)} | Mantidos: {len(arquivos_na_lista)} | Ignorados: {len(arquivos_sem_nNF)}")

    if arquivos_para_excluir:
        btn_executar.config(state='normal')
    else:
        btn_executar.config(state='disabled')
        messagebox.showinfo("Info", "Nenhum arquivo a excluir. Todos os números estão na lista ou não têm nNF.")

def executar_exclusao():
    global pasta_atual, arquivos_para_excluir
    if not arquivos_para_excluir:
        messagebox.showinfo("Info", "Não há arquivos para excluir.")
        return

    if not messagebox.askyesno("Confirmar", f"Enviar {len(arquivos_para_excluir)} arquivo(s) para a Lixeira?\n\n"
                                 "Esta ação não pode ser desfeita diretamente, mas você pode restaurar da Lixeira."):
        return

    def mover():
        btn_executar.config(state='disabled')
        txt_resultado.insert(tk.END, "\n--- Movendo para a Lixeira ---\n")
        for nome in arquivos_para_excluir:
            caminho = os.path.join(pasta_atual, nome)
            caminho = os.path.normpath(caminho)  # normaliza
            if not os.path.exists(caminho):
                txt_resultado.insert(tk.END, f"✗ Arquivo não encontrado: {nome}\n")
                continue
            try:
                send2trash(caminho)
                txt_resultado.insert(tk.END, f"✓ {nome}\n")
            except Exception as e:
                txt_resultado.insert(tk.END, f"✗ Erro ao mover {nome}: {e}\n")
            txt_resultado.see(tk.END)
            root.update_idletasks()
        txt_resultado.insert(tk.END, f"\nConcluído! {len(arquivos_para_excluir)} arquivo(s) enviados para a Lixeira.\n")
        lbl_contagem.config(text=f"Concluído: {len(arquivos_para_excluir)} arquivos excluídos.")
        btn_executar.config(state='disabled')
        arquivos_para_excluir.clear()

    threading.Thread(target=mover, daemon=True).start()

# --- Interface ---
root = tk.Tk()
root.title("Excluir XMLs por Lista de nNF")
root.geometry("800x600")

frame_pasta = tk.Frame(root)
frame_pasta.pack(pady=5, fill='x', padx=10)
tk.Label(frame_pasta, text="Pasta com XMLs:").pack(side='left')
entry_pasta = tk.Entry(frame_pasta, width=60)
entry_pasta.pack(side='left', padx=5)
btn_pasta = tk.Button(frame_pasta, text="Selecionar...", command=selecionar_pasta)
btn_pasta.pack(side='left')

frame_numeros = tk.Frame(root)
frame_numeros.pack(pady=5, fill='x', padx=10)
tk.Label(frame_numeros, text="nNF permitidos (separados por , ou ;):").pack(side='left')
entry_numeros = tk.Entry(frame_numeros, width=50)
entry_numeros.pack(side='left', padx=5)
btn_analisar = tk.Button(frame_numeros, text="Analisar", command=analisar)
btn_analisar.pack(side='left', padx=5)

btn_executar = tk.Button(root, text="Executar exclusão (Lixeira)", command=executar_exclusao, state='disabled', bg='#ffcccc')
btn_executar.pack(pady=5)

lbl_contagem = tk.Label(root, text="")
lbl_contagem.pack(pady=2)

txt_resultado = scrolledtext.ScrolledText(root, wrap=tk.WORD, width=80, height=25)
txt_resultado.pack(padx=10, pady=5, fill='both', expand=True)

instrucoes = "Instruções:\n1. Selecione a pasta com os arquivos XML.\n2. Digite os números nNF que você quer MANTER (separados por , ou ;).\n3. Clique em 'Analisar' para ver quais serão excluídos.\n4. Clique em 'Executar exclusão' para enviar os arquivos não listados para a Lixeira."
tk.Label(root, text=instrucoes, wraplength=780, justify='left', fg='gray').pack(pady=5)

root.mainloop()