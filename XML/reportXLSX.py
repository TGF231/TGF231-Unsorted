import customtkinter as ctk
from tkinter import filedialog, messagebox
from lxml import etree
import openpyxl
import os
import sys
import logging
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed

# Configurar o logger
logging.basicConfig(filename='processamento.log', level=logging.INFO)


class ReportGenerator:
    def __init__(self):
        # Inicializa o mapa de XPaths lendo do arquivo txt
        self.xpath_map = self.load_xpath_map()


    def load_xpath_map(self):
        # Obtém o diretório do script/executável
        if getattr(sys, 'frozen', False):
            # Se for um executável compilado
            application_path = os.path.dirname(sys.executable)
        else:
            # Se for um script em Python
            application_path = os.path.dirname(os.path.abspath(__file__))

        # Caminho para o arquivo xpath_map.txt
        xpath_file = os.path.join(application_path, 'xpath_map.txt')

        # Conteúdo padrão para o arquivo xpath_map.txt
        default_xpath_content = """\
    # Mapa de XPaths para extração de dados
    N NF: //ns:infNFe/ns:ide/ns:nNF
    Modelo: //ns:infNFe/ns:ide/ns:mod
    Serie: //ns:infNFe/ns:ide/ns:serie
    NItem: @nItem
    Código: ns:prod/ns:cProd
    Produto: ns:prod/ns:xProd
    NCM: ns:prod/ns:NCM
    Quantidade: ns:prod/ns:qCom
    Valor Un: ns:prod/ns:vUnCom
    Desconto: ns:prod/ns:vDesc
    Valor Prod: ns:prod/ns:vProd
    Origem ICMS: ns:imposto/ns:ICMS/*/ns:orig
    CST ICMS: ns:imposto/ns:ICMS/*/ns:CST
    CFOP: ns:prod/ns:CFOP
    BC ICMS: ns:imposto/ns:ICMS/*/ns:vBC
    Aliq ICMS: ns:imposto/ns:ICMS/*/ns:pICMS
    Valor ICMS: ns:imposto/ns:ICMS/*/ns:vICMS
    BC ICMS ST: ns:imposto/ns:ICMS/ns:ICMS60/ns:vBCSTRet
    ICMS Sub: ns:imposto/ns:ICMS/ns:ICMS60/ns:vICMSSubstituto
    ICMS Ret: ns:imposto/ns:ICMS/ns:ICMS60/ns:vICMSSTRet
    CST PIS: ns:imposto/ns:PIS/*/ns:CST
    BC PIS: ns:imposto/ns:PIS/*/ns:vBC
    VL PIS: ns:imposto/ns:PIS/*/ns:vPIS
    CST COFINS: ns:imposto/ns:COFINS/*/ns:CST
    BC COFINS: ns:imposto/ns:COFINS/*/ns:vBC
    VL COFINS: ns:imposto/ns:COFINS/*/ns:vCOFINS
    """

        if not os.path.isfile(xpath_file):
            # Criar o arquivo xpath_map.txt com o conteúdo padrão
            with open(xpath_file, 'w', encoding='utf-8') as f:
                f.write(default_xpath_content)
            messagebox.showinfo(
                "Arquivo Criado",
                f"O arquivo 'xpath_map.txt' não foi encontrado e foi criado com valores padrão no diretório:\n{
                    application_path}"
            )

        xpath_map = {}
        with open(xpath_file, 'r', encoding='utf-8') as f:
            for line in f:
                # Ignora linhas vazias ou comentários
                line = line.strip()
                if not line or line.startswith('#'):
                    continue
                # Divide a linha em chave e valor
                if ':' in line:
                    key, value = line.split(':', 1)
                    xpath_map[key.strip()] = value.strip()
                else:
                    messagebox.showerror(
                        "Erro", f"Formato inválido na linha: {line}")
                    sys.exit()
        return xpath_map



    def gerar_relatorio_com_xpaths(self, xml_files, xlsx_file, progress_callback=None):
        # Verifica se o mapa de XPaths está carregado
        if not self.xpath_map:
            messagebox.showerror("Erro", "Mapa de XPaths está vazio ou não carregado corretamente.")
            return

        # Criar a planilha Excel
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Relatório NF-e" #type: ignore

        # Adicionar os cabeçalhos (nomes das colunas do dicionário) + 'VL Total'
        headers = list(self.xpath_map.keys()) + ['VL Total']
        ws.append(headers)  # type: ignore

        # Lista para armazenar todas as linhas de dados
        all_rows = []

        # Lock para acesso seguro à lista all_rows
        data_lock = threading.Lock()

        total_files = len(xml_files)
        processed_files = 0

        def process_file(xml_file):
            nonlocal processed_files
            # Verifica se o arquivo não está vazio
            if os.path.getsize(xml_file) == 0:
                logging.info(f"Arquivo vazio ignorado: {xml_file}")
                return

            try:
                # Parse do arquivo XML
                with open(xml_file, 'rb') as f:
                    tree = etree.parse(f)  # type: ignore
            except etree.XMLSyntaxError as e:
                logging.error(f"Erro ao analisar o arquivo {xml_file}: {e}")
                return
            except Exception as e:
                logging.error(f"Erro inesperado ao processar o arquivo {xml_file}: {e}")
                return

            # Extração da raiz com namespace
            root = tree.getroot()
            ns = {'ns': 'http://www.portalfiscal.inf.br/nfe'}

            # Extrair o 'VL Total' do XML
            vl_total_list = root.xpath(
                './/ns:total/ns:ICMSTot/ns:vNF', namespaces=ns)
            vl_total = vl_total_list[0].text if vl_total_list else ''

            # Obter a lista de 'det' elementos
            det_elements = root.xpath('.//ns:det', namespaces=ns)
            num_dets = len(det_elements)

            file_rows = []

            # Iterar sobre os itens (<det>) no XML com índice
            for idx, det in enumerate(det_elements):
                linha = []

                # Para cada coluna, extraímos o valor de acordo com o XPath fornecido
                for coluna, xpath_expr in self.xpath_map.items():
                    # Extrai o valor do XPath
                    valor = det.xpath(xpath_expr, namespaces=ns)

                    # Se o XPath retornar um elemento, pegar o valor textual
                    if valor and isinstance(valor[0], etree._Element):
                        linha.append(valor[0].text)
                    elif valor:
                        # Adiciona diretamente o valor (para atributos, por exemplo)
                        linha.append(valor[0])
                    else:
                        # Adiciona vazio se não houver correspondência
                        linha.append('')

                # Para a coluna 'VL Total', adicionar o valor apenas na última linha
                linha.append(vl_total if idx == num_dets - 1 else '')

                file_rows.append(linha)

            # Atualiza o progresso e adiciona os dados à lista principal
            with data_lock:
                processed_files += 1
                progress = processed_files / total_files * 100
                if progress_callback:
                    progress_callback(progress)
                all_rows.extend(file_rows)

        # Utilizar ThreadPoolExecutor para processar arquivos em paralelo
        # Limitar o número de threads
        max_workers = min(4, os.cpu_count() or 1)

        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            # Submeter tarefas
            futures = [executor.submit(process_file, xml_file)
            for xml_file in xml_files]
            # Esperar as tarefas terminarem
            for future in as_completed(futures):
                pass  # Os resultados já são processados dentro da função process_file

        # Ordenar a lista all_rows de acordo com 'N NF'
        n_nf_index = headers.index('N NF')

        def sort_key(row):
            value = row[n_nf_index]
            try:
                return int(value)
            except ValueError:
                # Colocar linhas com 'N NF' não numérico no final
                return float('inf')

        all_rows.sort(key=sort_key)

        # Adicionar as linhas ordenadas à planilha
        for linha in all_rows:
            ws.append(linha) #type: ignore

        # Formatar as células que contêm valores decimais (substituindo ponto por vírgula)
        for row in ws.iter_rows(min_row=2): #type: ignore
            for cell in row:
                if cell.value is not None:
                    cell.value = str(cell.value).replace('.', ',')

        # Ajustar a largura das colunas automaticamente
        for col in ws.columns:  # type: ignore
            max_length = max(len(str(cell.value))
            if cell.value is not None else 0 for cell in col)
            col_letter = openpyxl.utils.get_column_letter(col[0].column)  # type: ignore
            ws.column_dimensions[col_letter].width = max_length + 2 #type: ignore

        # Salvar o arquivo XLSX
        wb.save(xlsx_file)


class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Gerador de Relatório NF-e")
        self.geometry("600x380")

        # Instancia o gerador de relatórios
        self.report_generator = ReportGenerator()

        # Variáveis para armazenar os caminhos
        self.entrada_path = ctk.StringVar()
        self.saida_path = ctk.StringVar()

        # Interface gráfica
        self.create_widgets()

    def create_widgets(self):
        # Variável para armazenar a opção selecionada (arquivo ou pasta)
        self.selecao_opcao = ctk.StringVar(value="arquivo")  # Valor padrão: "arquivo"

        # Campo de entrada para o caminho de entrada
        entrada_label = ctk.CTkLabel(self, text="Caminho de Entrada:")
        entrada_label.pack(pady=(20, 5))

        entrada_frame = ctk.CTkFrame(self)
        entrada_frame.pack(fill="x", padx=20)

        entrada_entry = ctk.CTkEntry(entrada_frame, textvariable=self.entrada_path)
        entrada_entry.pack(side="left", fill="x", expand=True)

        entrada_button = ctk.CTkButton(entrada_frame, text="Selecionar", command=self.selecionar_entrada)
        entrada_button.pack(side="right", padx=5)

        # Adicionar radiobuttons para selecionar entre arquivo e pasta
        opcao_frame = ctk.CTkFrame(self)
        opcao_frame.pack(pady=5)

        radio_arquivo = ctk.CTkRadioButton(
            opcao_frame, text="Arquivo", variable=self.selecao_opcao, value="arquivo")
        radio_arquivo.pack(side="left", padx=10)

        radio_pasta = ctk.CTkRadioButton(
            opcao_frame, text="Pasta", variable=self.selecao_opcao, value="pasta")
        radio_pasta.pack(side="left", padx=10)

        # Label para mostrar informações sobre os arquivos selecionados
        self.info_label = ctk.CTkLabel(self, text="")
        self.info_label.pack(pady=5)

        # Campo de entrada para o caminho de saída
        saida_label = ctk.CTkLabel(self, text="Caminho de Saída:")
        saida_label.pack(pady=(10, 5))

        saida_frame = ctk.CTkFrame(self)
        saida_frame.pack(fill="x", padx=20)

        saida_entry = ctk.CTkEntry(saida_frame, textvariable=self.saida_path)
        saida_entry.pack(side="left", fill="x", expand=True)

        saida_button = ctk.CTkButton(saida_frame, text="Selecionar", command=self.selecionar_saida)
        saida_button.pack(side="right", padx=5)

        # Botão para gerar o relatório
        gerar_button = ctk.CTkButton(self, text="Gerar Relatório", command=self.gerar_relatorio)
        gerar_button.pack(pady=10)

        # Barra de progresso
        self.progress_var = ctk.DoubleVar()
        self.progress_bar = ctk.CTkProgressBar(self, variable=self.progress_var)
        self.progress_bar.pack(pady=(10, 20), padx=20, fill="x")
        self.progress_bar.set(0)

    def selecionar_entrada(self):
        opcao = self.selecao_opcao.get()
        if opcao == "arquivo":
            # Selecionar arquivo
            path = filedialog.askopenfilename(title="Selecione um arquivo XML", filetypes=[("Arquivos XML", "*.xml")])
            if not path:
                return
            self.entrada_path.set(path)
        elif opcao == "pasta":
            # Selecionar pasta
            path = filedialog.askdirectory(title="Selecione uma pasta")
            if not path:
                return
            self.entrada_path.set(path)
        else:
            messagebox.showerror("Erro", "Seleção inválida.")
            return
        self.atualizar_info_arquivos()

    def selecionar_saida(self):
        path = filedialog.asksaveasfilename(defaultextension=".xlsx", filetypes=[("Arquivos Excel", "*.xlsx")], title="Salvar relatório como")
        if not path:
            return
        self.saida_path.set(path)

    def atualizar_info_arquivos(self):
        path = self.entrada_path.get()
        if os.path.isdir(path):
            # Se for uma pasta, contar arquivos XML
            xml_files = [arquivo for arquivo in os.listdir(path) if arquivo.endswith(".xml")]
            if xml_files:
                self.info_label.configure(text=f"{len(xml_files)} arquivos XML selecionados")
            else:
                self.info_label.configure(text="Nenhum arquivo XML encontrado na pasta")
        elif os.path.isfile(path):
            if path.endswith(".xml"):
                self.info_label.configure(text=f"Arquivo selecionado: {os.path.basename(path)}")
            else:
                self.info_label.configure(text="O arquivo selecionado não é um arquivo XML")
        else:
            self.info_label.config(text="Caminho inválido")

    def gerar_relatorio(self):
        input_path = self.entrada_path.get()
        output_file = self.saida_path.get()

        if not input_path or not output_file:
            messagebox.showerror("Erro", "Por favor, preencha os caminhos de entrada e saída.")
            return

        # Obter a lista de arquivos XML
        if os.path.isdir(input_path):
            xml_files = [os.path.join(input_path, arquivo) for arquivo in os.listdir(input_path) if arquivo.endswith(".xml")]
        elif os.path.isfile(input_path) and input_path.endswith(".xml"):
            xml_files = [input_path]
        else:
            messagebox.showerror("Erro", "Caminho de entrada inválido.")
            return

        if not xml_files:
            messagebox.showerror("Erro", "Nenhum arquivo XML encontrado.")
            return

        # Resetar a barra de progresso
        self.progress_var.set(0)
        self.update_idletasks()

        # Função de callback para atualizar o progresso
        def progress_callback(progress):
            # Agendar a atualização na thread principal
            self.after(0, lambda: self.progress_var.set(progress / 100))

        # Função para executar o relatório em uma thread separada
        def run_report():
            try:
                self.report_generator.gerar_relatorio_com_xpaths(xml_files, output_file, progress_callback)
                # Após a conclusão, exibir mensagem de sucesso
                self.after(0, lambda: messagebox.showinfo("Sucesso", "Relatório gerado com sucesso!"))
                self.after(0, lambda: self.progress_var.set(1.0))
            except Exception as e:
                logging.error(f"Erro ao gerar o relatório: {e}")
                self.after(0, lambda: messagebox.showerror("Erro", f"Ocorreu um erro ao gerar o relatório:\n{e}"))

        # Iniciar o processamento em uma thread separada
        threading.Thread(target=run_report).start()


if __name__ == "__main__":
    app = App()
    app.mainloop()
