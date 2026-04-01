USE ETrade;
GO

UPDATE mp
SET mp.CFOP = (
    SELECT CIO.Cfop__Codigo
    FROM Produto P
    INNER JOIN ClasseImposto CI
        ON P.ClasseImposto__Ide = CI.Ide
    INNER JOIN ClasseImpostoOperacao CIO
        ON CI.Ide = CIO.ClasseImposto__Ide
	INNER JOIN ClasseImpostoOperacaoUf CIOU
		ON CIO.Ide = CIOU.ClasseImpostoOperacao__Ide
    WHERE P.Ide = mp.Produto__Ide
      AND CIOU.UF = 'MG' AND CIO.Operacao__Codigo = 500
)
FROM Movimento_Produto mp
INNER JOIN Movimento_NFe mn
    ON mn.Movimento__Ide = mp.Movimento__Ide
WHERE mn.XML_Autorizacao = ''
  AND mn.Modelo = 65
  AND mn.Data_Emissao > '2026-02-28';