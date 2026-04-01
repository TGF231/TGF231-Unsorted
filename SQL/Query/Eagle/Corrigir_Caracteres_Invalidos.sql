UPDATE
    produtos
SET
    produto_nome = SUBSTRING(
        produto_nome
        FROM
            1 FOR POSITION('<' IN produto_nome) - 1
    ) || ' ' || SUBSTRING(
        produto_nome
        FROM
            POSITION('<' IN produto_nome) + 1
    )
WHERE
    produto_nome LIKE '%<%';