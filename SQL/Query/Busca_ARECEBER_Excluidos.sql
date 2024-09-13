SELECT 
    ar.ARECEBER_ID,
    ar.SAIDAS_ID,
    ar.ARECEBER_EMISSAO,
    ar.ARECEBER_VENCIMENTO,
    ar.CLIENTES_ID,
    p.pessoa_nome1,
    ar.ARECEBER_VALOR,
    ar.ARECEBER_SALDO,
    ar.ARECEBER_OBSERVACAO,
    ar.QTDE_PARCELAS,
    ar.Renegociado,
    ar.MODIFICADO
FROM 
    areceber ar
JOIN 
    pessoas p ON ar.CLIENTES_ID = p.PESSOAS_ID
WHERE 
    ar.deletado = 1;