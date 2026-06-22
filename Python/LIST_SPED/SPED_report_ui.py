# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'SPED_report.ui'
##
## Created by: Qt User Interface Compiler version 6.8.3
##
## WARNING! All changes made in this file will be lost when recompiling UI file!
################################################################################

from PySide6.QtCore import (QCoreApplication, QDate, QDateTime, QLocale,
    QMetaObject, QObject, QPoint, QRect,
    QSize, QTime, QUrl, Qt)
from PySide6.QtGui import (QBrush, QColor, QConicalGradient, QCursor,
    QFont, QFontDatabase, QGradient, QIcon,
    QImage, QKeySequence, QLinearGradient, QPainter,
    QPalette, QPixmap, QRadialGradient, QTransform)
from PySide6.QtWidgets import (QApplication, QFrame, QGroupBox, QHBoxLayout,
    QLineEdit, QMainWindow, QPushButton, QRadioButton,
    QSizePolicy, QStatusBar, QTextEdit, QVBoxLayout,
    QWidget)

class Ui_MainWindow(object):
    def setupUi(self, MainWindow):
        if not MainWindow.objectName():
            MainWindow.setObjectName(u"MainWindow")
        MainWindow.resize(620, 480)
        self.centralwidget = QWidget(MainWindow)
        self.centralwidget.setObjectName(u"centralwidget")
        self.verticalLayout = QVBoxLayout(self.centralwidget)
        self.verticalLayout.setObjectName(u"verticalLayout")
        self.frameArquivo = QGroupBox(self.centralwidget)
        self.frameArquivo.setObjectName(u"frameArquivo")
        self.horizontalLayout = QHBoxLayout(self.frameArquivo)
        self.horizontalLayout.setObjectName(u"horizontalLayout")
        self.editArquivo = QLineEdit(self.frameArquivo)
        self.editArquivo.setObjectName(u"editArquivo")

        self.horizontalLayout.addWidget(self.editArquivo)

        self.btnProcurar = QPushButton(self.frameArquivo)
        self.btnProcurar.setObjectName(u"btnProcurar")

        self.horizontalLayout.addWidget(self.btnProcurar)


        self.verticalLayout.addWidget(self.frameArquivo)

        self.frameFiltro = QGroupBox(self.centralwidget)
        self.frameFiltro.setObjectName(u"frameFiltro")
        self.verticalLayout_2 = QVBoxLayout(self.frameFiltro)
        self.verticalLayout_2.setObjectName(u"verticalLayout_2")
        self.radioTodas = QRadioButton(self.frameFiltro)
        self.radioTodas.setObjectName(u"radioTodas")
        self.radioTodas.setChecked(True)

        self.verticalLayout_2.addWidget(self.radioTodas)

        self.radioEntrada = QRadioButton(self.frameFiltro)
        self.radioEntrada.setObjectName(u"radioEntrada")

        self.verticalLayout_2.addWidget(self.radioEntrada)

        self.radioSaida = QRadioButton(self.frameFiltro)
        self.radioSaida.setObjectName(u"radioSaida")

        self.verticalLayout_2.addWidget(self.radioSaida)


        self.verticalLayout.addWidget(self.frameFiltro)

        self.frameAcoes = QFrame(self.centralwidget)
        self.frameAcoes.setObjectName(u"frameAcoes")
        self.horizontalLayout_2 = QHBoxLayout(self.frameAcoes)
        self.horizontalLayout_2.setObjectName(u"horizontalLayout_2")
        self.btnContar = QPushButton(self.frameAcoes)
        self.btnContar.setObjectName(u"btnContar")

        self.horizontalLayout_2.addWidget(self.btnContar)

        self.btnExportarC170 = QPushButton(self.frameAcoes)
        self.btnExportarC170.setObjectName(u"btnExportarC170")

        self.horizontalLayout_2.addWidget(self.btnExportarC170)

        self.btnExportarC190 = QPushButton(self.frameAcoes)
        self.btnExportarC190.setObjectName(u"btnExportarC190")

        self.horizontalLayout_2.addWidget(self.btnExportarC190)


        self.verticalLayout.addWidget(self.frameAcoes)

        self.frameResultado = QGroupBox(self.centralwidget)
        self.frameResultado.setObjectName(u"frameResultado")
        self.verticalLayout_3 = QVBoxLayout(self.frameResultado)
        self.verticalLayout_3.setObjectName(u"verticalLayout_3")
        self.textResultado = QTextEdit(self.frameResultado)
        self.textResultado.setObjectName(u"textResultado")
        self.textResultado.setReadOnly(True)

        self.verticalLayout_3.addWidget(self.textResultado)


        self.verticalLayout.addWidget(self.frameResultado)

        MainWindow.setCentralWidget(self.centralwidget)
        self.statusbar = QStatusBar(MainWindow)
        self.statusbar.setObjectName(u"statusbar")
        MainWindow.setStatusBar(self.statusbar)

        self.retranslateUi(MainWindow)

        QMetaObject.connectSlotsByName(MainWindow)
    # setupUi

    def retranslateUi(self, MainWindow):
        MainWindow.setWindowTitle(QCoreApplication.translate("MainWindow", u"Analisador SPED Fiscal - C100/C170/C190", None))
        self.frameArquivo.setTitle(QCoreApplication.translate("MainWindow", u"Arquivo SPED", None))
        self.btnProcurar.setText(QCoreApplication.translate("MainWindow", u"Procurar...", None))
        self.frameFiltro.setTitle(QCoreApplication.translate("MainWindow", u"Filtro para Exporta\u00e7\u00e3o", None))
        self.radioTodas.setText(QCoreApplication.translate("MainWindow", u"Todas as opera\u00e7\u00f5es", None))
        self.radioEntrada.setText(QCoreApplication.translate("MainWindow", u"Apenas Entradas (IND_OPER=0)", None))
        self.radioSaida.setText(QCoreApplication.translate("MainWindow", u"Apenas Sa\u00eddas (IND_OPER=1)", None))
        self.btnContar.setText(QCoreApplication.translate("MainWindow", u"Contar Documentos (C100)", None))
        self.btnExportarC170.setText(QCoreApplication.translate("MainWindow", u"Exportar Itens (C170) Excel", None))
        self.btnExportarC190.setText(QCoreApplication.translate("MainWindow", u"Exportar Totais (C190) Excel", None))
        self.frameResultado.setTitle(QCoreApplication.translate("MainWindow", u"Resultado da Contagem", None))
    # retranslateUi

