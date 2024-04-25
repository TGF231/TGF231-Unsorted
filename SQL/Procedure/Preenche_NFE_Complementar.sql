create
or alter procedure PREENCHE_NFE_COMPL (
    SAIDA_ORIGEM_ID integer not null,
    SAIDA_DESTINO_ID integer not null
) as BEGIN
UPDATE
    saidasitens si1
SET
    si1.saidaitem_valor_bcicms = (
        SELECT
            si2.saidaitem_total_liquido
        FROM
            saidasitens si2
        WHERE
            si2.saidas_id = :saida_origem_id
            AND si2.produtos_id = si1.produtos_id ROWS 1
    ),
    si1.saidaitem_icms = '18',
    si1.saidaitem_preco = '0',
    si1.saidaitem_valor_icms = (
        SELECT
            si2.saidaitem_total * 18 / 100
        FROM
            saidasitens si2
        WHERE
            si2.saidas_id = :saida_origem_id
            AND si2.produtos_id = si1.produtos_id ROWS 1
    )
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
    saidasitens si1
SET
    si1.saidaitem_valor_bcpis = (
        SELECT
            si2.saidaitem_total_liquido - (si2.saidaitem_total_liquido * 18 / 100)
        FROM
            saidasitens si2
        WHERE
            si1.saidas_id = :saida_origem_id
    ),
    si1.saidaitem_valor_bccofins = (
        SELECT
            si2.saidaitem_total_liquido - (si2.saidaitem_total_liquido * 18 / 100)
        FROM
            saidasitens si2
        WHERE
            si1.saidas_id = :saida_origem_id
    ),
    si1.saidaitem_pis = '0.65',
    si1.saidaitem_cofins = '3',
    si1.saidaitem_valor_pis = (
        SELECT
            si2.saidaitem_total_liquido - (si2.saidaitem_total_liquido * 18 / 100)
        FROM
            saidasitens si2
        WHERE
            si2.saidas_id = :saida_origem_id
    ),
    si1.saidaitem_valor_cofins = (
        SELECT
            si2.saidaitem_total_liquido - (si2.saidaitem_total_liquido * 18 / 100)
        FROM
            saidasitens si2
        WHERE
            si2.saidas_id = :saida_origem_id
    )
WHERE
    si1.saidas_id = :saida_destino_id;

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