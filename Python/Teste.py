import os
import tkinter as tk
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
import tkinter.filedialog as fd
import pandas as pd
import numpy as np

# Classes de processamento de dados
class ExcelProcessor:
    @staticmethod
    def carregar_arquivo(nome_arquivo):
        try:
            if not os.path.isabs(nome_arquivo):
                nome_arquivo = os.path.join(os.getcwd(), nome_arquivo)
            return pd.read_excel(nome_arquivo)
        except Exception as e:
            print(f"Erro: {e}")
            return None

class SQLGenerator:
    @staticmethod
    def inferir_tipo(valor):
        if pd.isna(valor):
            return 'NULL'
        elif isinstance(valor, (int, np.integer)):
            return 'INTEIRO'
        elif isinstance(valor, (float, np.floating)):
            return 'DECIMAL'
        elif isinstance(valor, str):
            return 'TEXTO'
        elif isinstance(valor, bool):
            return 'BOOLEANO'
        else:
            return 'TEXTO'

    @staticmethod
    def formatar_valor(valor, tipo):
        tipo = tipo.upper()
        if tipo == 'NULL':
            return 'NULL'
        elif tipo == 'INTEIRO':
            try: return str(int(valor))
            except: return 'NULL'
        elif tipo == 'DECIMAL':
            try: return str(float(valor))
            except: return 'NULL'
        elif tipo == 'TEXTO':
            return f"'{str(valor).replace("'", "''")}'"
        elif tipo == 'BOOLEANO':
            return '1' if valor else '0'
        else:
            return f"'{str(valor)}'"

    @classmethod
    def gerar_sql(cls, linha, tabela, mapeamento, tipo_sql, modo_where, where_manual, mapeamento_where):
        if tipo_sql == "ATUALIZAR":
            return cls._gerar_update(linha, tabela, mapeamento, modo_where, where_manual, mapeamento_where)
        else:
            return cls._gerar_upsert(linha, tabela, mapeamento)

    @classmethod
    def _gerar_update(cls, linha, tabela, mapeamento, modo_where, where_manual, mapeamento_where):
        clausulas_set = []
        condicoes_where = []
        chave = mapeamento[0]['sql'] if mapeamento else None

        for m in mapeamento:
            valor = cls._processar_valor(linha, m)
            if m['sql'] == chave:
                condicao_chave = f"{m['sql']} = {valor}"
            else:
                clausulas_set.append(f"{m['sql']} = {valor}")

        if modo_where == "Fixo" and where_manual:
            where = where_manual
        elif modo_where == "Colunas" and mapeamento_where:
            where = cls._gerar_clausula_where(linha, mapeamento_where)
        else:
            where = condicao_chave

        return f"UPDATE {tabela} SET {', '.join(clausulas_set)} WHERE {where};"

    @classmethod
    def _gerar_upsert(cls, linha, tabela, mapeamento):
        campos = []
        valores = []
        for m in mapeamento:
            campos.append(m['sql'])
            valores.append(cls._processar_valor(linha, m))
        return f"UPDATE OR INSERT INTO {tabela} ({', '.join(campos)}) VALUES ({', '.join(valores)});"

    @staticmethod
    def _processar_valor(linha, mapeamento):
        valor = linha[mapeamento['excel']] if mapeamento['excel'] in linha.index else mapeamento['excel']
        tipo = mapeamento['sql_format']
        
        if pd.isna(valor) or (isinstance(valor, str) and valor.strip() == ""):
            valor = mapeamento['null'] if mapeamento['null'] else 'NULL'
            tipo = mapeamento['sql_format']
        
        return SQLGenerator.formatar_valor(valor, tipo)

    @staticmethod
    def _gerar_clausula_where(linha, mapeamento_where):
        condicoes = []
        for m in mapeamento_where:
            valor = linha[m['excel']] if m['excel'] in linha.index else m['excel']
            formato = SQLGenerator.formatar_valor(valor, m['sql_format'])
            condicoes.append(f"{m['sql']} = {formato}")
        return " AND ".join(condicoes)

# Componentes da interface
class TabelaMapeamento(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.cabecalhos = ["Coluna Excel", "Formato Excel", "Coluna SQL", "Formato SQL", "Nulos/Vazios"]
        self.linhas = []
        
        # Configurar grid
        for col in range(6):  # 5 colunas + botão X
            self.grid_columnconfigure(col, weight=1 if col < 5 else 0)
        
        # Cabeçalhos
        for i, texto in enumerate(self.cabecalhos, start=1):
            ttk.Label(self, text=texto, bootstyle="info").grid(row=0, column=i, sticky="ew", padx=2, pady=2)
        
        # Linha inicial
        self.adicionar_linha()

    def adicionar_linha(self):
        idx_linha = len(self.linhas) + 1
        widgets = {}
        
        # Botão adicionar
        widgets['add'] = ttk.Button(self, text="+", bootstyle="success", 
                                  command=lambda r=idx_linha: self.adicionar_linha())
        widgets['add'].grid(row=idx_linha, column=0, padx=2, pady=2)

        # Entradas
        widgets['excel'] = ttk.Entry(self)
        widgets['excel'].grid(row=idx_linha, column=1, sticky="ew", padx=2, pady=2)
        
        widgets['formato_excel'] = ttk.Combobox(self, values=["TEXTO", "INTEIRO", "DECIMAL", "BOOLEANO"], state="readonly")
        widgets['formato_excel'].current(0)
        widgets['formato_excel'].grid(row=idx_linha, column=2, sticky="ew", padx=2, pady=2)
        
        widgets['sql'] = ttk.Entry(self)
        widgets['sql'].grid(row=idx_linha, column=3, sticky="ew", padx=2, pady=2)
        
        widgets['formato_sql'] = ttk.Combobox(self, values=["TEXTO", "INTEIRO", "DECIMAL", "BOOLEANO"], state="readonly")
        widgets['formato_sql'].current(0)
        widgets['formato_sql'].grid(row=idx_linha, column=4, sticky="ew", padx=2, pady=2)
        
        widgets['nulos'] = ttk.Entry(self)
        widgets['nulos'].grid(row=idx_linha, column=5, sticky="ew", padx=2, pady=2)
        
        # Botão remover
        widgets['remover'] = ttk.Button(self, text="✕", bootstyle="danger", 
                                      command=lambda r=idx_linha: self.remover_linha(r))
        widgets['remover'].grid(row=idx_linha, column=6, padx=2, pady=2)
        
        self.linhas.append(widgets)

    def remover_linha(self, idx_linha):
        for widget in self.linhas[idx_linha-1].values():
            widget.destroy()
        del self.linhas[idx_linha-1]
        self.reorganizar_linhas()

    def reorganizar_linhas(self):
        for idx, widgets in enumerate(self.linhas, start=1):
            for col, widget in enumerate(widgets.values()):
                widget.grid(row=idx, column=col)

    def obter_mapeamento(self):
        return [{
            'excel': w['excel'].get(),
            'excel_format': w['formato_excel'].get(),
            'sql': w['sql'].get(),
            'sql_format': w['formato_sql'].get(),
            'null': w['nulos'].get()
        } for w in self.linhas if w['excel'].get() and w['sql'].get()]

class Aplicativo(ttk.Window):
    def __init__(self):
        super().__init__(themename="darkly")
        self.title("Conversor Excel para SQL")
        self.minsize(770, 460)
        
        # Container principal
        container = ttk.Frame(self)
        container.pack(fill=BOTH, expand=YES, padx=10, pady=10)
        
        # Controles de arquivo
        frame_arquivo = ttk.Frame(container)
        frame_arquivo.pack(fill=X, pady=5)
        ttk.Label(frame_arquivo, text="Arquivo Excel:").pack(side=LEFT)
        self.var_arquivo = tk.StringVar()
        ttk.Entry(frame_arquivo, textvariable=self.var_arquivo, state="readonly").pack(side=LEFT, fill=X, expand=YES, padx=5)
        ttk.Button(frame_arquivo, text="Selecionar", command=self.selecionar_excel).pack(side=LEFT)
        
        # Tipo de comando SQL
        frame_comando = ttk.Frame(container)
        frame_comando.pack(fill=X, pady=5)
        ttk.Label(frame_comando, text="Tipo de Comando:").pack(side=LEFT)
        self.var_comando = tk.StringVar(value="ATUALIZAR")
        ttk.Radiobutton(frame_comando, text="ATUALIZAR", variable=self.var_comando, value="ATUALIZAR").pack(side=LEFT, padx=5)
        ttk.Radiobutton(frame_comando, text="ATUALIZAR OU INSERIR", variable=self.var_comando, value="ATUALIZAR_INSERIR").pack(side=LEFT, padx=5)
        
        # Tabela de mapeamento com scroll
        frame_mapeamento = ttk.Frame(container)
        frame_mapeamento.pack(fill=BOTH, expand=YES, pady=5)
        self.tabela_mapeamento = TabelaMapeamento(frame_mapeamento)
        self.tabela_mapeamento.pack(fill=BOTH, expand=YES)
        
        # Controles de saída
        frame_saida = ttk.Frame(container)
        frame_saida.pack(fill=X, pady=5)
        ttk.Label(frame_saida, text="Salvar SQL em:").pack(side=LEFT)
        self.var_saida = tk.StringVar()
        ttk.Entry(frame_saida, textvariable=self.var_saida, state="readonly").pack(side=LEFT, fill=X, expand=YES, padx=5)
        ttk.Button(frame_saida, text="Selecionar", command=self.selecionar_saida).pack(side=LEFT)
        
        # Botão executar
        ttk.Button(container, text="GERAR SQL", command=self.gerar_sql, bootstyle="success").pack(pady=10)

    def selecionar_excel(self):
        arquivo = fd.askopenfilename(filetypes=[("Excel", "*.xlsx")])
        if arquivo:
            self.var_arquivo.set(arquivo)

    def selecionar_saida(self):
        arquivo = fd.asksaveasfilename(defaultextension=".sql", filetypes=[("SQL", "*.sql")])
        if arquivo:
            self.var_saida.set(arquivo)

    def gerar_sql(self):
        df = ExcelProcessor.carregar_arquivo(self.var_arquivo.get())
        if df is None:
            return
            
        instrucoes = []
        mapeamento = self.tabela_mapeamento.obter_mapeamento()
        
        for _, linha in df.iterrows():
            sql = SQLGenerator.gerar_sql(
                linha,
                "PRODUTOS_ICMS_INTER",
                mapeamento,
                self.var_comando.get(),
                "Fixo",  # Modo WHERE fixo
                "",       # Where manual
                None      # Mapeamento WHERE
            )
            instrucoes.append(sql)
        
        try:
            with open(self.var_saida.get(), 'w') as f:
                f.write('\n'.join(instrucoes))
            print("Arquivo gerado com sucesso!")
        except Exception as e:
            print(f"Erro ao salvar: {e}")

if __name__ == "__main__":
    app = Aplicativo()
    app.mainloop()