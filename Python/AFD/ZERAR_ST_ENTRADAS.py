#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Zera os campos de ICMS ST de todos os registros de entrada:
- C100 (cabeçalho): VL_BC_ICMS_ST e VL_ICMS_ST
- C170 (itens detalhados): VL_BC_ICMS_ST e VL_ICMS_ST
- C190 (totais analíticos): BC_ICMS_ST e VL_ICMS_ST

Somente para documentos com IND_OPER = 0 (entrada).
"""

import argparse
import os
import sys


def processar_sped(entrada, saida, encoding="utf-8"):
    documento_entrada = False

    with open(entrada, "r", encoding=encoding) as fin, open(
        saida, "w", encoding=encoding
    ) as fout:
        for linha_original in fin:
            linha = linha_original.rstrip("\r\n")
            if not linha:
                fout.write(linha_original)
                continue

            partes = linha.split("|")

            # --- C100: cabeçalho da nota ---
            if len(partes) > 24 and partes[1] == "C100":
                if partes[2] == "0":  # IND_OPER = entrada
                    documento_entrada = True
                    # Campos 23 (VL_BC_ICMS_ST) e 24 (VL_ICMS_ST)
                    partes[23] = "0,00"
                    partes[24] = "0,00"
                    fout.write("|".join(partes) + "\n")
                else:
                    documento_entrada = False
                    fout.write(linha_original)

            # --- C170: itens detalhados da nota ---
            elif (
                len(partes) > 18 and partes[1] == "C170"
            ):  # mínimo 19 posições (índices 0 a 18)
                if documento_entrada:
                    # Campo VL_BC_ICMS_ST (índice 16)
                    # Campo VL_ICMS_ST    (índice 18)
                    partes[16] = "0,00"
                    partes[18] = "0,00"
                    fout.write("|".join(partes) + "\n")
                else:
                    fout.write(linha_original)

            # --- C190: totais analíticos ---
            elif len(partes) > 9 and partes[1] == "C190":
                if documento_entrada:
                    # Campo BC_ICMS_ST (índice 8)
                    # Campo VL_ICMS_ST (índice 9)
                    partes[8] = "0,00"
                    partes[9] = "0,00"
                    fout.write("|".join(partes) + "\n")
                else:
                    fout.write(linha_original)

            # --- Demais registros: cópia fiel ---
            else:
                fout.write(linha_original)

    print(f"Arquivo processado com sucesso: {saida}")


def main():
    parser = argparse.ArgumentParser(
        description="Zera ICMS ST de C100, C170 e C190 para notas de entrada."
    )
    parser.add_argument("entrada", help="Arquivo SPED original")
    parser.add_argument("saida", help="Arquivo de saída com os campos zerados")
    parser.add_argument(
        "--encoding",
        default="utf-8",
        help="Codificação (padrão: utf-8). Ex: latin1, cp1252",
    )

    args = parser.parse_args()

    if not os.path.isfile(args.entrada):
        print(f"Erro: arquivo não encontrado: {args.entrada}", file=sys.stderr)
        sys.exit(1)

    processar_sped(args.entrada, args.saida, args.encoding)


if __name__ == "__main__":
    main()
