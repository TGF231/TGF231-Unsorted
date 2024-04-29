begin
update
    produtos p
set
    ncm_id = :NCM_DESTINO,
    cest_id = CASE
        WHEN :CEST_DESTINO IS NOT NULL THEN :CEST_DESTINO
        ELSE cest_id
    END
where
    ncm_id = :NCM_ORIGEM
    or p.produto_nome LIKE '%' || :PRODUTO_NOME || '%';

end