CREATE OR ALTER PROCEDURE CORRIGIR_DUPLICADOS
AS
  /* Variáveis para identificar o grupo de CPF/CNPJ e RG/IE */
  DECLARE VARIABLE v_group_cpf VARCHAR(20);
  DECLARE VARIABLE v_group_ie  VARCHAR(20);
  /* Variável para o registro mestre (menor ID do grupo) */
  DECLARE VARIABLE v_min_id    INTEGER;
  /* Variáveis auxiliares para verificar se há indicador de tipo de pessoa nos duplicados */
  DECLARE VARIABLE v_flagCliente     INTEGER;
  DECLARE VARIABLE v_flagFornecedor  INTEGER;
  DECLARE VARIABLE v_flagFuncionario INTEGER;
  DECLARE VARIABLE v_flagFabricante  INTEGER;
  /* Variáveis para armazenar os valores de CPF/CNPJ e RG/IE do registro mestre */
  DECLARE VARIABLE v_master_cpf VARCHAR(20);
  DECLARE VARIABLE v_master_rg  VARCHAR(20);
BEGIN
  ------------------------------------------------------------------
  -- 1) Duplicados baseados em RG/IE (quando CPF/CNPJ está ausente)
  ------------------------------------------------------------------
  FOR SELECT PE.PESSOA_RG_IE
      FROM PESSOAS PE
      WHERE (PE.PESSOA_CPF_CNPJ IS NULL OR PE.PESSOA_CPF_CNPJ = '')
        AND PE.PESSOA_RG_IE IS NOT NULL
        AND UPPER(PE.PESSOA_RG_IE) <> 'ISENTO'
        AND PE.PESSOA_RG_IE <> ''
      GROUP BY PE.PESSOA_RG_IE
      HAVING COUNT(*) > 1
      INTO :v_group_ie
  DO
  BEGIN
    /* Busca o ID menor do grupo – o registro mestre */
    SELECT MIN(PESSOAS_ID)
    FROM PESSOAS 
    WHERE PESSOA_RG_IE = :v_group_ie
      AND (PESSOA_CPF_CNPJ IS NULL OR PESSOA_CPF_CNPJ = '')
    INTO :v_min_id;
    
    /* Busca os valores de CPF/CNPJ e RG/IE do registro mestre */
    SELECT PESSOA_CPF_CNPJ, PESSOA_RG_IE
    FROM PESSOAS
    WHERE PESSOAS_ID = :v_min_id
    INTO :v_master_cpf, :v_master_rg;
    
    /* Verifica, dentre os duplicados (IDs maiores que o mestre), se há indicador -1 nos tipos de pessoa */
    SELECT
      COALESCE(MAX(CASE WHEN PESSOA_CLIENTE = -1 THEN 1 ELSE 0 END), 0),
      COALESCE(MAX(CASE WHEN PESSOA_FORNECEDOR = -1 THEN 1 ELSE 0 END), 0),
      COALESCE(MAX(CASE WHEN PESSOA_FUNCIONARIO = -1 THEN 1 ELSE 0 END), 0),
      COALESCE(MAX(CASE WHEN FABRICANTE = -1 THEN 1 ELSE 0 END), 0)
    FROM PESSOAS
    WHERE PESSOA_RG_IE = :v_group_ie
      AND (PESSOA_CPF_CNPJ IS NULL OR PESSOA_CPF_CNPJ = '')
      AND PESSOAS_ID > :v_min_id
    INTO :v_flagCliente, :v_flagFornecedor, :v_flagFuncionario, :v_flagFabricante;
    
    /* Atualiza o registro mestre mesclando os tipos de pessoa */
    UPDATE PESSOAS
    SET 
      PESSOA_CLIENTE = CASE 
                         WHEN PESSOA_CLIENTE <> -1 AND :v_flagCliente = 1 THEN 1 
                         ELSE PESSOA_CLIENTE 
                       END,
      PESSOA_FORNECEDOR = CASE 
                            WHEN PESSOA_FORNECEDOR <> -1 AND :v_flagFornecedor = 1 THEN 1 
                            ELSE PESSOA_FORNECEDOR 
                          END,
      PESSOA_FUNCIONARIO = CASE 
                             WHEN PESSOA_FUNCIONARIO <> -1 AND :v_flagFuncionario = 1 THEN 1 
                             ELSE PESSOA_FUNCIONARIO 
                           END,
      FABRICANTE = CASE 
                     WHEN FABRICANTE <> -1 AND :v_flagFabricante = 1 THEN 1 
                     ELSE FABRICANTE 
                   END
    WHERE PESSOAS_ID = :v_min_id;
    
    /* Atualiza os duplicados com id maior: marca como inativos e trata os campos de CPF/CNPJ ou RG/IE:
    se o campo for igual ao do id mestre, remove o valor do campo; caso contrário, mantém esse valor */
    UPDATE PESSOAS 
    SET pessoa_inativo = 1,
        PESSOA_CPF_CNPJ = CASE 
                            WHEN PESSOA_CPF_CNPJ = :v_master_cpf THEN NULL 
                            ELSE PESSOA_CPF_CNPJ 
                          END,
        PESSOA_RG_IE = CASE 
                         WHEN PESSOA_RG_IE = :v_master_rg THEN NULL 
                         ELSE PESSOA_RG_IE 
                       END
    WHERE PESSOA_RG_IE = :v_group_ie
      AND (PESSOA_CPF_CNPJ IS NULL OR PESSOA_CPF_CNPJ = '')
      AND PESSOAS_ID > :v_min_id;
  END

  -------------------------------------------------------------------------------
  -- 2) Duplicados por CPF/CNPJ e RG/IE (quando ambos os campos são usados)
  -------------------------------------------------------------------------------
  FOR SELECT PESSOA_CPF_CNPJ, PESSOA_RG_IE
      FROM PESSOAS
      GROUP BY PESSOA_CPF_CNPJ, PESSOA_RG_IE
      HAVING COUNT(*) > 1
      INTO :v_group_cpf, :v_group_ie
  DO
  BEGIN
    /* Busca o ID mínimo do grupo – registro mestre */
    SELECT MIN(PESSOAS_ID)
    FROM PESSOAS
    WHERE PESSOA_CPF_CNPJ = :v_group_cpf
      AND PESSOA_RG_IE = :v_group_ie
    INTO :v_min_id;
    
    /* Busca os valores de identificação do registro mestre */
    SELECT PESSOA_CPF_CNPJ, PESSOA_RG_IE
    FROM PESSOAS
    WHERE PESSOAS_ID = :v_min_id
    INTO :v_master_cpf, :v_master_rg;
    
    /* Verifica os indicadores dos duplicados (IDs maiores) */
    SELECT
      COALESCE(MAX(CASE WHEN PESSOA_CLIENTE = -1 THEN 1 ELSE 0 END), 0),
      COALESCE(MAX(CASE WHEN PESSOA_FORNECEDOR = -1 THEN 1 ELSE 0 END), 0),
      COALESCE(MAX(CASE WHEN PESSOA_FUNCIONARIO = -1 THEN 1 ELSE 0 END), 0),
      COALESCE(MAX(CASE WHEN FABRICANTE = -1 THEN 1 ELSE 0 END), 0)
    FROM PESSOAS
    WHERE PESSOA_CPF_CNPJ = :v_group_cpf
      AND PESSOA_RG_IE = :v_group_ie
      AND PESSOAS_ID > :v_min_id
    INTO :v_flagCliente, :v_flagFornecedor, :v_flagFuncionario, :v_flagFabricante;
    
    /* Atualiza o registro mestre mesclando os indicadores */
    UPDATE PESSOAS
    SET 
      PESSOA_CLIENTE = CASE 
                         WHEN PESSOA_CLIENTE <> -1 AND :v_flagCliente = 1 THEN 1 
                         ELSE PESSOA_CLIENTE 
                       END,
      PESSOA_FORNECEDOR = CASE 
                            WHEN PESSOA_FORNECEDOR <> -1 AND :v_flagFornecedor = 1 THEN 1 
                            ELSE PESSOA_FORNECEDOR 
                          END,
      PESSOA_FUNCIONARIO = CASE 
                             WHEN PESSOA_FUNCIONARIO <> -1 AND :v_flagFuncionario = 1 THEN 1 
                             ELSE PESSOA_FUNCIONARIO 
                           END,
      FABRICANTE = CASE 
                     WHEN FABRICANTE <> -1 AND :v_flagFabricante = 1 THEN 1 
                     ELSE FABRICANTE 
                   END
    WHERE PESSOAS_ID = :v_min_id;
    
    /* Atualiza os duplicados: marca como inativos e trata individualmente os campos CPF/CNPJ e RG/IE */
    UPDATE PESSOAS 
    SET pessoa_inativo = 1,
        PESSOA_CPF_CNPJ = CASE 
                            WHEN PESSOA_CPF_CNPJ = :v_master_cpf THEN NULL 
                            ELSE PESSOA_CPF_CNPJ 
                          END,
        PESSOA_RG_IE = CASE 
                         WHEN PESSOA_RG_IE = :v_master_rg THEN NULL 
                         ELSE PESSOA_RG_IE 
                       END
    WHERE PESSOA_CPF_CNPJ = :v_group_cpf
      AND PESSOA_RG_IE = :v_group_ie
      AND PESSOAS_ID > :v_min_id;
  END

  ----------------------------------------------------------------------------------
  -- 3) Duplicados por CPF/CNPJ quando o campo de RG/IE é “ISENTO”, vazio ou nulo
  ----------------------------------------------------------------------------------
  FOR SELECT PE.PESSOA_CPF_CNPJ
      FROM PESSOAS PE
      WHERE (UPPER(PE.PESSOA_RG_IE) = 'ISENTO'
             OR PE.PESSOA_RG_IE = '' 
             OR PE.PESSOA_RG_IE IS NULL)
      GROUP BY PE.PESSOA_CPF_CNPJ
      HAVING COUNT(*) > 1
      INTO :v_group_cpf
  DO
  BEGIN
    /* Busca o ID menor do grupo – registro mestre */
    SELECT MIN(PESSOAS_ID)
    FROM PESSOAS
    WHERE PESSOA_CPF_CNPJ = :v_group_cpf
      AND (UPPER(PESSOA_RG_IE) = 'ISENTO'
           OR PESSOA_RG_IE = '' 
           OR PESSOA_RG_IE IS NULL)
    INTO :v_min_id;
    
    /* Busca os valores dos campos CPF/CNPJ e RG/IE do registro mestre */
    SELECT PESSOA_CPF_CNPJ, PESSOA_RG_IE
    FROM PESSOAS
    WHERE PESSOAS_ID = :v_min_id
    INTO :v_master_cpf, :v_master_rg;
    
    SELECT
      COALESCE(MAX(CASE WHEN PESSOA_CLIENTE = -1 THEN 1 ELSE 0 END), 0),
      COALESCE(MAX(CASE WHEN PESSOA_FORNECEDOR = -1 THEN 1 ELSE 0 END), 0),
      COALESCE(MAX(CASE WHEN PESSOA_FUNCIONARIO = -1 THEN 1 ELSE 0 END), 0),
      COALESCE(MAX(CASE WHEN FABRICANTE = -1 THEN 1 ELSE 0 END), 0)
    FROM PESSOAS
    WHERE PESSOA_CPF_CNPJ = :v_group_cpf
      AND (UPPER(PESSOA_RG_IE) = 'ISENTO'
           OR PESSOA_RG_IE = '' 
           OR PESSOA_RG_IE IS NULL)
      AND PESSOAS_ID > :v_min_id
    INTO :v_flagCliente, :v_flagFornecedor, :v_flagFuncionario, :v_flagFabricante;
    
    UPDATE PESSOAS
    SET 
      PESSOA_CLIENTE = CASE 
                         WHEN PESSOA_CLIENTE <> -1 AND :v_flagCliente = 1 THEN 1 
                         ELSE PESSOA_CLIENTE 
                       END,
      PESSOA_FORNECEDOR = CASE 
                            WHEN PESSOA_FORNECEDOR <> -1 AND :v_flagFornecedor = 1 THEN 1 
                            ELSE PESSOA_FORNECEDOR 
                          END,
      PESSOA_FUNCIONARIO = CASE 
                             WHEN PESSOA_FUNCIONARIO <> -1 AND :v_flagFuncionario = 1 THEN 1 
                             ELSE PESSOA_FUNCIONARIO 
                           END,
      FABRICANTE = CASE 
                     WHEN FABRICANTE <> -1 AND :v_flagFabricante = 1 THEN 1 
                     ELSE FABRICANTE 
                   END
    WHERE PESSOAS_ID = :v_min_id;
    
    UPDATE PESSOAS 
    SET pessoa_inativo = 1,
        PESSOA_CPF_CNPJ = CASE 
                            WHEN PESSOA_CPF_CNPJ = :v_master_cpf THEN NULL 
                            ELSE PESSOA_CPF_CNPJ 
                          END,
        PESSOA_RG_IE = CASE 
                         WHEN PESSOA_RG_IE = :v_master_rg THEN NULL 
                         ELSE PESSOA_RG_IE 
                       END
    WHERE PESSOA_CPF_CNPJ = :v_group_cpf
      AND (UPPER(PESSOA_RG_IE) = 'ISENTO'
           OR PESSOA_RG_IE = '' 
           OR PESSOA_RG_IE IS NULL)
      AND PESSOAS_ID > :v_min_id;
  END

END
