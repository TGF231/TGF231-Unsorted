from PyQt6.QtCore import QObject, pyqtSignal
import threading
from model import SpedModel


class WorkerSignals(QObject):
    finished = pyqtSignal(object, str)  # resultado, operacao
    error = pyqtSignal(str)


class SpedController:
    def __init__(self, view):
        self.view = view
        self.model = SpedModel()
        self._connect_signals()

    def _connect_signals(self):
        self.view.btnProcurar.clicked.connect(self.view.selecionar_arquivo)
        self.view.btnContar.clicked.connect(self.contar_c100)
        self.view.btnExportarC170.clicked.connect(self.exportar_c170)
        self.view.btnExportarC190.clicked.connect(self.exportar_c190)

    def _mapear_filtro(self):
        f = self.view.get_filtro()
        return {"entrada": "0", "saida": "1"}.get(f, None)

    def _worker(self, func, args, callback, error_callback):
        signals = WorkerSignals()
        signals.finished.connect(callback)
        signals.error.connect(error_callback)

        def run():
            try:
                result = func(*args)
                signals.finished.emit(result, "")
            except Exception as e:
                signals.error.emit(str(e))

        threading.Thread(target=run, daemon=True).start()

    # ---- Contagem ----
    def contar_c100(self):
        arquivo = self.view.get_arquivo_sped()
        if not arquivo:
            self.view.exibir_mensagem("warning", "Aviso", "Selecione um arquivo SPED.")
            return
        self.view.enable_botoes(False)
        self.view.set_status("Contando registros C100...")
        self.view.limpar_resultado()

        def on_finished(resultado, _):
            total, entradas, saidas = resultado
            self.view.log("--- Contagem de Documentos Fiscais (C100) ---")
            self.view.log(f"Total de documentos: {total}")
            self.view.log(f"Entradas (IND_OPER=0): {entradas}")
            self.view.log(f"Saídas   (IND_OPER=1): {saidas}")
            self.view.enable_botoes(True)
            self.view.set_status("Contagem concluída.")

        def on_error(msg):
            self.view.log(f"Erro: {msg}")
            self.view.enable_botoes(True)
            self.view.set_status("Erro na contagem.")

        self._worker(self.model.contar_c100, (arquivo,), on_finished, on_error)

    # ---- Exportação C170 ----
    def exportar_c170(self):
        arquivo = self.view.get_arquivo_sped()
        if not arquivo:
            self.view.exibir_mensagem("warning", "Aviso", "Selecione um arquivo SPED.")
            return
        saida = self.view.salvar_arquivo("Salvar C170 como")
        if not saida:
            return
        self.view.enable_botoes(False)
        self.view.set_status("Exportando itens C170...")
        cod_filtro = self._mapear_filtro()

        def on_finished(resultado, _):
            df, qtd = resultado
            if qtd is None:
                self.view.exibir_mensagem(
                    "warning", "Aviso", "Nenhum C170 encontrado com o filtro."
                )
            else:
                # Escrita do .xlsx agora é responsabilidade do Model (ver model.py),
                # e não mais feita diretamente aqui no Controller.
                self.model.exportar_xlsx(df, saida)
                self.view.exibir_mensagem(
                    "info", "Sucesso", f"Arquivo salvo:\n{saida}\nItens: {qtd}"
                )
                self.view.log(f"C170 exportado: {saida} ({qtd} linhas)")
            self.view.enable_botoes(True)
            self.view.set_status("Pronto.")

        def on_error(msg):
            self.view.exibir_mensagem("error", "Erro", msg)
            self.view.enable_botoes(True)
            self.view.set_status("Erro na exportação C170.")

        self._worker(
            self.model.extrair_c170, (arquivo, cod_filtro), on_finished, on_error
        )

    # ---- Exportação C190 ----
    def exportar_c190(self):
        arquivo = self.view.get_arquivo_sped()
        if not arquivo:
            self.view.exibir_mensagem("warning", "Aviso", "Selecione um arquivo SPED.")
            return
        saida = self.view.salvar_arquivo("Salvar C190 como")
        if not saida:
            return
        self.view.enable_botoes(False)
        self.view.set_status("Exportando totais C190...")
        cod_filtro = self._mapear_filtro()

        def on_finished(resultado, _):
            df, qtd = resultado
            if qtd is None:
                self.view.exibir_mensagem(
                    "warning", "Aviso", "Nenhum C190 encontrado com o filtro "
                    "(ou o leiaute atual não possui esse registro)."
                )
            else:
                self.model.exportar_xlsx(df, saida)
                self.view.exibir_mensagem(
                    "info", "Sucesso", f"Arquivo salvo:\n{saida}\nLinhas: {qtd}"
                )
                self.view.log(f"C190 exportado: {saida} ({qtd} linhas)")
            self.view.enable_botoes(True)
            self.view.set_status("Pronto.")

        def on_error(msg):
            self.view.exibir_mensagem("error", "Erro", msg)
            self.view.enable_botoes(True)
            self.view.set_status("Erro na exportação C190.")

        self._worker(
            self.model.extrair_c190, (arquivo, cod_filtro), on_finished, on_error
        )
