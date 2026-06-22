# -*- coding: utf-8 -*-
"""
query_builder.py

Reconstrói, condição por condição, exatamente a mesma lógica de WHERE do
script T-SQL original (CORRIGE_ENTRADA_COMPLETO.sql), trocando cada @VARIAVEL
por um placeholder "?" (estilo pyodbc) e devolvendo a lista de parâmetros na
MESMA ordem em que aparecem no texto. Isso evita concatenação de string
(SQL injection) sem alterar a lógica de negócio do script original.

Cada função de construção devolve (sql: str, params: list).
"""

from typing import List, Tuple, Any
from config import ScriptConfig


def _sn(flag: bool) -> str:
    """Equivalente a 'S'/'N' do script original."""
    return "S" if flag else "N"


def _in_placeholders(values: List[str]) -> str:
    if not values:
        values = ["__SEM_VALOR__"]  # nunca deve casar com nada; usado só de guarda
    return ", ".join(["?"] * len(values))


def build_where(cfg: ScriptConfig, mode: str) -> Tuple[str, List[Any]]:
    """
    mode: "report"     -> filtro de filial é OBRIGATÓRIO e incondicional
                           (igual ao script original no modo relatório)
          "correction" -> filtro de filial só entra se
                           cfg.filtrar_filial_na_correcao = True
                           (o script original de correção NÃO filtra filial
                           — ver aviso no README)
    """
    conditions: List[str] = []
    params: List[Any] = []

    if mode == "report":
        conditions.append("mp.Filial__Codigo = ?")
        params.append(cfg.filtro_filial)
    elif mode == "correction" and cfg.filtrar_filial_na_correcao:
        conditions.append("mp.Filial__Codigo = ?")
        params.append(cfg.filtro_filial)

    conditions.append("m.Desefetivado = 0")
    conditions.append("m.Efetivado = 1")

    conditions.append(
        "(\n"
        "        (mp.Tipo = 'E' AND m.NotaEntradaRecebimento BETWEEN ? AND ?)\n"
        "        OR\n"
        "        (mp.Tipo = 'S' AND mn.Data_autorizacao BETWEEN ? AND ?)\n"
        "    )"
    )
    params += [cfg.data_inicial, cfg.data_final, cfg.data_inicial, cfg.data_final]

    conditions.append("(? = 'T' OR mp.Tipo = ?)")
    params += [cfg.tipo_movimento, cfg.tipo_movimento]

    conditions.append("(? = 'N' OR mp.CFOP = ?)")
    params += [_sn(cfg.usar_filtro_cfop), cfg.cfop_filtro]

    conditions.append("(? = 'N' OR mp.CFOP_Original = ?)")
    params += [_sn(cfg.usar_filtro_cfop_original), cfg.cfop_original_filtro]

    icms_list = cfg.cst_icms_filtro
    conditions.append(f"(? = 'N' OR mp.ICMS_CST IN ({_in_placeholders(icms_list)}))")
    params.append(_sn(cfg.usar_filtro_cst_icms))
    params += (icms_list if icms_list else ["__SEM_VALOR__"])

    pis_list = cfg.cst_pis_filtro
    conditions.append(f"(? = 'N' OR mp.PIS_CST IN ({_in_placeholders(pis_list)}))")
    params.append(_sn(cfg.usar_filtro_cst_pis))
    params += (pis_list if pis_list else ["__SEM_VALOR__"])

    conditions.append("(? = 'N' OR mp.PIS_Perc = ?)")
    params += [_sn(cfg.usar_filtro_al_pis), cfg.filtro_al_pis]

    cofins_list = cfg.cst_cofins_filtro
    conditions.append(f"(? = 'N' OR mp.COFINS_CST IN ({_in_placeholders(cofins_list)}))")
    params.append(_sn(cfg.usar_filtro_cst_cofins))
    params += (cofins_list if cofins_list else ["__SEM_VALOR__"])

    conditions.append("(? = 'N' OR mp.COFINS_Perc = ?)")
    params += [_sn(cfg.usar_filtro_al_cofins), cfg.filtro_al_cofins]

    conditions.append("(? = 'N' OR m.Nota_Entrada = ?)")
    params += [_sn(cfg.usar_filtro_numero_nota), cfg.numero_nota_filtro]

    conditions.append("(? = 'N' OR mp.Linha = ?)")
    params += [_sn(cfg.usar_filtro_nitem), cfg.filtro_nitem]

    conditions.append("(? = 'N' OR mp.Produto__Codigo = ?)")
    params += [_sn(cfg.usar_filtro_cod_prod), cfg.filtro_cod_prod]

    conditions.append("(? = 'N' OR p.NCM LIKE ?)")
    params += [_sn(cfg.usar_filtro_ncm), f"{cfg.filtro_ncm}%"]

    # Filtro de Modelo: no script original esta variável é configurada mas
    # NUNCA aplicada a nenhum WHERE (bug/variável morta). Reproduzimos esse
    # comportamento por padrão; só aplicamos de fato se o usuário ligar a
    # opção de melhoria "aplicar_filtro_modelo_de_fato".
    if cfg.aplicar_filtro_modelo_de_fato:
        conditions.append("(? = 'N' OR COALESCE(mn.Modelo, m.Nota_Entrada_Modelo) = ?)")
        params += [_sn(cfg.usar_filtro_modelo), cfg.filtro_modelo]

    where_sql = "\n    AND ".join(conditions)
    return where_sql, params


# ---------------------------------------------------------------------------
# RELATÓRIO (modo 'R' do script original)
# ---------------------------------------------------------------------------

REPORT_SELECT_COLUMNS = """\
    mp.FILIAL__CODIGO AS FILIAL,
    CASE WHEN m.NotaEntradaRecebimento <> '' THEN FORMAT(m.NotaEntradaRecebimento, 'dd/MM/yyyy HH:mm')
         ELSE FORMAT(mn.Data_autorizacao, 'dd/MM/yyyy HH:mm') END AS NOTA_DATA,
    COALESCE(mn.Numero_Nota, m.Nota_Entrada) AS NOTA_N,
    COALESCE(mn.Serie, m.Nota_Entrada_Serie) AS NOTA_SERIE,
    COALESCE(mn.Modelo, m.Nota_Entrada_Modelo) AS NOTA_MODELO,
    mp.PRODUTO__CODIGO AS PROD_COD,
    p.NOME AS PROD_DESCRICAO,
    p.NCM AS PROD_NCM,
    CAST(mp.VALOR_FINAL AS FLOAT) AS PROD_VL_TOTAL,
    mp.CFOP,
    mp.PIS_CST,
    CAST(mp.PIS_Perc AS FLOAT) AS PIS_ALIQ,
    mp.COFINS_CST,
    CAST(mp.COFINS_Perc AS FLOAT) AS COFINS_ALIQ,
    mp.NatRecPisCofins AS PSC_COFINS_NAT_REC"""

REPORT_FROM_JOINS = """\
FROM Movimento_Produto mp
INNER JOIN Movimento m ON m.IDE = mp.Movimento__Ide
LEFT JOIN Movimento_NFe mn ON m.ide = mn.Movimento__Ide
INNER JOIN Produto p ON mp.Produto__Codigo = p.Codigo"""


def build_report_query(cfg: ScriptConfig) -> Tuple[str, List[Any]]:
    where_sql, params = build_where(cfg, mode="report")
    sql = (
        f"SELECT\n{REPORT_SELECT_COLUMNS}\n"
        f"{REPORT_FROM_JOINS}\n"
        f"WHERE {where_sql}\n"
        "ORDER BY m.SEQUENCIA,\n"
        "    CASE WHEN m.NotaEntradaRecebimento <> '' THEN FORMAT(m.NotaEntradaRecebimento, 'dd/MM/yyyy HH:mm')\n"
        "         ELSE FORMAT(mn.Data_autorizacao, 'dd/MM/yyyy HH:mm') END,\n"
        "    mp.LINHA;"
    )
    return sql, params


def build_preview_query(cfg: ScriptConfig) -> Tuple[str, List[Any]]:
    """COUNT(*) de itens e notas que SERIAM afetados pela correção (modo 'correction')."""
    where_sql, params = build_where(cfg, mode="correction")
    sql = (
        "SELECT\n"
        "    COUNT(*) AS QTD_ITENS,\n"
        "    COUNT(DISTINCT m.Ide) AS QTD_NOTAS\n"
        f"{REPORT_FROM_JOINS}\n"
        f"WHERE {where_sql};"
    )
    return sql, params


def build_preview_sample_query(cfg: ScriptConfig, top_n: int = 200) -> Tuple[str, List[Any]]:
    """Amostra de linhas que seriam afetadas (mesmas colunas do relatório)."""
    where_sql, params = build_where(cfg, mode="correction")
    sql = (
        f"SELECT TOP {int(top_n)}\n{REPORT_SELECT_COLUMNS}\n"
        f"{REPORT_FROM_JOINS}\n"
        f"WHERE {where_sql}\n"
        "ORDER BY m.SEQUENCIA, mp.LINHA;"
    )
    return sql, params


# ---------------------------------------------------------------------------
# CORREÇÃO (modo 'C' do script original)
# ---------------------------------------------------------------------------

UPDATE_FROM_JOINS = """\
FROM Movimento_Produto mp
INNER JOIN Movimento m ON m.IDE = mp.Movimento__Ide
LEFT JOIN Movimento_NFe mn ON m.ide = mn.Movimento__Ide
INNER JOIN Produto p ON mp.Produto__Codigo = p.Codigo"""


def _build_update_statement(set_sql: str, set_params: List[Any], cfg: ScriptConfig) -> Tuple[str, List[Any]]:
    where_sql, where_params = build_where(cfg, mode="correction")
    sql = (
        "UPDATE mp\n"
        f"SET {set_sql}\n"
        f"{UPDATE_FROM_JOINS}\n"
        f"WHERE {where_sql};"
    )
    return sql, (set_params + where_params)


def build_correction_plan(cfg: ScriptConfig) -> List[Tuple[str, str, List[Any]]]:
    """
    Devolve uma lista ordenada de (rotulo, sql, params) — exatamente na mesma
    ordem em que as operações aparecem no script original — apenas para as
    operações que estiverem habilitadas em cfg. A operação de recálculo de
    totais do cabeçalho (Movimento) é sempre adicionada por último quando
    cfg.recalcular_totais é True, espelhando o comportamento incondicional
    do script original.
    """
    plan: List[Tuple[str, str, List[Any]]] = []

    if cfg.corrigir_cfop:
        sql, params = _build_update_statement("CFOP = ?", [cfg.cfop_destino], cfg)
        plan.append(("Corrigir CFOP", sql, params))

    if cfg.corrigir_cst_icms:
        sql, params = _build_update_statement("ICMS_CST = ?", [cfg.cst_icms_destino], cfg)
        plan.append(("Corrigir CST de ICMS", sql, params))

    if cfg.zerar_icms_normal:
        sql, params = _build_update_statement(
            "Base_ICMS = 0,\nValor_ICMS = 0,\nICMS_Perc = 0,\npRedBC = 0", [], cfg
        )
        plan.append(("Zerar ICMS Normal (base/alíq./redução/valor)", sql, params))

    if cfg.zerar_icms_st:
        sql, params = _build_update_statement(
            "Base_ICMS_ST = 0,\nValor_ICMS_ST = 0,\nICMS_Perc_ST = 0,\npRedBCST = 0", [], cfg
        )
        plan.append(("Zerar ICMS ST (base/alíq./MVA/valor)", sql, params))

    if cfg.corrigir_cst_pis:
        sql, params = _build_update_statement("PIS_CST = ?", [cfg.cst_pis_destino], cfg)
        plan.append(("Corrigir CST de PIS", sql, params))

    if cfg.corrigir_cst_cofins:
        sql, params = _build_update_statement("COFINS_CST = ?", [cfg.cst_cofins_destino], cfg)
        plan.append(("Corrigir CST de COFINS", sql, params))

    if cfg.zerar_pis:
        sql, params = _build_update_statement(
            "Base_PIS = 0,\nValor_PIS = 0,\nPIS_Perc = 0", [], cfg
        )
        plan.append(("Zerar PIS (base/alíq./valor)", sql, params))

    if cfg.zerar_cofins:
        sql, params = _build_update_statement(
            "Base_COFINS = 0,\nValor_COFINS = 0,\nCOFINS_Perc = 0", [], cfg
        )
        plan.append(("Zerar COFINS (base/alíq./valor)", sql, params))

    if cfg.recalcular_totais:
        where_sql, where_params = build_where(cfg, mode="correction")
        sql = (
            "UPDATE m\n"
            "SET\n"
            "    Base_ICMS = ISNULL(t.Base_ICMS, 0),\n"
            "    Valor_ICMS = ISNULL(t.Valor_ICMS, 0),\n"
            "    Base_ICMS_ST = ISNULL(t.Base_ICMS_ST, 0),\n"
            "    Valor_ICMS_ST = ISNULL(t.Valor_ICMS_ST, 0),\n"
            "    Base_PIS = ISNULL(t.Base_PIS, 0),\n"
            "    Valor_PIS = ISNULL(t.Valor_PIS, 0),\n"
            "    Base_COFINS = ISNULL(t.Base_COFINS, 0),\n"
            "    Valor_COFINS = ISNULL(t.Valor_COFINS, 0)\n"
            "FROM Movimento m\n"
            "INNER JOIN (\n"
            "    SELECT\n"
            "        movimento__ide,\n"
            "        SUM(Base_ICMS) AS Base_ICMS,\n"
            "        SUM(Valor_ICMS) AS Valor_ICMS,\n"
            "        SUM(Base_ICMS_ST) AS Base_ICMS_ST,\n"
            "        SUM(Valor_ICMS_ST) AS Valor_ICMS_ST,\n"
            "        SUM(Base_PIS) AS Base_PIS,\n"
            "        SUM(Valor_PIS) AS Valor_PIS,\n"
            "        SUM(Base_COFINS) AS Base_COFINS,\n"
            "        SUM(Valor_COFINS) AS Valor_COFINS\n"
            "    FROM Movimento_Produto\n"
            "    GROUP BY movimento__ide\n"
            ") t ON t.movimento__ide = m.ide\n"
            "LEFT JOIN Movimento_NFe mn ON m.ide = mn.Movimento__Ide\n"
            "LEFT JOIN Movimento_Produto mp ON m.Ide = mp.Movimento__Ide\n"
            "INNER JOIN Produto p ON mp.Produto__Codigo = p.Codigo\n"
            f"WHERE {where_sql};"
        )
        plan.append(("Recalcular totais do cabeçalho (Movimento)", sql, where_params))

    return plan


def format_sql_preview(sql: str, params: List[Any]) -> str:
    """Texto legível com SQL + parâmetros, para auditoria antes de executar."""
    lines = [sql, "", "Parâmetros (na ordem dos '?'):"]
    for i, p in enumerate(params, start=1):
        lines.append(f"  {i:>2}: {p!r}")
    return "\n".join(lines)
