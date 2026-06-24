#!/usr/bin/env python3
"""
Corrige CST_IPI de 99 para 49 nos registros C170 de notas de entrada no SPED Fiscal.

Uso:
    python corrige_cst_ipi.py arquivo_entrada.txt arquivo_saida.txt
"""

import sys


def corrigir_sped(entrada, saida):
    # Tentar os encodings mais comuns de arquivos SPED
    for encoding in ("utf-8", "latin-1", "cp1252"):
        try:
            with open(entrada, "r", encoding=encoding) as f:
                linhas = f.readlines()
            break
        except UnicodeDecodeError:
            continue
    else:
        raise RuntimeError("Não foi possível ler o arquivo com os encodings testados.")

    dentro_entrada = False  # indica se estamos dentro de um C100 de entrada
    novo_conteudo = []

    for linha in linhas:
        original = linha
        linha = linha.strip()

        # Mantém linhas que não começam com '|' (cabeçalhos, etc.)
        if not linha.startswith("|"):
            novo_conteudo.append(original)
            continue

        # Remove os pipes inicial e final e divide
        partes = linha.split("|")
        # O primeiro e último elementos serão strings vazias, removemos
        if len(partes) >= 2:
            partes = partes[1:-1]
        else:
            novo_conteudo.append(original)
            continue

        if not partes:
            novo_conteudo.append(original)
            continue

        reg = partes[0]

        # -----------------------------------------------------------------
        # Ao encontrar um C100, define se é nota de entrada (IND_OPER = '0')
        # -----------------------------------------------------------------
        if reg == "C100":
            # IND_OPER é o campo 2 (índice 1)
            if len(partes) > 1 and partes[1] == "0":
                dentro_entrada = True
            else:
                dentro_entrada = False
            novo_conteudo.append(original)
            continue

        # -----------------------------------------------------------------
        # Correção do CST_IPI no C170, apenas dentro de notas de entrada
        # -----------------------------------------------------------------
        if reg == "C170" and dentro_entrada:
            # O campo CST_IPI é o 21º campo (índice 20 na lista)
            if len(partes) > 20 and partes[20] == "99":
                partes[20] = "49"
                nova_linha = "|" + "|".join(partes) + "|\n"
                novo_conteudo.append(nova_linha)
                continue

        # Demais casos: linha original inalterada
        novo_conteudo.append(original)

    # Escreve o arquivo corrigido
    with open(saida, "w", encoding=encoding) as f:
        for linha in novo_conteudo:
            f.write(linha)

    print(f"Correção concluída. Arquivo salvo como: {saida}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Uso: python corrige_cst_ipi.py <arquivo_entrada> <arquivo_saida>")
        sys.exit(1)

    arquivo_entrada = sys.argv[1]
    arquivo_saida = sys.argv[2]
    corrigir_sped(arquivo_entrada, arquivo_saida)
