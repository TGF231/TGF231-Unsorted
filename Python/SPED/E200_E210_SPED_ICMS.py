import sys
from collections import defaultdict
from datetime import datetime


def ler_sped(caminho_arquivo):
    """Lê o arquivo SPED e retorna uma lista de dicionários com os dados das linhas."""
    dados = []
    try:
        with open(caminho_arquivo, "r", encoding="latin-1") as f:
            for linha in f:
                linha = linha.strip()
                if not linha:
                    continue
                campos = linha.split("|")
                # O formato SPED geralmente começa com '|', então o primeiro campo é vazio.
                # Exemplo: |E200|SP|01012023|31012023|\n
                # Após split('|'): ['', 'E200', 'SP', '01012023', '31012023', '']
                registro = {
                    "tipo": campos[1],
                    "campos": [
                        c for c in campos[2:-1]
                    ],  # Ignora o primeiro e último (vazios)
                    "linha": linha,
                }
                dados.append(registro)
    except FileNotFoundError:
        print(f"Erro: Arquivo não encontrado em '{caminho_arquivo}'")
        sys.exit(1)
    return dados


def processar_sped(dados):
    """Processa os dados do SPED, acumulando valores e validando registros."""
    # Dicionário para acumular VL_ICMS_ST por UF e período
    analitico = defaultdict(lambda: defaultdict(float))
    # Dicionário para guardar os períodos de cada E200
    e200_periodos = defaultdict(list)
    # Dicionário para guardar os valores de cada E210
    e210_valores = defaultdict(lambda: defaultdict(float))

    # Estado para rastrear UF e data dos registros pai
    uf_atual = None
    dt_doc_atual = None

    for reg in dados:
        tipo = reg["tipo"]
        campos = reg["campos"]

        # ================== REGISTROS PAI ==================
        # Guardam UF e data para os filhos (C190, C590, etc.)
        if tipo == "C100":
            # UF está no campo 03 (índice 2 da lista 'campos')
            uf_atual = campos[2] if len(campos) > 2 else uf_atual
            dt_doc_atual = (
                campos[10] if len(campos) > 10 else dt_doc_atual
            )  # DT_E_S (campo 11)
        elif tipo == "C500":
            uf_atual = campos[2] if len(campos) > 2 else uf_atual
            dt_doc_atual = (
                campos[10] if len(campos) > 10 else dt_doc_atual
            )  # DT_DOC (campo 11)
        elif tipo == "C600":
            uf_atual = campos[2] if len(campos) > 2 else uf_atual
            dt_doc_atual = (
                campos[4] if len(campos) > 4 else dt_doc_atual
            )  # DT_DOC (campo 05)
        elif tipo == "C700":
            uf_atual = campos[2] if len(campos) > 2 else uf_atual
            dt_doc_atual = (
                campos[4] if len(campos) > 4 else dt_doc_atual
            )  # DT_DOC_FIN (campo 05)

        # ================== REGISTROS ANALÍTICOS ==================
        elif tipo in ("C190", "C590", "C690", "C791"):
            if uf_atual and dt_doc_atual:
                try:
                    if tipo == "C791":
                        # Campo 03 (índice 2)
                        vl_icms_st = (
                            float(campos[2].replace(",", ".")) if campos[2] else 0.0
                        )
                    else:
                        # Campo 09 (índice 8)
                        vl_icms_st = (
                            float(campos[8].replace(",", ".")) if campos[8] else 0.0
                        )

                    # Acumula o valor no dicionário: analitico[UF][data] += valor
                    analitico[uf_atual][dt_doc_atual] += vl_icms_st
                except (ValueError, IndexError):
                    pass

        # ================== REGISTROS DE APURAÇÃO ==================
        elif tipo == "E200":
            uf_e200 = campos[1] if len(campos) > 1 else None  # Campo 02 (índice 1)
            dt_ini_e200 = campos[2] if len(campos) > 2 else None  # Campo 03 (índice 2)
            dt_fin_e200 = campos[3] if len(campos) > 3 else None  # Campo 04 (índice 3)
            if uf_e200 and dt_ini_e200 and dt_fin_e200:
                e200_periodos[uf_e200].append(
                    {"dt_ini": dt_ini_e200, "dt_fin": dt_fin_e200}
                )

        elif tipo == "E210":
            uf_e210 = uf_atual  # E210 é filho do E200, então a UF é a mesma do pai
            if uf_e210:
                try:
                    # VL_RETENCAO_ST (campo 08, índice 7)
                    vl_retencao = (
                        float(campos[7].replace(",", "."))
                        if len(campos) > 7 and campos[7]
                        else 0.0
                    )
                    e210_valores[uf_e210]["VL_RETENCAO_ST"] += vl_retencao
                except (ValueError, IndexError):
                    pass

    return analitico, e200_periodos, e210_valores


def gerar_relatorio(analitico, e200_periodos, e210_valores):
    """Gera e imprime o relatório de análise."""
    print("=" * 60)
    print("ANÁLISE DE APURAÇÃO DE ICMS-ST (E200/E210)")
    print("=" * 60)

    # --- ANÁLISE POR UF E PERÍODO ---
    print("\n1. ANÁLISE DOS VALORES ACUMULADOS (VL_ICMS_ST)")
    print("-" * 50)
    for uf, periodos in e200_periodos.items():
        print(f"\nUF: {uf}")
        for periodo in periodos:
            dt_ini = periodo["dt_ini"]
            dt_fin = periodo["dt_fin"]
            chave_periodo = f"{dt_ini} a {dt_fin}"

            # Soma os valores dos analíticos para este período
            soma = 0.0
            if uf in analitico:
                for data, valor in analitico[uf].items():
                    if dt_ini <= data <= dt_fin:
                        soma += valor

            print(f"  Período: {chave_periodo}")
            print(f"  Soma dos VL_ICMS_ST (C190, C590, C690, C791): R$ {soma:,.2f}")

            # Verifica regra de obrigatoriedade do E200
            if soma > 0:
                print(
                    f"  Status E200: OK (Soma > 0, E200 é obrigatório e foi encontrado)"
                )
            else:
                print(
                    f"  Status E200: VERIFICAR (Soma = 0, E200 pode ser desnecessário ou faltam dados)"
                )

    # --- COMPARAÇÃO COM E210 ---
    print("\n" + "=" * 60)
    print("2. COMPARAÇÃO COM O REGISTRO E210 (VL_RETENCAO_ST)")
    print("-" * 50)
    for uf, dados_e210 in e210_valores.items():
        if uf in analitico:
            # Soma total de todos os períodos para esta UF
            soma_total = sum(analitico[uf].values())
            vl_retencao = dados_e210.get("VL_RETENCAO_ST", 0.0)
            print(f"\nUF: {uf}")
            print(f"  Soma Total dos VL_ICMS_ST (Analíticos): R$ {soma_total:,.2f}")
            print(f"  Valor em E210 (VL_RETENCAO_ST): R$ {vl_retencao:,.2f}")
            diferenca = vl_retencao - soma_total
            if abs(diferenca) < 0.01:
                print(f"  Resultado: VALORES CONFEREM!")
            else:
                print(f"  Resultado: DIVERGÊNCIA DE R$ {diferenca:,.2f}")
        else:
            print(f"\nUF: {uf} - Sem dados analíticos para comparação.")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Uso: python analisa_icms_st.py <caminho_do_arquivo_SPED.txt>")
        sys.exit(1)

    arquivo_sped = sys.argv[1]
    dados = ler_sped(arquivo_sped)
    analitico, e200_periodos, e210_valores = processar_sped(dados)
    gerar_relatorio(analitico, e200_periodos, e210_valores)
