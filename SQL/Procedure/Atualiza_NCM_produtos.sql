create
or alter procedure ATUALIZA_NCM (
    NCM_ORIGEM integer,
    NCM_DESTINO integer,
    CEST_DESTINO integer,
    PRODUTO_NOME varchar(60)
) as begin
update produtos p
set ncm_id = CASE
        WHEN :NCM_DESTINO IS NOT NULL THEN :NCM_DESTINO
        ELSE ncm_id
    end,
    cest_id = CASE
        WHEN :CEST_DESTINO IS NOT NULL THEN :CEST_DESTINO
        ELSE cest_id
    END
where ncm_id = :NCM_ORIGEM
    or p.produto_nome LIKE '%' || :PRODUTO_NOME || '%';
end