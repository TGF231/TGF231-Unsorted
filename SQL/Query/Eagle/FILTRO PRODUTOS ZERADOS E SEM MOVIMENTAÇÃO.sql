SELECT p.produtos_id, p.produto_nome, p.produto_estoque_disponivel
FROM produtos p
WHERE p.produto_estoque_disponivel = 0
  AND EXISTS (
    SELECT 1
    FROM kardex k1
    WHERE k1.produtos_id = p.produtos_id
      AND k1.kardex_novo_estoque = 0
      AND k1.kardex_data_hora < '04.06.2024'
  )
  AND NOT EXISTS (
    SELECT 1
    FROM kardex k2
    WHERE k2.produtos_id = p.produtos_id
      AND k2.kardex_data_hora >= '04.06.2024'                    
  )