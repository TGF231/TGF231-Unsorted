BEGIN
UPDATE
    saidasitens si1
SET
    si1.saidaitem_valor_bcicms = CASE
        WHEN si1.saidaitem_valor_bcicms > 0
        OR si1.csticms_id = '060'
        OR si1.csticms_id = '040'
        OR si1.csticms_id = '041' THEN '0'
        ELSE (
            SELECT
                si2.saidaitem_total_liquido
            FROM
                saidasitens si2
            WHERE
                si2.saidas_id = :saida_origem_id
                AND si2.produtos_id = si1.produtos_id ROWS 1
        )
    END
WHERE
    si1.saidas_id = :saida_destino_id
    AND si1.produtos_id = (
        SELECT
            produtos_id
        FROM
            saidasitens
        WHERE
            saidas_id = :saida_origem_id ROWS 1
    );

UPDATE
    saidasitens si1
SET
    si1.saidaitem_icms = CASE
        WHEN si1.csticms_id = '060'
        OR si1.csticms_id = '040'
        OR si1.csticms_id = '041' THEN '0'
        ELSE '18'
    END,
    si1.saidaitem_preco = '0',
    si1.saidaitem_valor_icms = CASE
        WHEN si1.saidaitem_valor_bcicms > 0
        OR si1.csticms_id = '060'
        OR si1.csticms_id = '040'
        OR si1.csticms_id = '041' THEN '0'
        ELSE (
            SELECT
                si2.saidaitem_total_liquido * 18 / 100
            FROM
                saidasitens si2
            WHERE
                si2.saidas_id = :saida_origem_id
                AND si2.produtos_id = si1.produtos_id ROWS 1
        )
    END
WHERE
    si1.saidas_id = :saida_destino_id;

UPDATE
    saidas s
SET
    s.saida_valor_bcicms = (
        SELECT
            SUM(si.saidaitem_valor_bcicms)
        FROM
            saidasitens si
        WHERE
            si.saidas_id = :saida_destino_id
    ),
    s.saida_valor_icms = (
        SELECT
            SUM(si.saidaitem_valor_icms)
        FROM
            saidasitens si
        WHERE
            si.saidas_id = :saida_destino_id
    )
WHERE
    s.saidas_id = :saida_destino_id;

UPDATE
    saidasitens si
SET
    si.saidaitem_valor_bcpis = (
        si.saidaitem_valor_bcicms - si.saidaitem_valor_icms
    ),
    si.saidaitem_valor_bccofins = (
        si.saidaitem_valor_bcicms - si.saidaitem_valor_icms
    ),
    si.saidaitem_pis = '0.65',
    si.saidaitem_cofins = '3',
    si.saidaitem_valor_pis = (
        (
            si.saidaitem_valor_bcicms - si.saidaitem_valor_icms
        ) * 0.65 / 100
    ),
    si.saidaitem_valor_cofins = (
        (
            si.saidaitem_valor_bcicms - si.saidaitem_valor_icms
        ) * 3 / 100
    )
WHERE
    si.saidas_id = :saida_destino_id;

UPDATE
    saidas s
SET
    s.saida_valor_pis = (
        SELECT
            SUM(si.saidaitem_valor_pis)
        FROM
            saidasitens si
        WHERE
            si.saidas_id = :saida_destino_id
    )
WHERE
    s.saidas_id = :saida_destino_id;

UPDATE
    saidas s
SET
    s.saida_valor_cofins = (
        SELECT
            SUM(si.saidaitem_valor_cofins)
        FROM
            saidasitens si
        WHERE
            si.saidas_id = :saida_destino_id
    )
WHERE
    s.saidas_id = :saida_destino_id;

END