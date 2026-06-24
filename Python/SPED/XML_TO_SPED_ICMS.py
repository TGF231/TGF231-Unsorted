import sys
import xml.etree.ElementTree as ET
from datetime import datetime
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QFileDialog, QPushButton,
    QTextEdit, QVBoxLayout, QHBoxLayout, QWidget, QLabel, QMessageBox
)

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Conversor NF-e → SPED ICMS (C100/C170/C190)")
        self.resize(900, 700)
        self.nfe_data = None

        main_layout = QVBoxLayout()
        central = QWidget()
        central.setLayout(main_layout)
        self.setCentralWidget(central)

        btn_layout = QHBoxLayout()
        self.btn_load = QPushButton("Carregar XML NF-e")
        self.btn_load.clicked.connect(self.load_xml)
        self.btn_convert = QPushButton("Gerar Registros SPED")
        self.btn_convert.clicked.connect(self.generate_sped)
        self.btn_convert.setEnabled(False)
        self.btn_save = QPushButton("Salvar em .txt")
        self.btn_save.clicked.connect(self.save_file)
        self.btn_save.setEnabled(False)

        btn_layout.addWidget(self.btn_load)
        btn_layout.addWidget(self.btn_convert)
        btn_layout.addWidget(self.btn_save)
        btn_layout.addStretch()
        main_layout.addLayout(btn_layout)

        self.text_output = QTextEdit()
        self.text_output.setReadOnly(True)
        self.text_output.setPlaceholderText("O resultado dos registros aparecerá aqui...")
        main_layout.addWidget(self.text_output)

        self.lbl_status = QLabel("Pronto.")
        main_layout.addWidget(self.lbl_status)

    def load_xml(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Abrir NF-e XML", "", "Arquivos XML (*.xml);;Todos (*.*)"
        )
        if not file_path:
            return

        try:
            tree = ET.parse(file_path)
            root = tree.getroot()
        except Exception as e:
            QMessageBox.critical(self, "Erro", f"Falha ao ler XML:\n{e}")
            return

        ns = {'nfe': 'http://www.portalfiscal.inf.br/nfe'}
        infNFe = None
        if root.tag.endswith('nfeProc'):
            infNFe = root.find('.//nfe:infNFe', ns)
        else:
            infNFe = root if root.tag.endswith('infNFe') else root.find('{http://www.portalfiscal.inf.br/nfe}infNFe')
        if infNFe is None:
            QMessageBox.critical(self, "Erro", "Não foi possível localizar infNFe no XML.")
            return

        self.nfe_data = {'inf': infNFe, 'ns': ns}
        self.lbl_status.setText(f"XML carregado: {file_path}")
        self.btn_convert.setEnabled(True)
        self.btn_save.setEnabled(False)

    def _format_date(self, date_str):
        """Converte data ISO (AAAA-MM-DD) ou datetime para DDMMAAAA."""
        if not date_str:
            return ""
        date_part = date_str[:10]
        try:
            dt = datetime.strptime(date_part, "%Y-%m-%d")
            return dt.strftime("%d%m%Y")
        except ValueError:
            return date_part

    def _format(self, value):
        """Formata número com vírgula decimal, duas casas."""
        if value is None:
            return "0,00"
        try:
            v = float(value)
        except (ValueError, TypeError):
            return str(value) if value else "0,00"
        return f"{v:.2f}".replace('.', ',')

    def _format_cst_icms(self, cst):
        """Garante que o CST_ICMS tenha 3 dígitos (zeros à esquerda)."""
        if not cst:
            return "000"
        return str(cst).zfill(3)

    def _find_text(self, elem, tag, ns=None):
        if ns:
            found = elem.find(f'nfe:{tag}', ns)
        else:
            found = elem.find(tag)
        return found.text if found is not None and found.text else ""

    def _extract_icms_normal(self, icms_group, ns):
        """Extrai CST, BC, ICMS, aliquota do primeiro ICMS diferente de ICMSST."""
        cst = ""
        bc = 0.0
        icms = 0.0
        aliq = 0.0
        for child in icms_group:
            tag = child.tag.split('}')[-1]
            if tag != 'ICMSST':
                raw_cst = self._find_text(child, 'CST', ns) or self._find_text(child, 'CST')
                cst = self._format_cst_icms(raw_cst)  # formata para 3 dígitos
                bc = float(self._find_text(child, 'vBC', ns) or 0)
                icms = float(self._find_text(child, 'vICMS', ns) or 0)
                aliq = float(self._find_text(child, 'pICMS', ns) or 0)
                break
        return cst, bc, icms, aliq

    def _extract_icms_st(self, icms_group, ns):
        st_bc = 0.0
        st_icms = 0.0
        st_aliq = 0.0
        st = icms_group.find('nfe:ICMSST', ns) if ns else icms_group.find('ICMSST')
        if st is not None:
            st_bc = float(self._find_text(st, 'vBCST', ns) or 0)
            st_icms = float(self._find_text(st, 'vICMSST', ns) or 0)
            st_aliq = float(self._find_text(st, 'pICMSST', ns) or 0)
        return st_bc, st_icms, st_aliq

    def _extract_ipi(self, imposto, ns):
        ipi = imposto.find('nfe:IPI', ns) if ns else imposto.find('IPI')
        if ipi is None:
            return 0.0, 0.0, 0.0, ""
        for tag in ('IPITrib', 'IPINT'):
            child = ipi.find(f'nfe:{tag}', ns)
            if child is not None:
                v_ipi = float(self._find_text(child, 'vIPI', ns) or 0)
                p_ipi = float(self._find_text(child, 'pIPI', ns) or 0)
                bc_ipi = float(self._find_text(child, 'vBC', ns) or 0)
                cst_ipi = self._find_text(child, 'CST', ns)
                return v_ipi, p_ipi, bc_ipi, cst_ipi
        return 0.0, 0.0, 0.0, ""

    def _extract_pis_cofins(self, imposto, ns):
        pis = imposto.find('nfe:PIS', ns) if ns else imposto.find('PIS')
        cofins = imposto.find('nfe:COFINS', ns) if ns else imposto.find('COFINS')

        def extract_single(tax):
            if tax is None:
                return "", 0.0, 0.0, 0.0
            for child in tax:
                cst = self._find_text(child, 'CST', ns)
                vbc = float(self._find_text(child, 'vBC', ns) or 0)
                ppis = float(self._find_text(child, 'pPIS', ns) or 0)
                vpis = float(self._find_text(child, 'vPIS', ns) or 0)
                if child.tag.endswith('PISAliq') or child.tag.endswith('PISQtde'):
                    return cst, vbc, ppis, vpis
                elif child.tag.endswith('PISOutr') or child.tag.endswith('PISNT'):
                    return cst, vbc, 0.0, vpis
            return "", 0.0, 0.0, 0.0

        cst_pis, vbc_pis, aliq_pis, vpis = extract_single(pis)
        cst_cof, vbc_cof, aliq_cof, vcof = extract_single(cofins)
        return cst_pis, vbc_pis, aliq_pis, vpis, cst_cof, vbc_cof, aliq_cof, vcof

    def generate_sped(self):
        if not self.nfe_data:
            QMessageBox.warning(self, "Aviso", "Nenhum XML carregado.")
            return

        inf = self.nfe_data['inf']
        ns = self.nfe_data['ns']

        ide = inf.find('nfe:ide', ns)
        total = inf.find('nfe:total', ns)
        icms_tot = total.find('nfe:ICMSTot', ns)
        dets = inf.findall('nfe:det', ns)

        chave = inf.get('Id', '')
        if chave.startswith('NFe'):
            chave = chave[3:]

        ind_oper = '0'
        ind_emit = '1'
        cod_mod = '55'
        cod_sit = '00'
        serie = self._find_text(ide, 'serie', ns)
        num_doc = self._find_text(ide, 'nNF', ns)
        chv_nfe = chave

        dh_emi = self._find_text(ide, 'dhEmi', ns)
        if not dh_emi:
            dh_emi = self._find_text(ide, 'dEmi', ns)
        dt_doc = self._format_date(dh_emi)
        dt_e_s = dt_doc

        vl_doc = self._find_text(icms_tot, 'vNF', ns)
        ind_pgto = '0' if self._find_text(ide, 'indPag', ns) == '0' else '1'
        vl_desc = self._find_text(icms_tot, 'vDesc', ns)
        vl_abat_nt = '0,00'
        vl_merc = self._find_text(icms_tot, 'vProd', ns)
        ind_frt = '0'
        vl_frt = self._find_text(icms_tot, 'vFrete', ns)
        vl_seg = self._find_text(icms_tot, 'vSeg', ns)
        vl_out_da = self._find_text(icms_tot, 'vOutro', ns)
        vl_bc_icms = self._find_text(icms_tot, 'vBC', ns)
        vl_icms = self._find_text(icms_tot, 'vICMS', ns)
        vl_bc_icms_st = self._find_text(icms_tot, 'vBCST', ns)
        vl_icms_st = self._find_text(icms_tot, 'vST', ns)
        vl_ipi = self._find_text(icms_tot, 'vIPI', ns)
        vl_pis = self._find_text(icms_tot, 'vPIS', ns)
        vl_cofins = self._find_text(icms_tot, 'vCOFINS', ns)
        vl_pis_st = '0,00'
        vl_cofins_st = '0,00'

        c100 = [
            "C100", ind_oper, ind_emit, "", cod_mod, cod_sit, serie, num_doc,
            chv_nfe, dt_doc, dt_e_s, self._format(vl_doc), ind_pgto, self._format(vl_desc),
            self._format(vl_abat_nt), self._format(vl_merc), ind_frt, self._format(vl_frt),
            self._format(vl_seg), self._format(vl_out_da), self._format(vl_bc_icms),
            self._format(vl_icms), self._format(vl_bc_icms_st), self._format(vl_icms_st),
            self._format(vl_ipi), self._format(vl_pis), self._format(vl_cofins),
            self._format(vl_pis_st), self._format(vl_cofins_st)
        ]
        linhas_sped = ["|" + "|".join(c100) + "|"]

        itens_para_c190 = []

        for det in dets:
            n_item = det.get('nItem', '')
            prod = det.find('nfe:prod', ns)
            imposto = det.find('nfe:imposto', ns)

            cod_item = self._find_text(prod, 'cProd', ns)
            descr = self._find_text(prod, 'xProd', ns)
            qtd = self._find_text(prod, 'qCom', ns)
            unid = self._find_text(prod, 'uCom', ns)
            vl_item = self._find_text(prod, 'vProd', ns)
            vl_desc_item = self._find_text(prod, 'vDesc', ns) if prod.find('nfe:vDesc', ns) is not None else '0,00'
            ind_mov = '0'

            icms_group = imposto.find('nfe:ICMS', ns)
            if icms_group is not None:
                cst_icms, bc_icms, v_icms, aliq_icms = self._extract_icms_normal(icms_group, ns)
                st_bc, st_icms, st_aliq = self._extract_icms_st(icms_group, ns)
            else:
                cst_icms, bc_icms, v_icms, aliq_icms = "000", 0.0, 0.0, 0.0
                st_bc, st_icms, st_aliq = 0.0, 0.0, 0.0

            cfop = self._find_text(prod, 'CFOP', ns) if prod.find('nfe:CFOP', ns) is not None else ""
            ind_apur = '0'

            v_ipi, p_ipi, bc_ipi, cst_ipi = self._extract_ipi(imposto, ns)
            cst_pis, vbc_pis, aliq_pis, vpis, cst_cof, vbc_cof, aliq_cof, vcof = self._extract_pis_cofins(imposto, ns)

            quant_bc_pis = "0,000"
            aliq_pis_quant = "0,00"
            quant_bc_cofins = "0,000"
            aliq_cofins_quant = "0,00"

            c170 = [
                "C170", n_item, cod_item, descr, self._format(qtd), unid,
                self._format(vl_item), self._format(vl_desc_item), ind_mov,
                cst_icms, cfop, "", self._format(bc_icms), self._format(aliq_icms),
                self._format(v_icms), self._format(st_bc), self._format(st_aliq), self._format(st_icms),
                ind_apur, cst_ipi, "", self._format(bc_ipi), self._format(p_ipi), self._format(v_ipi),
                cst_pis, self._format(vbc_pis), self._format(aliq_pis), quant_bc_pis, aliq_pis_quant, self._format(vpis),
                cst_cof, self._format(vbc_cof), self._format(aliq_cof), quant_bc_cofins, aliq_cofins_quant, self._format(vcof),
                "", "0,00"
            ]
            linhas_sped.append("|" + "|".join(c170) + "|")

            # usa o CST já formatado como chave
            key = (cst_icms, cfop, aliq_icms)
            vl_opr_item = float(vl_item) if vl_item else 0.0
            itens_para_c190.append((key, vl_opr_item, bc_icms, v_icms, st_bc, st_icms, v_ipi))

        agrupado = {}
        for key, vl_opr, bc, v_icms, st_bc, st_icms, v_ipi in itens_para_c190:
            if key not in agrupado:
                agrupado[key] = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
            agrupado[key][0] += vl_opr
            agrupado[key][1] += bc
            agrupado[key][2] += v_icms
            agrupado[key][3] += st_bc
            agrupado[key][4] += st_icms
            agrupado[key][5] += v_ipi

        for (cst, cfop, aliq), vals in agrupado.items():
            c190 = [
                "C190", cst, cfop, self._format(aliq),
                self._format(vals[0]), self._format(vals[1]), self._format(vals[2]),
                self._format(vals[3]), self._format(vals[4]), "0,00",
                self._format(vals[5]), ""
            ]
            linhas_sped.append("|" + "|".join(c190) + "|")

        self.text_output.setPlainText("\n".join(linhas_sped))
        self.lbl_status.setText("Registros gerados. Copie ou salve.")
        self.btn_save.setEnabled(True)

    def save_file(self):
        conteudo = self.text_output.toPlainText()
        if not conteudo:
            QMessageBox.warning(self, "Aviso", "Nada para salvar.")
            return
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Salvar registros SPED", "", "Arquivos texto (*.txt);;Todos (*.*)"
        )
        if not file_path:
            return
        try:
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(conteudo)
            QMessageBox.information(self, "Sucesso", f"Arquivo salvo em:\n{file_path}")
        except Exception as e:
            QMessageBox.critical(self, "Erro", f"Não foi possível salvar:\n{e}")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = MainWindow()
    win.show()
    sys.exit(app.exec())