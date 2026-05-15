-- Opção 1: Um único UPDATE com CASE (recomendado)
UPDATE PRODUTOS_ICMS_INTER
SET 
    PRODUTO_ICMS = CASE ESTADOS_ID
        WHEN '01' THEN 19      -- ACRE
        WHEN '02' THEN 20.5    -- ALAGOAS
        WHEN '03' THEN 18      -- AMAPÁ
        WHEN '04' THEN 20      -- AMAZONAS
        WHEN '05' THEN 20.5    -- BAHIA
        WHEN '06' THEN 20      -- CEARÁ
        WHEN '07' THEN 20      -- DISTRITO FEDERAL
        WHEN '08' THEN 17      -- ESPÍRITO SANTO
        WHEN '09' THEN 19      -- GOIÁS
        WHEN '10' THEN 23      -- MARANHÃO
        WHEN '11' THEN 17      -- MATO GROSSO
        WHEN '12' THEN 17      -- MATO GROSSO DO SUL
        WHEN '13' THEN 18      -- MINAS GERAIS
        WHEN '14' THEN 19      -- PARANÁ
        WHEN '15' THEN 20      -- PARAÍBA
        WHEN '16' THEN 19.5    -- PARÁ
        WHEN '17' THEN 20.5    -- PERNAMBUCO
        WHEN '18' THEN 22.5    -- PIAUÍ
        WHEN '19' THEN 20      -- RIO DE JANEIRO
        WHEN '20' THEN 20      -- RIO GRANDE DO NORTE
        WHEN '21' THEN 17      -- RIO GRANDE DO SUL
        WHEN '22' THEN 19.5    -- RONDÔNIA
        WHEN '23' THEN 20      -- RORAIMA
        WHEN '24' THEN 17      -- SANTA CATARINA
        WHEN '25' THEN 19      -- SERGIPE
        WHEN '26' THEN 18      -- SÃO PAULO
        WHEN '27' THEN 20      -- TOCANTINS
        WHEN '28' THEN 18      -- EXTERIOR
        ELSE PRODUTO_ICMS      -- preserva outros estados não listados
    END,
    ALIQ_ICMS_INTERESTADUAL = CASE ESTADOS_ID
        WHEN '01' THEN 7    -- ACRE
        WHEN '02' THEN 7    -- ALAGOAS
        WHEN '03' THEN 7    -- AMAPÁ
        WHEN '04' THEN 7    -- AMAZONAS
        WHEN '05' THEN 7    -- BAHIA
        WHEN '06' THEN 7    -- CEARÁ
        WHEN '07' THEN 7    -- DISTRITO FEDERAL
        WHEN '08' THEN 7    -- ESPÍRITO SANTO
        WHEN '09' THEN 7    -- GOIÁS
        WHEN '10' THEN 7    -- MARANHÃO
        WHEN '11' THEN 7    -- MATO GROSSO
        WHEN '12' THEN 7    -- MATO GROSSO DO SUL
        WHEN '13' THEN 18   -- MINAS GERAIS
        WHEN '14' THEN 12   -- PARANÁ
        WHEN '15' THEN 7    -- PARAÍBA
        WHEN '16' THEN 7    -- PARÁ
        WHEN '17' THEN 7    -- PERNAMBUCO
        WHEN '18' THEN 7    -- PIAUÍ
        WHEN '19' THEN 12   -- RIO DE JANEIRO
        WHEN '20' THEN 7    -- RIO GRANDE DO NORTE
        WHEN '21' THEN 12   -- RIO GRANDE DO SUL
        WHEN '22' THEN 7    -- RONDÔNIA
        WHEN '23' THEN 12   -- RORAIMA
        WHEN '24' THEN 12   -- SANTA CATARINA
        WHEN '25' THEN 7    -- SERGIPE
        WHEN '26' THEN 12   -- SÃO PAULO
        WHEN '27' THEN 7    -- TOCANTINS
        WHEN '28' THEN 7    -- EXTERIOR
        ELSE ALIQ_ICMS_INTERESTADUAL  -- preserva outros estados não listados
    END
WHERE CSTICMS_ID SIMILAR TO ('%00')
  AND ESTADOS_ID IN ('01','02','03','04','05','06','07','08','09','10',
                     '11','12','13','14','15','16','17','18','19','20',
                     '21','22','23','24','25','26','27','28');