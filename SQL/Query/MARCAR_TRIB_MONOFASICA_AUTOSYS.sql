--ESTOQUE AGRUPADO POR PRIMEIRA PALAVRA DE PRODUTO

SELECT MIN(produtos.produtos_id) AS produto_id,
    -- Gets a product ID from the group
    SUBSTRING(
        produtos.produto_nome
        FROM 1 FOR POSITION (' ' IN produtos.produto_nome) - 1
    ) AS first_word,
    -- Extracts the first word of the product name
    SUM (produtos.produto_estoque_disponivel) AS total_estoque
FROM produtos
GROUP BY SUBSTRING (
        produtos.produto_nome
        FROM 1 FOR POSITION (' ' IN produtos.produto_nome) - 1
    );