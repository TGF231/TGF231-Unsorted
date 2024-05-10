CREATE OR ALTER procedure INSERIR_CLIENTE_TIPOCLIENTE
as
declare variable PESSOAS_ID integer;
declare variable TIPO_PESSOA integer;
declare variable TIPO_CONTRIBUINTE integer;
declare variable TIPO_CONSUMIDOR integer;

begin
  for select pessoas_id, pessoa_f_j, pessoa_contribuinte_icms, pessoa_tipo_consumidor
      from pessoas
      into :pessoas_id, :tipo_pessoa, :tipo_contribuinte, :tipo_consumidor
  do
  begin
    if (:tipo_pessoa = 0) then
      INSERT INTO clientes_tiposclientes (clientes_id, tiposclientes_id)
      VALUES (:pessoas_id, 1000); -- 0 para Pessoa Física
    else if (:tipo_pessoa = 1) then
      INSERT INTO clientes_tiposclientes (clientes_id, tiposclientes_id)
      VALUES (:pessoas_id, 1001); -- 1 para Pessoa Jurídica
    else if (:tipo_pessoa = 2) then
      INSERT INTO clientes_tiposclientes (clientes_id, tiposclientes_id)
      VALUES (:pessoas_id, 1002); -- 2 para Produtor Rural

    if (:tipo_contribuinte = 1) then
      INSERT INTO clientes_tiposclientes (clientes_id, tiposclientes_id)
      VALUES (:pessoas_id, 1003); -- 1 para Contribuinte ICMS
    else if (:tipo_contribuinte = 2) then
      INSERT INTO clientes_tiposclientes (clientes_id, tiposclientes_id)
      VALUES (:pessoas_id, 1004); -- 2 para Contribuinte ISENTO
    else if (:tipo_contribuinte = 9) then
      INSERT INTO clientes_tiposclientes (clientes_id, tiposclientes_id)
      VALUES (:pessoas_id, 1005); -- 9 para Não Contribuinte

    if (:tipo_consumidor = 0) then
      INSERT INTO clientes_tiposclientes (clientes_id, tiposclientes_id)
      VALUES (:pessoas_id, 1006); -- 0 para Consumidor Normal
    else if (:tipo_consumidor = 1) then
      INSERT INTO clientes_tiposclientes (clientes_id, tiposclientes_id)
      VALUES (:pessoas_id, 1007); -- 1 para Consumidor Final
  end
end