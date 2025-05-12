-- Query para gerar planilha com tributação de produtos Etrade
SELECT P.[Codigo] AS 'Código'
	  ,P.[Codigo_EAN] AS 'EAN'
      ,P.[Nome] AS 'Descrição'
      ,CIO.PisCofinsTipo AS 'CST PIS/COFINS'
  
  FROM [ETrade].[dbo].[Produto] P
  INNER JOIN [dbo].[ClasseImposto] CI ON P.ClasseImposto__Ide = CI.Ide
  LEFT JOIN [dbo].[ClasseImpostoOperacao] CIO ON CI.Ide = CIO.ClasseImposto__Ide
  LEFT JOIN [dbo].[ClasseImpostoOperacaoUf] CIOU ON CIO.Ide = CIOU.ClasseImpostoOperacao__Ide

  Where CIO.Operacao__Codigo = 500 AND CIOU.Uf = 'MG'
