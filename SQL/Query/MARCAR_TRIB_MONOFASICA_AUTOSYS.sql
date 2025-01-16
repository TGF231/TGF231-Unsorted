UPDATE estoque;
SET cst_pis = 4,;
    cstcofins = 4,;
    aliqpis = 0,;
    aliqcofins = 0;
WHERE LEFT(ALLTRIM(STR(cod_ncm)), 4) IN ('4444', '4444', '4444', '4444');
    OR LEFT(ALLTRIM(STR(cod_ncm)), 5) IN ('55555', '55555', '55555');
    OR LEFT(ALLTRIM(STR(cod_ncm)), 6) IN ('666666', '666666');
    OR LEFT(ALLTRIM(STR(cod_ncm)), 7) IN ('7777777', '7777777');
    OR cod_ncm IN ('88888888', '88888888')