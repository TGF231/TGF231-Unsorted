SELECT CONCAT(fc.Filial__Codigo, ' - ', f.Nome) AS 'Filtro FILIAL',
   f.CNPJ AS 'Filial CNPJ',
   @Data_Inicial#data AS 'Filtro DI',
   @Data_Final#data AS 'Filtro DF',
   @Filial#filial AS 'Filial_Ordem',
   CONCAT(c.Codigo, ' - ', c.Nome) AS 'Caixa',
   IIF(
      @$Caixa#caixa IS NOT NULL, CONCAT(c.Codigo, ' - ', c.Nome), NULL) AS 'Filtro de Caixa',
      IIF(
         @$Cliente#cliente IS NOT NULL, CONCAT(cf.Codigo, ' - ', cf.Nome), NULL) AS 'Filtro de Cliente',
         CONVERT(DATE, fc.Quitacao) AS 'Data de Quitação',
         IIF(fc.Pagar_Receber = 'P', 'Pag', 'Rec') AS Pagar_Receber,
         CONCAT(cf.Codigo, ' - ', cf.Nome) AS 'Cliente',
         CASE
            WHEN fc.Situacao = 'N' THEN 'Renegociado'
            ELSE 'Original'
         END AS 'Tipo_Origem',
         CASE
            WHEN fc.Sequencia IS NULL
            OR fc.Sequencia = 0 THEN ''
            ELSE fc.Sequencia
         END AS 'Seq',
         CASE
            WHEN fc.Tipo = 'P'
            AND fc.Tipo_Conta = 'D'
            AND fc.Tipo_Recebimento = 'D' THEN 'Dinheiro'
            WHEN fc.Tipo = 'C'
            AND fc.Tipo_Conta = 'O' THEN 'Cheque' -- Cartão
            WHEN fc.Tipo = 'T'
            AND fc.Tipo_Conta = 'O'
            AND adm.Tipo = 'C' THEN 'Crédito'
            WHEN fc.Tipo = 'T'
            AND fc.Tipo_Conta = 'O'
            AND adm.Tipo = 'D' THEN 'Débito' -- Parcelamento
            WHEN fc.Tipo = 'P'
            AND fc.Tipo_Conta = 'C' THEN 'Parcelamento'
            WHEN fc.Tipo = 'P'
            AND fc.Tipo_Conta = '' THEN 'Boleto'
            WHEN fc.Tipo = 'P'
            AND fc.Tipo_Conta = 'T' THEN 'Carnê' -- Conta
            WHEN fc.Tipo = 'P'
            AND fc.Tipo_Conta = 'C'
            AND fc.Tipo_Recebimento = 'I' THEN 'Conta'
            WHEN fc.Tipo = 'T'
            AND fc.Tipo_Recebimento = 'D' THEN 'Pix'
         END AS 'Recebimento',
         CONCAT(cb.Codigo, ' - ', cb.Nome) AS 'Conta',
         fc.Descricao AS Descricao,
         -- Valores financeiros
         fc.Valor AS 'Valor Original',
         fc.Desconto AS 'Desconto',
         (fc.Juros + fc.Multa) AS 'Juros/Multa',
         fc.Valor_Final AS 'Valor Final',
         -- Entradas/Saídas
         IIF(fc.Pagar_Receber = 'R', 'E', 'S') AS 'Entrada/Saída',
         fc.Tipo,
         fc.Tipo_Conta,
         fc.Tipo_Recebimento,
         -- Forma de pagamento
         CASE
            WHEN fc.Tipo = 'P'
            AND fc.Tipo_Conta = 'D'
            AND fc.Tipo_Recebimento = 'D' THEN 'Dinheiro'
            WHEN fc.Tipo = 'C'
            AND fc.Tipo_Conta = 'O' THEN 'Cheque'
            WHEN fc.Tipo = 'T'
            AND fc.Tipo_Conta = 'O'
            AND adm.Tipo = 'C' THEN 'Cartão de Crédito'
            WHEN fc.Tipo = 'T'
            AND fc.Tipo_Conta = 'O'
            AND adm.Tipo = 'D' THEN 'Cartão de Débito'
            WHEN fc.Tipo = 'P'
            AND fc.Tipo_Conta = 'C' THEN 'Parcelamento Carteira'
            WHEN fc.Tipo = 'P'
            AND fc.Tipo_Conta = '' THEN 'Parcelamento Boleto'
            WHEN fc.Tipo = 'P'
            AND fc.Tipo_Conta = 'T' THEN 'Parcelamento Carnê'
            WHEN fc.Tipo = 'P'
            AND fc.Tipo_Conta = 'C'
            AND fc.Tipo_Recebimento = 'I' THEN 'Conta Bancária'
            WHEN fc.Tipo = 'T'
            AND fc.Tipo_Recebimento = 'D' THEN 'Pix'
         END AS 'Forma de pagamento',
         cb.Nome AS 'Conta Bancaria'
         FROM Financeiro_Conta fc
            LEFT JOIN Financeiro_Caixa_Link fcLink ON fcLink.Ide_Filho = fc.Ide
            LEFT JOIN ContaBancariaMov cbMov ON cbMov.Ide = fcLink.Ide_Pai -- LEFT JOIN Movimento_Financeiro mf ON mf.Movimento__Ide = fc.Movimento__Ide
            -- LEFT JOIN FormaPagamento fp ON fp.Ide = mf.Forma_Pagamento__Ide
            INNER JOIN ContaBancaria cb ON cb.Ide = cbMov.ContaBancaria__Ide
            LEFT JOIN AdministradoraCartao adm ON fc.AdministradoraCartao__Ide = adm.Ide
            LEFT JOIN Funcionario fun ON fc.Vendedor__Ide = fun.Ide
            LEFT JOIN Cli_For cf ON fc.Cliente__Codigo = CF.Codigo
            LEFT JOIN CaixAS c ON c.Codigo = FC.Caixa__Codigo
            LEFT JOIN Filial f ON f.Codigo = FC.Filial__Codigo
         WHERE (
               fc.Filial__Codigo = @Filial#filial)
               AND (
                  CONVERT(DATE, fc.Data_Criacao) BETWEEN @Data_Inicial#data AND @Data_Final#data)
                  AND (
                     fc.Caixa__Codigo = @$Caixa#caixa OR @$Caixa#caixa IS NULL)
                     AND (
                        fc.Cli_For__Ide = @$Cliente#cliente OR @$Cliente#cliente IS NULL)
                        AND (fc.Situacao = 'Q')
                        ORDER BY fc.Data_Criacao DESC