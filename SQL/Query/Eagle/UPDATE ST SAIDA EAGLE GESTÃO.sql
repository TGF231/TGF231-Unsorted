UPDATE saidasitens
SET saidaitem_valor_icmsst =
    (saidaitem_valor_bcicmsst * 18 / 100) - saidaitem_valor_icms
WHERE saidas_id = 10724
  AND produtos_id NOT IN (
      5892,
      10623,
      79991,
      81888,
      84027,
      90872,
      104307
  );
--select * from saidasitens where saidaitem_ipi = 6.5 and saidas_id = 10724