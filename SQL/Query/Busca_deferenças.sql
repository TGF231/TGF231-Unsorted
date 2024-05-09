SELECT
    s.saidas_id,
    s.saida_valor_bcicms,
    s.saida_valor_icms,
    al.vl_bc_icms,
    al.vl_icms,
    olf.saida_id
FROM
    saidas s
    LEFT JOIN observ_lancamentos_fiscais olf ON s.saidas_id = olf.saida_id
    LEFT JOIN ajuste_lancamento_fiscal al ON olf.id = al.obs_lanc_fiscal_id
WHERE
    s.saida_valor_icms <> al.vl_icms