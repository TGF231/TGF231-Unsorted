use etrade
select * from movimento_produto where Movimento__Ide in (select movimento__ide from movimento_nfe where XML_Autorizacao = '' and Modelo = 65 and Data_Emissao > '2026-02-28')