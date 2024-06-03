CREATE OR ALTER PROCEDURE CORRIGE_NUMERO_OPERACAO
AS
DECLARE VARIABLE ULTIMA_NOTA INTEGER;
BEGIN
  -- Seleciona o último numero_nota_fiscal gerado na tabela saidas
  SELECT MAX(saida_nota_fiscal)
  FROM saidas 
  INTO :ULTIMA_NOTA;

  -- Atualiza o campo numero_nota_fiscal na view operacoes_ com o valor obtido
  UPDATE operacoes_
  SET numero_nota_fiscal = :ULTIMA_NOTA
  WHERE modelo = '02';
END