SELECT

    fi.codigo AS 'Filial',
    fi.nome AS 'FNome',
    fi.cnpj,
    m.sequencia,
    m.data,
    f.Nome AS 'Funcionario',
    Cli_For__Codigo,
    cf.Nome AS 'Cliente',
    cf.CNPJ,
    p.Codigo AS 'PCod',
    p.Nome AS 'Produto',
    mf.Tipo AS 'CondPag',
    mp.Qtde,
    uni.Codigo AS 'Unidade',
    p.Custo1 AS 'Custo',
    mp.Valor_Unit,
    mp.Desc_Valor,
    m.Total_Final,
    mnf.numero_nota

FROM
    Movimento_Produto mp
    LEFT JOIN Movimento m ON m.Ide = mp.Movimento__Ide
    LEFT JOIN movimento_financeiro mf ON mf.Movimento__Ide = m.Ide
    LEFT JOIN Cli_For cf ON cf.Codigo = m.Cli_For__Codigo
    LEFT JOIN Funcionario f ON f.Codigo = m.Vendedor__Codigo
    LEFT JOIN filial fi ON fi.codigo = m.filial__codigo
    LEFT JOIN Produto p ON p.Codigo = mp.Produto__Codigo
    LEFT JOIN UnidadeMedida uni ON uni.Ide = p.Unidade_Venda__Ide
    LEFT JOIN movimento_Nfe mnf ON mnf.movimento__ide = m.ide

WHERE
    m.Efetivado = '1'

    AND
    m.Desefetivado = '0'

    AND
    m.Operacao__Codigo = 520

    AND
    (m.filial__codigo = @$Filial#filial OR @$Filial#filial IS null)

    AND
    (m.data BETWEEN @$Data_Inicial#data AND @$Data_Final#data
    OR
    (@$Data_Inicial#data IS NULL OR @$Data_Final#data IS null))

    AND
    (cf.Codigo like @$Cliente#cliente OR (@$Cliente#cliente IS null))