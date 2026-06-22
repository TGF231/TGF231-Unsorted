"""testar_parsers.py — Testa o motor genérico de parsing contra os dois
leiautes (ICMS/IPI e Contribuições), sem precisar abrir a interface PyQt.

Uso:
    python gerar_arquivos_teste.py   (gera os arquivos de exemplo, uma vez)
    python testar_parsers.py         (roda o teste)
"""
from pathlib import Path
from layout import LayoutSped
from parser import SpedParser

BASE_DIR = Path(__file__).resolve().parent


def testar(nome_layout, caminho_arquivo):
    print(f"\n{'=' * 60}\nLayout: {nome_layout}  |  Arquivo: {caminho_arquivo.name}\n{'=' * 60}")

    layout = LayoutSped.carregar_de_arquivo(BASE_DIR / "layouts" / f"{nome_layout}.json")
    parser = SpedParser(layout)

    codigos_filhos = [cod for cod, d in layout.registros.items() if d.pai is not None]
    resultados, orfaos = parser.extrair(caminho_arquivo, codigos_filhos)

    for codigo in codigos_filhos:
        linhas = resultados.get(codigo, [])
        defn = layout.get(codigo)
        nomes_chave = parser._chaves_propagadas(defn.pai)
        colunas = nomes_chave + defn.campos
        print(f"\n-- {codigo} ({len(linhas)} linhas) --")
        print(" | ".join(colunas))
        for linha in linhas[:4]:
            print(" | ".join(linha))
        if len(linhas) > 4:
            print(f"... (+{len(linhas) - 4} linhas)")

    # também demonstra a contagem genérica (equivalente ao antigo contar_c100)
    total, entradas, saidas = parser.contar_registro_raiz(caminho_arquivo, "C100", "IND_OPER")
    print(f"\nContagem do registro raiz (C100): total={total}, entradas={entradas}, saidas={saidas}")

    if orfaos:
        print(f"\nAviso — registros órfãos encontrados: {orfaos}")
    else:
        print("\nNenhum registro órfão encontrado.")


if __name__ == "__main__":
    exemplos_dir = BASE_DIR / "exemplos"
    arquivo_icms = exemplos_dir / "exemplo_icms_ipi.txt"
    arquivo_contrib = exemplos_dir / "exemplo_contribuicoes.txt"

    if not arquivo_icms.exists() or not arquivo_contrib.exists():
        print("Arquivos de exemplo não encontrados. Rode primeiro:\n    python gerar_arquivos_teste.py\n")
    else:
        testar("icms_ipi", arquivo_icms)
        testar("contribuicoes", arquivo_contrib)
