create or alter procedure INSERIR_CLIENTE_TIPOCLIENTE
as
declare variable PESSOAS_ID integer;
declare variable TIPO_PESSOA integer;
declare variable TIPO_CONTRIBUINTE integer;
declare variable TIPO_CONSUMIDOR integer;
BEGIN
  BEGIN
    INSERT INTO tiposclientes (tipocliente_nome) VALUES (1000, 'PESSOA FISICA');
  END
  BEGIN
    INSERT INTO tiposclientes (tipocliente_nome) VALUES ('PESSOA JURIDICA');
  END
  BEGIN
    INSERT INTO tiposclientes (tipocliente_nome) VALUES ('PRODUTOR RURAL');
  END
  BEGIN
    INSERT INTO tiposclientes (tipocliente_nome) VALUES ('CONTRIBUINTE ICMS');
  END
  BEGIN
    INSERT INTO tiposclientes (tipocliente_nome) VALUES ('CONTRIBUINTE ISENTO');
  END
  BEGIN
    INSERT INTO tiposclientes (tipocliente_nome) VALUES ('NÃO CONTRIBUINTE');
  END
  BEGIN
    INSERT INTO tiposclientes (tipocliente_nome) VALUES ('CONSUMIDOR NORMAL');
  END
  BEGIN
    INSERT INTO tiposclientes (tipocliente_nome) VALUES ('CONSUMIDOR FINAL');
  END
  FOR SELECT pessoas_id, pessoa_f_j FROM pessoas INTO :pessoas_id, :tipo_pessoa DO
  BEGIN
    IF (:tipo_pessoa = '0') THEN
    BEGIN
      INSERT INTO clientes_tiposclientes (clientes_id, tiposclientes_id)
      VALUES (:pessoas_id, 1000); -- 0 para Pessoa Física
    END
    ELSE IF (:tipo_pessoa = '1') THEN
    BEGIN
      INSERT INTO clientes_tiposclientes (clientes_id, tiposclientes_id)
      VALUES (:pessoas_id, 1001); -- 1 para Pessoa Jurídica
    END
    ELSE IF (:tipo_pessoa = '2') THEN
    BEGIN
      INSERT INTO clientes_tiposclientes (clientes_id, tiposclientes_id)
      VALUES (:pessoas_id, 1002); -- 2 para Produtor Rural
    END
  END
  FOR SELECT pessoa_contribuinte_icms FROM pessoas INTO :tipo_contribuinte DO
  BEGIN
    IF (:tipo_contribuinte = '1') THEN
    BEGIN
      INSERT INTO clientes_tiposclientes (clientes_id, tiposclientes_id)
      VALUES (:pessoas_id, 1003); -- 1 para Contribuinte ICMS
    END
    ELSE IF (:tipo_contribuinte = '2') THEN
    BEGIN
      INSERT INTO clientes_tiposclientes (clientes_id, tiposclientes_id)
      VALUES (:pessoas_id, 1004); -- 2 para Contribuinte ISENTO
    END
    ELSE IF (:tipo_contribuinte = '9') THEN
    BEGIN
      INSERT INTO clientes_tiposclientes (clientes_id, tiposclientes_id)
      VALUES (:pessoas_id, 1005); -- 9 para Não Contribuinte
    END
      FOR SELECT pessoa_tipo_consumidor FROM pessoas INTO :tipo_consumidor DO
      IF (:tipo_consumidor = '0') THEN
    BEGIN
      INSERT INTO clientes_tiposclientes (clientes_id, tiposclientes_id)
      VALUES (:pessoas_id, 1006); -- 0 para Consumidor Normal
    END
    ELSE IF (:tipo_consumidor = '1') THEN
    BEGIN
      INSERT INTO clientes_tiposclientes (clientes_id, tiposclientes_id)
      VALUES (:pessoas_id, 1007); -- 1 para Consumidor Final
    END
  END
END
