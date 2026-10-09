# -*- coding: utf-8 -*-
"""Relatório de vendas — POSTO JACURI LTDA.

Fluxo enxuto: período → "Gerar Relatório" → escolher arquivo → barra de
progresso → planilha XLSX gravada. Interface construída sobre o pacote
`assinatura`.
"""

import sys

import pymysql
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from PySide6.QtCore import QDate, QThread, Signal
from PySide6.QtWidgets import (
    QDateEdit,
    QFileDialog,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from assinatura import aplicacao, icones
from assinatura.acoes import OCULTA, Acao
from assinatura.janela import JanelaBase

# ---------------------------------------------------------------------------
# Conexão (MySQL 5 antigo: "utf8", não "utf8mb4")
# ---------------------------------------------------------------------------
DB_CONFIG = {
    "host":        "localhost",
    "port":        25178,
    "user":        "root",
    "password":    "pxoxrxtxoxpxdxvxpxoxrxtxoxsxoxfxt",
    "database":    "portopdv",
    "charset":     "utf8",
    "use_unicode": True,
}

# ---------------------------------------------------------------------------
# Query
# ---------------------------------------------------------------------------
QUERY = """
SELECT
    'POSTO JACURI LTDA'                                     AS FORNECEDOR,
    'JOSÉ RAYDAN'                                           AS CIDADE,
    vv.ven_placa                                            AS PLACA,
    vv.ven_km                                               AS `ODÔMETRO`,
    pp.prd_descricao                                        AS `PRODUTO`,
    pvi.ive_preco_venda                                     AS `VL UN`,
    SUM(pvi.ive_quantidade)                                 AS `LITROS`,
    SUM(pvi.ive_valor_total_liquido)                        AS `VALOR TOTAL`,
    DATE_FORMAT(vv.ven_nfce_data_emissao, '%%d/%%m/%%Y')    AS `DATA EMISSÃO`,
    vv.ven_hora_venda                                       AS `HORA EMISSÃO`,
    CONCAT(vv.ven_nfce_numero_nfce, '-', vv.ven_nfce_serie) AS `DOCUMENTO FISCAL`,
    vv.ven_nfce_chave_acesso                                AS `CHAVE DE ACESSO`
FROM portopdv.pdv_vendas       vv
JOIN portopdv.pdv_vendas_itens pvi ON pvi.ive_venda = vv.ven_numero_venda
JOIN portopdv.pdv_produtos     pp  ON pp.prd_codigo = pvi.ive_produto
WHERE vv.ven_cliente = 13
  AND vv.ven_nfce_data_emissao BETWEEN %s AND %s
GROUP BY
    vv.ven_numero_venda,
    pvi.ive_produto,
    pvi.ive_preco_venda,
    vv.ven_placa,
    vv.ven_km,
    pp.prd_descricao,
    vv.ven_nfce_data_autorizacao,
    vv.ven_nfce_hora_autorizacao,
    vv.ven_nfce_numero_nfce,
    vv.ven_nfce_serie,
    vv.ven_nfce_chave_acesso
ORDER BY
    vv.ven_nfce_data_autorizacao,
    vv.ven_nfce_hora_autorizacao,
    vv.ven_nfce_numero_nfce
"""

# Colunas que devem sair como número (com 2 casas) na planilha
COLUNAS_NUMERICAS = {"VL UN", "LITROS", "VALOR TOTAL", "ODÔMETRO"}


# ---------------------------------------------------------------------------
# Worker
# ---------------------------------------------------------------------------
class GeradorWorker(QThread):
    concluido = Signal(int, str)   # (linhas gravadas, caminho final)
    falhou = Signal(str)

    def __init__(self, data_inicial, data_final, caminho, parent=None):
        super().__init__(parent)
        self.data_inicial = data_inicial
        self.data_final = data_final
        self.caminho = caminho

    def run(self):
        conn = None
        try:
            conn = pymysql.connect(
                host=DB_CONFIG["host"],
                port=DB_CONFIG["port"],
                user=DB_CONFIG["user"],
                password=DB_CONFIG["password"],
                database=DB_CONFIG["database"],
                charset=DB_CONFIG["charset"],
                use_unicode=DB_CONFIG["use_unicode"],
                cursorclass=pymysql.cursors.Cursor,
            )
            with conn.cursor() as cur:
                cur.execute(QUERY, (self.data_inicial, self.data_final))
                colunas = [d[0] for d in cur.description] if cur.description else []
                linhas = cur.fetchall()

            self._gravar_xlsx(colunas, linhas)
            self.concluido.emit(len(linhas), self.caminho)
        except Exception as e:                  # noqa: BLE001
            self.falhou.emit(str(e))
        finally:
            if conn:
                try:
                    conn.close()
                except Exception:               # noqa: BLE001
                    pass

    # ------------------------------------------------------------------ xlsx
    def _gravar_xlsx(self, colunas, linhas):
        wb = Workbook()
        ws = wb.active
        ws.title = "Vendas"

        # Cabeçalho
        ws.append(colunas)
        estilo_cab = Font(bold=True, color="FFFFFF")
        fundo_cab = PatternFill("solid", fgColor="7D0E0E")   # acento da marca
        for cel in ws[1]:
            cel.font = estilo_cab
            cel.fill = fundo_cab
            cel.alignment = Alignment(horizontal="center", vertical="center")

        # Linhas
        for linha in linhas:
            ws.append(["" if v is None else v for v in linha])

        # Formatação numérica e alinhamento por coluna
        idx_numericas = [i for i, nome in enumerate(colunas, start=1)
                         if nome in COLUNAS_NUMERICAS]
        for i in idx_numericas:
            for cel in ws.iter_cols(min_col=i, max_col=i, min_row=2):
                for c in cel:
                    c.number_format = "#,##0.00"
                    c.alignment = Alignment(horizontal="right")

        # Largura automática (com teto, para a chave de acesso não virar
        # uma coluna de 500px)
        for i, nome in enumerate(colunas, start=1):
            largura = max(len(str(nome)), 10)
            for cel in ws.iter_cols(min_col=i, max_col=i, min_row=2):
                for c in cel:
                    largura = max(largura, len(str(c.value or "")))
            ws.column_dimensions[get_column_letter(i)].width = min(largura + 2, 44)

        # Congela a linha do cabeçalho
        ws.freeze_panes = "A2"

        # Auto-filtro em toda a extensão
        if linhas:
            ws.auto_filter.ref = ws.dimensions

        wb.save(self.caminho)


# ---------------------------------------------------------------------------
# Janela
# ---------------------------------------------------------------------------
class RelatorioWindow(JanelaBase):
    APP_NOME = "Relatório de Vendas — POSTO JACURI LTDA"
    APP_VERSAO = "1.1"
    TAMANHO_ALVO = (620, 340)
    TAMANHO_MINIMO = (520, 300)

    ACOES = (
        Acao(
            atributo="act_gerar",
            rotulo="Gerar Relatório",
            metodo="gerar_relatorio",
            quando="ocioso",
            onde=OCULTA,
            atalho="Refresh",       # F5
        ),
    )

    MENUS = ()

    def __init__(self):
        self._worker = None
        self._gerando = False
        super().__init__()

    # ---------------------------------------------------------------- conteúdo
    def montar_conteudo(self):
        pagina = QWidget()
        layout = QVBoxLayout(pagina)
        layout.setContentsMargins(16, 16, 16, 12)
        layout.setSpacing(12)

        # ---- Período
        caixa = QGroupBox("Período")
        linha = QHBoxLayout(caixa)
        linha.setSpacing(10)

        hoje = QDate.currentDate()

        self.edit_ini = QDateEdit()
        self.edit_ini.setCalendarPopup(True)
        self.edit_ini.setDisplayFormat("dd/MM/yyyy")
        self.edit_ini.setDate(QDate(hoje.year(), hoje.month(), 1))

        self.edit_fim = QDateEdit()
        self.edit_fim.setCalendarPopup(True)
        self.edit_fim.setDisplayFormat("dd/MM/yyyy")
        self.edit_fim.setDate(hoje)

        linha.addWidget(QLabel("De:"))
        linha.addWidget(self.edit_ini, 1)
        linha.addSpacing(12)
        linha.addWidget(QLabel("Até:"))
        linha.addWidget(self.edit_fim, 1)

        layout.addWidget(caixa)

        # ---- Botão principal
        self.btn_gerar = QPushButton("Gerar Relatório…")
        self.btn_gerar.setProperty("role", "accent")
        self.btn_gerar.setMinimumHeight(34)
        self.btn_gerar.clicked.connect(self.act_gerar.trigger)
        layout.addWidget(self.btn_gerar)

        # ---- Barra de progresso indeterminada
        self.progresso = QProgressBar()
        self.progresso.setRange(0, 0)
        self.progresso.setTextVisible(False)
        self.progresso.setFixedHeight(6)
        self.progresso.setVisible(False)
        layout.addWidget(self.progresso)

        layout.addStretch(1)
        self.adicionar_pagina(pagina)

        # ---- Crédito no canto direito da status bar
        credito = QLabel("Feito por Thiago Gomes — Maximus Automação")
        credito.setProperty("role", "credito")
        self.statusBar().addPermanentWidget(credito)

    # ---------------------------------------------------------------- estados
    def estados(self):
        return {"ocioso"} if not self._gerando else set()

    def contexto_da_barra(self):
        return "gerando…" if self._gerando else ""

    def atualizar_acoes(self):
        super().atualizar_acoes()
        if getattr(self, "btn_gerar", None) is not None:
            self.btn_gerar.setEnabled(self.act_gerar.isEnabled())

    # ---------------------------------------------------------------- gerar
    def gerar_relatorio(self):
        di = self.edit_ini.date().toString("yyyy-MM-dd")
        df = self.edit_fim.date().toString("yyyy-MM-dd")

        if di > df:
            QMessageBox.warning(
                self, "Datas inválidas",
                "A data inicial não pode ser maior que a data final.",
            )
            return

        sugestao = f"vendas_{di}_a_{df}.xlsx"
        caminho, _ = QFileDialog.getSaveFileName(
            self, "Salvar relatório", sugestao, "Planilha Excel (*.xlsx)")
        if not caminho:
            return

        # Garante a extensão, mesmo se o usuário digitar sem ela
        if not caminho.lower().endswith(".xlsx"):
            caminho += ".xlsx"

        self._gerando = True
        self.atualizar_acoes()
        self.sincronizar_barra()
        self.progresso.setVisible(True)
        self.btn_gerar.setText("Gerando…")
        self.statusBar().showMessage(f"Gerando relatório de {di} a {df} …")

        self._worker = GeradorWorker(di, df, caminho, self)
        self._worker.concluido.connect(self._on_ok)
        self._worker.falhou.connect(self._on_fail)
        self._worker.start()

    def _on_ok(self, total, caminho):
        self._encerrar_geracao()
        self.statusBar().showMessage(
            f"{total} linha(s) gravada(s) em {caminho}", 10000)

    def _on_fail(self, msg):
        self._encerrar_geracao()
        self.statusBar().showMessage("Falha ao gerar o relatório.", 10000)
        QMessageBox.critical(
            self, "Erro ao gerar",
            f"Não foi possível gerar o relatório:\n\n{msg}",
        )

    def _encerrar_geracao(self):
        self._gerando = False
        self.progresso.setVisible(False)
        self.btn_gerar.setText("Gerar Relatório…")
        self.atualizar_acoes()
        self.sincronizar_barra()


# ---------------------------------------------------------------------------
def main():
    icones.definir_prefixo("relatorio_posto")
    app = aplicacao.criar("Relatório de Vendas")

    janela = RelatorioWindow()
    janela.carregar_tema_salvo()
    janela.dimensionar_para_a_tela()
    janela.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())