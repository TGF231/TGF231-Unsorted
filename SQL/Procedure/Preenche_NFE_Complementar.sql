create
or alter procedure PREENCHE_NFE_COMPL (
    SAIDA_ORIGEM_ID INTEIRO not null,
    SAIDA_DESTINO_ID INTEIRO not null
) as declare variable TEMP_TOTAL_LIQUIDO decimal(18, 2);

declare variable PRODUTOS_ID INTEIRO;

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

BEGIN FOR
SELECT
    si.produtos_id,
    si.saidaitem_total_liquido - si.saidaitem_valor_icms AS temp_total_liquido
FROM
    saidasitens si
WHERE
    si.saidas_id = :saida_origem_id INTO :produtos_id,
    :temp_total_liquido DO BEGIN
UPDATE
    saidasitens si
SET
    si.saidaitem_valor_bcpis = :temp_total_liquido,
    si.saidaitem_valor_bccofins = :temp_total_liquido,
    si.cstpis_id = '01',
    si.cstcofins_id = '01',
    si.saidaitem_pis = '0.65',
    si.saidaitem_cofins = '3',
    si.saidaitem_valor_pis = :temp_total_liquido * 0.65 / 100,
    si.saidaitem_valor_cofins = :temp_total_liquido * 3 / 100
WHERE
    si.produtos_id = :produtos_id
    and si.saidas_id = :saida_destino_id;

END
END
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