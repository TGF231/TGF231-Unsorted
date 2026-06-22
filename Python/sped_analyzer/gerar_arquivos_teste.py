"""gerar_arquivos_teste.py — Gera arquivos SPED sintéticos (.txt) a partir
de qualquer leiaute JSON, só para testar o motor de parsing.

IMPORTANTE: isso NÃO produz um SPED "válido" do ponto de vista fiscal —
os valores são fictícios e os registros obrigatórios do bloco 0/9 estão
simplificados. É só uma massa de dados consistente com o número de
campos de cada registro, para você rodar testar_parsers.py sem precisar
de um arquivo real.

Uso:
    python gerar_arquivos_teste.py
"""
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
LAYOUTS_DIR = BASE_DIR / "layouts"
SAIDA_DIR = BASE_DIR / "exemplos"


def valor_fake(nome_campo, indice_doc, indice_item=None):
    sufixo = f"{indice_doc}" + (f"_{indice_item}" if indice_item else "")
    if nome_campo.startswith("VL_") or nome_campo.startswith("ALIQ_") or nome_campo.startswith("QUANT_"):
        base = 100 + indice_doc * 10 + (indice_item or 0) * 3
        return f"{base:.2f}"
    if nome_campo == "NUM_DOC":
        return f"{100000 + indice_doc}"
    if nome_campo == "SER":
        return "1"
    if nome_campo == "QTD":
        return f"{1 + (indice_item or 0)}"
    if nome_campo in ("DT_DOC", "DT_E_S"):
        return "01012025"
    if nome_campo == "IND_OPER":
        return "0" if indice_doc % 2 == 0 else "1"
    if nome_campo == "IND_EMIT":
        return "0"
    if nome_campo == "COD_MOD":
        return "55"
    if nome_campo == "COD_SIT":
        return "00"
    return f"{nome_campo}_{sufixo}"


def gerar_linha(codigo, campos, indice_doc, indice_item=None):
    valores = [valor_fake(c, indice_doc, indice_item) for c in campos]
    return "|" + "|".join([codigo] + valores) + "|"


def gerar_arquivo(nome_layout, nome_arquivo_saida, n_documentos=3, n_itens_por_doc=2):
    caminho_json = LAYOUTS_DIR / f"{nome_layout}.json"
    with open(caminho_json, "r", encoding="utf-8") as f:
        dados = json.load(f)

    registros = dados["registros"]
    raiz_codigo = next(cod for cod, d in registros.items() if d.get("pai") is None)
    filhos = [cod for cod, d in registros.items() if d.get("pai") == raiz_codigo]

    linhas = ["|0000|018|0||EMPRESA TESTE LTDA|12345678000199|||MG|||||"]
    for doc in range(1, n_documentos + 1):
        linhas.append(gerar_linha(raiz_codigo, registros[raiz_codigo]["campos"], doc))
        for cod_filho in filhos:
            for item in range(1, n_itens_por_doc + 1):
                linhas.append(gerar_linha(cod_filho, registros[cod_filho]["campos"], doc, item))
    linhas.append("|9999|0001|")

    SAIDA_DIR.mkdir(exist_ok=True)
    caminho_saida = SAIDA_DIR / nome_arquivo_saida
    with open(caminho_saida, "w", encoding="latin-1", errors="replace") as f:
        f.write("\n".join(linhas) + "\n")

    print(f"Gerado: {caminho_saida}  ({n_documentos} documentos x {len(filhos)} tipo(s) de filho: {filhos})")


if __name__ == "__main__":
    gerar_arquivo("icms_ipi", "exemplo_icms_ipi.txt")
    gerar_arquivo("contribuicoes", "exemplo_contribuicoes.txt")
