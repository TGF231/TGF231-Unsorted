# Corretor de Entrada/Saída ETRADE — Relatório & Correção Fiscal

Aplicação desktop (Python + Tkinter) que reproduz **todas as funções** do
script `CORRIGE_ENTRADA_COMPLETO.sql`, com:

- Gerenciador de conexão com o SQL Server (perfis salvos, Windows ou SQL
  Server Authentication, teste de conexão);
- Tela de configuração com todos os filtros e ações do script original,
  organizados por seção (Geral, Nota Cabeçalho, Nota Produto, CFOP, ICMS,
  PIS, COFINS);
- Modo **Relatório**: executa o SELECT e mostra os resultados em uma grade,
  com exportação para CSV/Excel;
- Modo **Correção**: executa os mesmos UPDATEs do script, com camadas de
  segurança extras (pré-visualização obrigatória, confirmação explícita,
  transação com rollback automático em erro, log detalhado).

---

## 1. Instalação

1. Instale o Python 3.10+ (Windows, Linux ou macOS).
2. Instale o **driver ODBC do SQL Server** no sistema operacional:
   - Windows: [ODBC Driver 17/18 for SQL Server](https://learn.microsoft.com/sql/connect/odbc/download-odbc-driver-for-sql-server)
   - Linux: pacotes `msodbcsql17`/`msodbcsql18` da Microsoft.
3. Instale as dependências Python:

   ```bash
   pip install -r requirements.txt
   ```

   No mínimo é necessário `pyodbc`. `cryptography` e `openpyxl` são
   opcionais (veja abaixo o que cada um habilita).

4. Execute:

   ```bash
   python main.py
   ```

> Observação: o Tkinter já vem incluído na instalação padrão do Python no
> Windows e macOS. Em algumas distribuições Linux pode ser necessário
> instalar separadamente, ex.: `sudo apt install python3-tk`.

---

## 2. Estrutura dos arquivos

```
sql_corrector/
├── main.py                    # ponto de entrada
├── config.py                  # espelha as variáveis @VAR do script original
├── query_builder.py           # monta as queries parametrizadas (sem concatenação de string)
├── db_connection.py           # gerenciador de conexão + perfis + criptografia de senha
├── requirements.txt
├── README.md
└── gui/
    ├── app.py                 # janela principal (abas)
    ├── connection_frame.py    # aba "Conexão"
    ├── config_frame.py        # aba "Configuração"
    ├── report_frame.py        # aba "Relatório"
    ├── correction_frame.py    # aba "Correção"
    └── threading_utils.py     # roda consultas em background sem travar a UI
```

---

## 3. Como usar

1. **Aba "1. Conexão"**: preencha servidor, porta, banco (padrão `ETRADE`,
   igual ao `USE ETRADE;` do script), escolha o tipo de autenticação e
   clique em **Testar conexão**. Se quiser reutilizar depois, dê um nome ao
   perfil e clique em **Salvar perfil**. Depois clique em **Conectar**.

2. **Aba "2. Configuração"**: preencha as datas, a filial e os filtros que
   quiser usar — exatamente os mesmos campos do topo do script SQL, com os
   mesmos comentários explicativos. Marque os campos `[AÇÃO]` apenas se for
   usar o modo Correção.

3. **Aba "3. Relatório"**: clique em **Gerar relatório** para rodar a
   consulta SELECT (somente leitura) com os filtros definidos. É possível
   ver o SQL gerado antes de rodar, e exportar o resultado em CSV ou Excel.

4. **Aba "4. Correção"**: aqui ficam os comandos UPDATE.
   - Primeiro clique em **Pré-visualizar** para ver quantos itens/notas
     seriam afetados.
   - Revise o resumo das ações habilitadas.
   - Clique em **Executar correção...**, leia o resumo na janela de
     confirmação e digite `CONFIRMAR` para liberar o botão de execução.
   - Acompanhe o log: cada comando mostra quantas linhas foram afetadas;
     ao final, é feito `COMMIT` (ou `ROLLBACK` automático em caso de erro).

---

## 4. Avisos importantes sobre o script original

Ao traduzir o script linha a linha para SQL parametrizado, encontrei dois
pontos do script original que valem atenção:

1. **Filtro de Filial não é aplicado nos UPDATEs de correção.**
   No script, `@FILTRO_FILIAL` só aparece no `WHERE` do **relatório**
   (`SELECT`). Nenhum dos comandos `UPDATE` do modo `'C'` filtra por filial.
   Ou seja, rodando o script original em modo correção, ele pode alterar
   registros de **todas as filiais** que casarem com os outros filtros, não
   só da filial configurada.
   → Nesta aplicação, adicionei a opção **"Filtrar também por Filial nos
   UPDATEs de correção"** (aba Configuração → seção "Segurança da
   correção"), **ativada por padrão** para evitar esse risco. Você pode
   desativá-la se quiser reproduzir o comportamento exato do script
   original.

2. **Filtro de "Modelo do documento" nunca é realmente usado.**
   As variáveis `@USAR_FILTRO_MODELO` e `@FILTRO_MODELO` são declaradas e
   preenchidas no topo do script, mas não aparecem em nenhuma cláusula
   `WHERE` — ou seja, esse filtro está configurado mas não tem efeito
   nenhum no script original.
   → Mantive esse comportamento por padrão (o campo existe na tela, mas não
   filtra nada, igual ao original). Se quiser que o filtro realmente
   funcione (comparando com `COALESCE(mn.Modelo, m.Nota_Entrada_Modelo)`),
   marque a opção **"Aplicar este filtro de fato"** ao lado do campo.

Nenhuma outra alteração de lógica de negócio foi feita: todas as condições
de filtro, todas as ações de correção (corrigir CFOP, corrigir CST de
ICMS/PIS/COFINS, zerar ICMS normal/ST, zerar PIS/COFINS) e o recálculo de
totais do cabeçalho seguem exatamente as mesmas regras do script `.sql`
original — apenas reescritas com parâmetros (`?`) em vez de variáveis
`@VAR` concatenadas, o que é mais seguro e equivalente em resultado.

---

## 5. Segurança adicionada (não existia no script original)

O script T-SQL original não tinha nenhum tratamento de erro: se um dos
`UPDATE` falhasse no meio da execução, a transação podia ficar aberta sem
`COMMIT` nem `ROLLBACK`. Esta aplicação:

- Exige uma **pré-visualização** (contagem de registros) com a configuração
  atual antes de liberar o botão de execução;
- Exige digitar a palavra `CONFIRMAR` numa janela de confirmação, mostrando
  exatamente quais ações serão executadas;
- Executa todos os comandos da correção dentro de **uma única transação**
  e faz `ROLLBACK` automático se qualquer comando falhar — nenhuma
  alteração parcial é salva;
- Mostra um **log linha a linha** de quantos registros cada comando
  afetou, para auditoria.

---

## 6. Senha de conexão

Se você usar autenticação SQL Server e salvar o perfil, a senha é
criptografada com a biblioteca `cryptography` (Fernet) e guardada em
`~/.sql_corrector/connections.json`, com a chave de criptografia em
`~/.sql_corrector/secret.key`. Se o pacote `cryptography` não estiver
instalado, a aplicação cai para uma ofuscação simples em base64 (avisado
no próprio código como **não segura**). Para máxima segurança, prefira
autenticação Windows ou simplesmente não salve a senha (deixe o campo de
nome de perfil e clique em Testar/Conectar sem salvar).
