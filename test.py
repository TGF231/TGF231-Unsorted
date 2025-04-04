import fdb

def obter_produtos_id(caminho_db, usuario, senha):
    """Obtém a lista ordenada de produtos_id do banco especificado."""
    conexao = fdb.connect(dsn=caminho_db, user=usuario, password=senha)
    cursor = conexao.cursor()
    cursor.execute("SELECT produtos_id FROM produtos ORDER BY produtos_id")
    produtos_ids = [row[0] for row in cursor.fetchall()]
    conexao.close()
    return produtos_ids

def atualizar_produtos_id(caminho_db, usuario, senha, produtos_ids):
    """Atualiza os produtos_id da tabela produtos no banco especificado na mesma ordem, evitando violação de chave primária."""
    conexao = fdb.connect(dsn=caminho_db, user=usuario, password=senha)
    cursor = conexao.cursor()
    
    cursor.execute("SELECT produtos_id FROM produtos ORDER BY produtos_id")
    produtos_novo = [row[0] for row in cursor.fetchall()]

    if len(produtos_ids) != len(produtos_novo):
        print("Erro: A quantidade de produtos não é a mesma nos dois bancos.")
        return

    # Passo 1: Atualizar para valores temporários para evitar conflitos
    temp_ids = [-i for i in range(1, len(produtos_novo) + 1)]
    for temp_id, antigo_id in zip(temp_ids, produtos_novo):
        cursor.execute("UPDATE produtos SET produtos_id = ? WHERE produtos_id = ?", (temp_id, antigo_id))
    
    conexao.commit()

    # Passo 2: Atualizar para os novos produtos_id corretos
    for novo_id, temp_id in zip(produtos_ids, temp_ids):
        cursor.execute("UPDATE produtos SET produtos_id = ? WHERE produtos_id = ?", (novo_id, temp_id))

    conexao.commit()
    conexao.close()

def main():
    banco_eletro = 'localhost:ELETRO'
    banco_novo = 'localhost:NOVO'
    usuario = 'SYSDBA'
    senha = 'masterkey'
    
    produtos_ids = obter_produtos_id(banco_eletro, usuario, senha)
    atualizar_produtos_id(banco_novo, usuario, senha, produtos_ids)
    print("Atualização concluída com sucesso!")

if __name__ == "__main__":
    main()
