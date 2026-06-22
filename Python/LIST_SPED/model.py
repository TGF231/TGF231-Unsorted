import os
import pandas as pd


class SpedModel:
    @staticmethod
    def validar_arquivo(caminho):
        if not caminho or not os.path.exists(caminho):
            raise FileNotFoundError("Arquivo SPED não encontrado.")
        return caminho

    @staticmethod
    def contar_c100(caminho):
        entradas = 0
        saidas = 0
        with open(caminho, "r", encoding="utf-8", errors="ignore") as f:
            for linha in f:
                if linha.startswith("|C100|"):
                    campos = linha.strip().split("|")
                    if len(campos) > 2:
                        if campos[2] == "0":
                            entradas += 1
                        elif campos[2] == "1":
                            saidas += 1
        total = entradas + saidas
        return total, entradas, saidas

    @staticmethod
    def extrair_c170(caminho, cod_filtro=None):
        dados = []
        doc_atual = None
        oper_atual = None
        with open(caminho, "r", encoding="utf-8", errors="ignore") as f:
            for linha in f:
                linha = linha.strip()
                if not linha.startswith("|C"):
                    continue
                campos = linha.split("|")
                if campos and campos[0] == "":
                    campos = campos[1:]
                if campos and campos[-1] == "":
                    campos = campos[:-1]
                if not campos:
                    continue

                registro = campos[0]
                if registro == "C100":
                    if len(campos) >= 8:
                        oper_atual = campos[1]
                        doc_atual = campos[7]
                elif registro == "C170":
                    if doc_atual is None or oper_atual is None:
                        continue
                    if cod_filtro is not None and oper_atual != cod_filtro:
                        continue
                    if len(campos) >= 3:
                        num_item = campos[1]
                        cod_item = campos[2]
                        restante = campos[3:]
                        linha = [doc_atual, num_item, cod_item] + restante
                        dados.append(linha)
        if not dados:
            return None, None
        max_rest = max(len(linha) - 3 for linha in dados)
        colunas = ["NUM_DOC", "NUM_ITEM", "COD_ITEM"] + [
            f"CAMPO_{i+4}" for i in range(max_rest)
        ]
        for linha in dados:
            while len(linha) < len(colunas):
                linha.append("")
        df = pd.DataFrame(dados, columns=colunas)
        return df, len(df)

    @staticmethod
    def extrair_c190(caminho, cod_filtro=None):
        dados = []
        doc_atual = None
        oper_atual = None
        with open(caminho, "r", encoding="utf-8", errors="ignore") as f:
            for linha in f:
                linha = linha.strip()
                if not linha.startswith("|C"):
                    continue
                campos = linha.split("|")
                if campos and campos[0] == "":
                    campos = campos[1:]
                if campos and campos[-1] == "":
                    campos = campos[:-1]
                if not campos:
                    continue

                registro = campos[0]
                if registro == "C100":
                    if len(campos) >= 8:
                        oper_atual = campos[1]
                        doc_atual = campos[7]
                elif registro == "C190":
                    if doc_atual is None or oper_atual is None:
                        continue
                    if cod_filtro is not None and oper_atual != cod_filtro:
                        continue
                    if len(campos) >= 3:
                        linha = [
                            doc_atual,
                            campos[1] if len(campos) > 1 else "",
                            campos[2] if len(campos) > 2 else "",
                            campos[3] if len(campos) > 3 else "",
                            campos[4] if len(campos) > 4 else "",
                            campos[5] if len(campos) > 5 else "",
                            campos[6] if len(campos) > 6 else "",
                            campos[7] if len(campos) > 7 else "",
                            campos[8] if len(campos) > 8 else "",
                            campos[9] if len(campos) > 9 else "",
                            campos[10] if len(campos) > 10 else "",
                            campos[11] if len(campos) > 11 else "",
                        ]
                        dados.append(linha)
        if not dados:
            return None, None
        colunas = [
            "NUM_DOC",
            "CST_ICMS",
            "CFOP",
            "ALIQ_ICMS",
            "VL_OPR",
            "VL_BC_ICMS",
            "VL_ICMS",
            "VL_BC_ICMS_ST",
            "VL_ICMS_ST",
            "VL_RED_BC",
            "VL_IPI",
            "COD_OBS",
        ]
        df = pd.DataFrame(dados, columns=colunas)
        return df, len(df)
