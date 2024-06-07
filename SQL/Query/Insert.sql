CREATE OR ALTER PROCEDURE GERAR_NFCE_COMPL_ORCAMENTO (
    NUMERO_DOCUMENTO INTEIRO,
    OPERACOES_ID INTEIRO
)
AS
DECLARE variable CONT_OPERACOES integer;
DECLARE variable ORCAMENTO_DATA date;
DECLARE variable ORCAMENTO_HORA time;
DECLARE variable ORCAMENTO_VALIDADE date;
DECLARE variable CLIENTES_ID integer;
DECLARE variable VENDEDORES_ID integer;
DECLARE variable ORCAMENTO_DESCONTO numeric;
DECLARE variable ORCAMENTO_VALOR_DESCONTO numeric;
DECLARE variable ORCAMENTO_ACRESCIMO numeric;
DECLARE variable ORCAMENTO_VALOR_ACRESCIMO numeric;
DECLARE variable ORCAMENTO_VALOR_PRODUTOS numeric;
DECLARE variable ORCAMENTO_TOTAL numeric;
DECLARE variable ORCAMENTO_IMPOSTOS numeric;
DECLARE variable ORCAMENTO_VALOR_IMPOSTOS numeric;
DECLARE variable MODALIDADEFRETE_ID integer;
DECLARE variable TRANSPORTADORAS_ID integer;
DECLARE variable ORCAMENTO_PLACA_VEICULO varchar(10);
DECLARE variable ORCAMENTO_QUANTIDADE numeric;
DECLARE variable ORCAMENTO_ESPECIE varchar(60);
DECLARE variable ORCAMENTO_MARCA varchar(60);
DECLARE variable ORCAMENTO_UF varchar(2);
DECLARE variable ORCAMENTO_NUMERO varchar(60);
DECLARE variable ORCAMENTO_PESO_BRUTO numeric;
DECLARE variable ORCAMENTO_PESO_LIQUIDO numeric;
DECLARE variable ORCAMENTO_OBSERVACOES varchar(5000);
DECLARE variable ORCAMENTO_VALOR_BCICMS numeric;
DECLARE variable ORCAMENTO_VALOR_ICMS numeric;
DECLARE variable ORCAMENTO_VALOR_BCICMSST numeric;
DECLARE variable ORCAMENTO_VALOR_ICMSST numeric;
DECLARE variable ORCAMENTO_VALOR_CREDSN numeric;
DECLARE variable ORCAMENTO_VALOR_DESCONTOS numeric;
DECLARE variable ORCAMENTO_VALOR_FRETE numeric;
DECLARE variable ORCAMENTO_VALOR_SEGURO numeric;
DECLARE variable ORCAMENTO_VALOR_OUTRAS numeric;
DECLARE variable ORCAMENTO_VALOR_PIS numeric;
DECLARE variable ORCAMENTO_VALOR_PIS_RET numeric;
DECLARE variable ORCAMENTO_VALOR_COFINS numeric;
DECLARE variable ORCAMENTO_VALOR_COFINS_RET numeric;
DECLARE variable ORCAMENTO_VALOR_ISS numeric;
DECLARE variable ORCAMENTO_VALOR_IPI numeric;
DECLARE variable ORCAMENTO_TOTAL_DEVOLVIDO numeric;
DECLARE variable ORCAMENTO_TOTAL_SALDO numeric;
DECLARE variable ORCAMENTO_TOTAL_TRIB_FED numeric;
DECLARE variable ORCAMENTO_TOTAL_TRIBUTOS numeric;
DECLARE variable ORCAMENTO_TOTAL_TRIB_EST numeric;
DECLARE variable ORCAMENTO_TOTAL_TRIB_MUN numeric;
DECLARE variable ORCAMENTO_PERCENTUAL_TRIBUTOS numeric;
DECLARE variable VTFCPUFDEST numeric;
DECLARE variable VTICMSUFDEST numeric;
DECLARE variable VTICMSUFREMET numeric;
DECLARE variable MEIOSPAGAMENTOS_ID integer;
DECLARE variable TABELAS_PRECOS_ID integer;
DECLARE variable PLANOCONTAS_ID integer;
DECLARE variable CONTASCORRENTES_ID integer;
DECLARE variable CENTROCUSTOS_ID integer;
DECLARE variable ORCAMENTO_RNTC varchar(20);
DECLARE variable VFCPST numeric;
DECLARE variable VALOR_TOTAL_FCP_DIFAL numeric;
DECLARE variable VALOR_ORIGINAL_FATURA numeric;
DECLARE variable VALOR_LIQUIDO_FATURA numeric;
DECLARE variable STATUS_PESOS_LB_ALTERADOS smallint;
DECLARE variable STATUS_QUANTIDADE_ALTERADA smallint;
DECLARE variable RATEAR_VALOR_DESCONT_ACRESC smallint;
DECLARE variable RATEAR_VALOR_FRET_SEG_OUT smallint;
DECLARE variable IND_INTERMEDIADOR_MARKET integer;
DECLARE variable CNPJ_INTERMEDIADOR_TRANSACAO varchar(14);
DECLARE variable IDENTIFICADOR_INTERMEDIADOR varchar(60);
DECLARE variable BC_ICMS_MONO numeric;
DECLARE variable VL_ICMS_MONO numeric;
DECLARE variable BC_ICMS_QUANT_RETEN numeric;
DECLARE variable VL_ICMS_MONO_RETEN numeric;
DECLARE variable BC_ICMS_QUANT_RET numeric;
DECLARE variable VL_ICMS_MONO_RET numeric;

BEGIN
    SELECT
        COUNT(*)
    FROM
        OPERACOES P
    WHERE
        P.OPERACOES_ID = :OPERACOES_ID
    INTO
        :CONT_OPERACOES;

    IF (:CONT_OPERACOES < 1) THEN
        EXIT;

    FOR
        SELECT
            CURRENT_DATE,
            CURRENT_TIME,
            DATEADD(DAY, 30, CURRENT_DATE),
            S.CLIENTES_ID,
            S.VENDEDORES_ID,
            NULL,
            NULL,
            NULL,
            NULL,
            S.SAIDA_VALOR_PRODUTOS,
            S.SAIDA_TOTAL,
            NULL,
            NULL,
            S.MODALIDADEFRETE_ID,
            S.TRANSPORTADORAS_ID,
            S.SAIDA_PLACA_VEICULO,
            S.SAIDA_QUANTIDADE,
            S.SAIDA_ESPECIE,
            S.SAIDA_MARCA,
            S.SAIDA_UF,
            S.SAIDA_NUMERO,
            S.SAIDA_PESO_BRUTO,
            S.SAIDA_PESO_LIQUIDO,
            S.SAIDA_OBSERVACOES,
            S.SAIDA_VALOR_BCICMS,
            S.SAIDA_VALOR_ICMS,
            S.SAIDA_VALOR_BCICMSST,
            S.SAIDA_VALOR_ICMSST,
            S.SAIDA_VALOR_CREDSN,
            S.SAIDA_VALOR_DESCONTOS,
            S.SAIDA_VALOR_FRETE,
            S.SAIDA_VALOR_SEGURO,
            S.SAIDA_VALOR_OUTRAS,
            S.SAIDA_VALOR_PIS,
            S.SAIDA_VALOR_PIS_RET,
            S.SAIDA_VALOR_COFINS,
            S.SAIDA_VALOR_COFINS_RET,
            S.SAIDA_VALOR_ISS,
            S.SAIDA_VALOR_IPI,
            S.SAIDA_TOTAL_DEVOLVIDO,
            S.SAIDA_TOTAL_SALDO,
            S.SAIDA_TOTAL_TRIB_FED,
            S.SAIDA_TOTAL_TRIBUTOS,
            S.SAIDA_TOTAL_TRIB_EST,
            S.SAIDA_TOTAL_TRIB_MUN,
            S.SAIDA_PERCENTUAL_TRIBUTOS,
            S.VTFCPUFDEST,
            S.VTICMSUFDEST,
            S.VTICMSUFREMET,
            S.MEIOSPAGAMENTOS_ID,
            1,
            S.PLANOCONTAS_ID,
            S.CONTASCORRENTES_ID,
            S.CENTROCUSTOS_ID,
            S.SAIDA_RNTC,
            S.VFCPST,
            S.VALOR_TOTAL_FCP_DIFAL,
            S.VALOR_ORIGINAL_FATURA,
            S.VALOR_LIQUIDO_FATURA,
            S.STATUS_PESOS_LB_ALTERADOS,
            S.STATUS_QUANTIDADE_ALTERADA,
            S.RATEAR_VALOR_DESCONT_ACRESC,
            S.RATEAR_VALOR_FRET_SEG_OUT,
            S.IND_INTERMEDIADOR_MARKET,
            S.CNPJ_INTERMEDIADOR_TRANSACAO,
            S.IDENTIFICADOR_INTERMEDIADOR,
            S.BC_ICMS_MONO,
            S.VL_ICMS_MONO,
            S.BC_ICMS_QUANT_RETEN,
            S.VL_ICMS_MONO_RETEN,
            S.BC_ICMS_QUANT_RET,
            S.VL_ICMS_MONO_RET
        FROM
            SAIDAS S
        WHERE
            S.SAIDA_NOTA_FISCAL = :NUMERO_DOCUMENTO
        INTO
            :ORCAMENTO_DATA,
            :ORCAMENTO_HORA,
            :ORCAMENTO_VALIDADE,
            :CLIENTES_ID,
            :VENDEDORES_ID,
            :ORCAMENTO_VALOR_PRODUTOS,
            :ORCAMENTO_TOTAL,
            :MODALIDADEFRETE_ID,
            :TRANSPORTADORAS_ID,
            :ORCAMENTO_PLACA_VEICULO,
            :ORCAMENTO_QUANTIDADE,
            :ORCAMENTO_ESPECIE,
            :ORCAMENTO_MARCA,
            :ORCAMENTO_UF,
            :ORCAMENTO_NUMERO,
            :ORCAMENTO_PESO_BRUTO,
            :ORCAMENTO_PESO_LIQUIDO,
            :ORCAMENTO_OBSERVACOES,
            :ORCAMENTO_VALOR_BCICMS,
            :ORCAMENTO_VALOR_ICMS,
            :ORCAMENTO_VALOR_BCICMSST,
            :ORCAMENTO_VALOR_ICMSST,
            :ORCAMENTO_VALOR_CREDSN,
            :ORCAMENTO_VALOR_DESCONTOS,
            :ORCAMENTO_VALOR_FRETE,
            :ORCAMENTO_VALOR_SEGURO,
            :ORCAMENTO_VALOR_OUTRAS,
            :ORCAMENTO_VALOR_PIS,
            :ORCAMENTO_VALOR_PIS_RET,
            :ORCAMENTO_VALOR_COFINS,
            :ORCAMENTO_VALOR_COFINS_RET,
            :ORCAMENTO_VALOR_ISS,
            :ORCAMENTO_VALOR_IPI,
            :ORCAMENTO_TOTAL_DEVOLVIDO,
            :ORCAMENTO_TOTAL_SALDO,
            :ORCAMENTO_TOTAL_TRIB_FED,
            :ORCAMENTO_TOTAL_TRIBUTOS,
            :ORCAMENTO_TOTAL_TRIB_EST,
            :ORCAMENTO_TOTAL_TRIB_MUN,
            :ORCAMENTO_PERCENTUAL_TRIBUTOS,
            :VTFCPUFDEST,
            :VTICMSUFDEST,
            :VTICMSUFREMET,
            :MEIOSPAGAMENTOS_ID,
            :TABELAS_PRECOS_ID,
            :PLANOCONTAS_ID,
            :CONTASCORRENTES_ID,
            :CENTROCUSTOS_ID,
            :ORCAMENTO_RNTC,
            :VFCPST,
            :VALOR_TOTAL_FCP_DIFAL,
            :VALOR_ORIGINAL_FATURA,
            :VALOR_LIQUIDO_FATURA,
            :STATUS_PESOS_LB_ALTERADOS,
            :STATUS_QUANTIDADE_ALTERADA,
            :RATEAR_VALOR_DESCONT_ACRESC,
            :RATEAR_VALOR_FRET_SEG_OUT,
            :IND_INTERMEDIADOR_MARKET,
            :CNPJ_INTERMEDIADOR_TRANSACAO,
            :IDENTIFICADOR_INTERMEDIADOR,
            :BC_ICMS_MONO,
            :VL_ICMS_MONO,
            :BC_ICMS_QUANT_RETEN,
            :VL_ICMS_MONO_RETEN,
            :BC_ICMS_QUANT_RET,
            :VL_ICMS_MONO_RET
    DO
    BEGIN

        ORCAMENTO_VALOR_BCICMS = 0;
        ORCAMENTO_VALOR_ICMS = 0;
        ORCAMENTO_VALOR_BCICMSST = 0;
        ORCAMENTO_VALOR_ICMSST = 0;
        ORCAMENTO_VALOR_CREDSN = 0;
        ORCAMENTO_VALOR_DESCONTOS = 0;
        ORCAMENTO_VALOR_FRETE = 0;
        ORCAMENTO_VALOR_SEGURO = 0;
        ORCAMENTO_VALOR_OUTRAS = 0;
        ORCAMENTO_VALOR_PIS = 0;
        ORCAMENTO_VALOR_PIS_RET = 0;
        ORCAMENTO_VALOR_COFINS = 0;
        ORCAMENTO_VALOR_COFINS_RET = 0;
        ORCAMENTO_VALOR_ISS = 0;
        ORCAMENTO_VALOR_IPI = 0;
        ORCAMENTO_TOTAL_DEVOLVIDO = 0;
        ORCAMENTO_TOTAL_SALDO = 0;
        ORCAMENTO_TOTAL_TRIB_FED = 0;
        ORCAMENTO_TOTAL_TRIBUTOS = 0;
        ORCAMENTO_TOTAL_TRIB_EST = 0;
        ORCAMENTO_TOTAL_TRIB_MUN = 0;
        ORCAMENTO_PERCENTUAL_TRIBUTOS = 0;
        VTFCPUFDEST = 0;
        VTICMSUFDEST = 0;
        VTICMSUFREMET = 0;

        INSERT INTO ORCAMENTOS (
                OPERACOES_ID,
                ORCAMENTO_DATA,
                ORCAMENTO_HORA,
                ORCAMENTO_VALIDADE,
                CLIENTES_ID,
                VENDEDORES_ID,
                ORCAMENTO_DESCONTO,
                ORCAMENTO_VALOR_DESCONTO,
                ORCAMENTO_ACRESCIMO,
                ORCAMENTO_VALOR_ACRESCIMO,
                ORCAMENTO_VALOR_PRODUTOS,
                ORCAMENTO_TOTAL,
                ORCAMENTO_IMPOSTOS,
                ORCAMENTO_VALOR_IMPOSTOS,
                MODALIDADEFRETE_ID,
                TRANSPORTADORAS_ID,
                ORCAMENTO_PLACA_VEICULO,
                ORCAMENTO_QUANTIDADE,
                ORCAMENTO_ESPECIE,
                ORCAMENTO_MARCA,
                ORCAMENTO_UF,
                ORCAMENTO_NUMERO,
                ORCAMENTO_PESO_BRUTO,
                ORCAMENTO_PESO_LIQUIDO,
                ORCAMENTO_OBSERVACOES,
                ORCAMENTO_DATA_FATURAMENTO,
                ORCAMENTO_DOCUMENTO_FISCAL,
                MODIFICADO,
                ORCAMENTO_DATA_SINCRONIZACAO,
                PREVENDA_ID,
                ORCAMENTO_VALOR_BCICMS,
                ORCAMENTO_VALOR_ICMS,
                ORCAMENTO_VALOR_BCICMSST,
                ORCAMENTO_VALOR_ICMSST,
                ORCAMENTO_VALOR_CREDSN,
                ORCAMENTO_VALOR_DESCONTOS,
                ORCAMENTO_VALOR_FRETE,
                ORCAMENTO_VALOR_SEGURO,
                ORCAMENTO_VALOR_OUTRAS,
                ORCAMENTO_VALOR_PIS,
                ORCAMENTO_VALOR_PIS_RET,
                ORCAMENTO_VALOR_COFINS,
                ORCAMENTO_VALOR_COFINS_RET,
                ORCAMENTO_VALOR_ISS,
                ORCAMENTO_VALOR_IPI,
                ORCAMENTO_TOTAL_DEVOLVIDO,
                ORCAMENTO_TOTAL_SALDO,
                ORCAMENTO_TOTAL_TRIB_FED,
                ORCAMENTO_TOTAL_TRIBUTOS,
                ORCAMENTO_TOTAL_TRIB_EST,
                ORCAMENTO_TOTAL_TRIB_MUN,
                ORCAMENTO_PERCENTUAL_TRIBUTOS,
                VTFCPUFDEST,
                VTICMSUFDEST,
                VTICMSUFREMET,
                ORCAMENTO_NOTA_FISCAL_MODELO,
                MEIOSPAGAMENTOS_ID,
                TABELAS_PRECOS_ID,
                ORCAMENTO_ESTADOS_ID,
                ORCAMENTO_UF_EMBARQUE,
                ORCAMENTO_LOCAL_EMBARQUE,
                ORCAMENTO_LOCAL_DESPACHO,
                ORCAMENTO_IND_PRESENCA,
                ORCAMENTO_IND_FINAL,
                PLANOCONTAS_ID,
                CONTASCORRENTES_ID,
                CENTROCUSTOS_ID,
                ORCAMENTO_RNTC,
                VFCPST,
                VFCPSTRET,
                VALOR_TOTAL_FCP_DIFAL,
                VALOR_ORIGINAL_FATURA,
                VALOR_LIQUIDO_FATURA,
                STATUS_PESOS_LB_ALTERADOS,
                STATUS_QUANTIDADE_ALTERADA,
                RATEAR_VALOR_DESCONT_ACRESC,
                RATEAR_VALOR_FRET_SEG_OUT,
                IND_INTERMEDIADOR_MARKET,
                CNPJ_INTERMEDIADOR_TRANSACAO,
                IDENTIFICADOR_INTERMEDIADOR,
                CODIGO_EXTERNO,
                ORCAMENTO_PREVISAO,
                BC_ICMS_MONO,
                VL_ICMS_MONO,
                BC_ICMS_QUANT_RETEN,
                VL_ICMS_MONO_RETEN,
                BC_ICMS_QUANT_RET,
                VL_ICMS_MONO_RET
            )
        VALUES (
                :OPERACOES_ID,
                :ORCAMENTO_DATA,
                :ORCAMENTO_HORA,
                :ORCAMENTO_VALIDADE,
                :CLIENTES_ID,
                :VENDEDORES_ID,
                :ORCAMENTO_DESCONTO,
                :ORCAMENTO_VALOR_DESCONTO,
                :ORCAMENTO_ACRESCIMO,
                :ORCAMENTO_VALOR_ACRESCIMO,
                :ORCAMENTO_VALOR_PRODUTOS,
                :ORCAMENTO_TOTAL,
                :ORCAMENTO_IMPOSTOS,
                :ORCAMENTO_VALOR_IMPOSTOS,
                :MODALIDADEFRETE_ID,
                :TRANSPORTADORAS_ID,
                :ORCAMENTO_PLACA_VEICULO,
                :ORCAMENTO_QUANTIDADE,
                :ORCAMENTO_ESPECIE,
                :ORCAMENTO_MARCA,
                :ORCAMENTO_UF,
                :ORCAMENTO_NUMERO,
                :ORCAMENTO_PESO_BRUTO,
                :ORCAMENTO_PESO_LIQUIDO,
                :ORCAMENTO_OBSERVACOES,
                :,
                NULL,
                'CURRENT_DATE AND CURRENT_TIME',
                NULL,
                NULL,
                :ORCAMENTO_VALOR_BCICMS,
                :ORCAMENTO_VALOR_ICMS,
                :ORCAMENTO_VALOR_BCICMSST,
                :ORCAMENTO_VALOR_ICMSST,
                :ORCAMENTO_VALOR_CREDSN,
                :ORCAMENTO_VALOR_DESCONTOS,
                :ORCAMENTO_VALOR_FRETE,
                :ORCAMENTO_VALOR_SEGURO,
                :ORCAMENTO_VALOR_OUTRAS,
                :ORCAMENTO_VALOR_PIS,
                :ORCAMENTO_VALOR_PIS_RET,
                :ORCAMENTO_VALOR_COFINS,
                :ORCAMENTO_VALOR_COFINS_RET,
                :ORCAMENTO_VALOR_ISS,
                :ORCAMENTO_VALOR_IPI,
                :ORCAMENTO_TOTAL_DEVOLVIDO,
                :ORCAMENTO_TOTAL_SALDO,
                :ORCAMENTO_TOTAL_TRIB_FED,
                :ORCAMENTO_TOTAL_TRIBUTOS,
                :ORCAMENTO_TOTAL_TRIB_EST,
                :ORCAMENTO_TOTAL_TRIB_MUN,
                :ORCAMENTO_PERCENTUAL_TRIBUTOS,
                :VTFCPUFDEST,
                :VTICMSUFDEST,
                :VTICMSUFREMET,
                NULL,
                :MEIOSPAGAMENTOS_ID,
                :TABELAS_PRECOS_ID,
                NULL,
                NULL,
                NULL,
                NULL,
                :PLANOCONTAS_ID,
                :CONTASCORRENTES_ID,
                :CENTROCUSTOS_ID,
                :ORCAMENTO_RNTC,
                :VFCPST,
                NULL,
                :VALOR_TOTAL_FCP_DIFAL,
                :VALOR_ORIGINAL_FATURA,
                :VALOR_LIQUIDO_FATURA,
                :STATUS_PESOS_LB_ALTERADOS,
                :STATUS_QUANTIDADE_ALTERADA,
                :RATEAR_VALOR_DESCONT_ACRESC,
                :RATEAR_VALOR_FRET_SEG_OUT,
                :IND_INTERMEDIADOR_MARKET,
                :CNPJ_INTERMEDIADOR_TRANSACAO,
                :IDENTIFICADOR_INTERMEDIADOR,
                NULL,
                NULL,
                NULL,
                NULL,
                :BC_ICMS_MONO,
                :VL_ICMS_MONO,
                :BC_ICMS_QUANT_RETEN,
                :VL_ICMS_MONO_RETEN,
                :BC_ICMS_QUANT_RET,
                :VL_ICMS_MONO_RET
            );
    END
END