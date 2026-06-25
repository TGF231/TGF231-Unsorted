# Migrador de Pessoas

Aplicação desktop (PyQt6) para unificar arquivos de origem (CLIENTES, FORNECEDORES,
etc.) na estrutura única **PESSOAS** (29 colunas), com mapeamento de colunas,
transformações de dados, fila de revisão humana e persistência de layouts em SQLite.

## Estrutura de pastas

```
migrador_pessoas/
├── run.py                  # entry point da UI (python run.py)
├── migrar_cli.py           # migração de 1 fonte (pessoas), sem interface
├── unificar_cli.py         # migra CLIENTES+FORNECEDORES, deduplica, atribui IDs
├── migrar_estoque_cli.py   # migra Estoque.xlsx para o ESTOQUE_TEMPLATE.xlsx
├── requirements.txt
├── README.md
├── tests/
│   └── test_core.py        # testes de fumaça do núcleo (não exigem PyQt6)
└── migrador/
    ├── config.py           # esquema PESSOAS + layouts padrão das fontes
    ├── config_estoque.py   # esquema do TEMPLATE_ESTOQUE + layout de estoque
    ├── io/
    │   ├── loaders.py      # leitura robusta (encoding/delimitador, tudo string)
    │   └── writer.py       # exporta xlsx
    ├── profiling/
    │   └── profiler.py     # estatística por coluna + sugestão de mapeamento
    ├── transforms/         # Strategy pattern + registry
    │   ├── base.py         # Transform, TransformResult, REGISTRY, register
    │   ├── address.py      # classificador/parser de endereço (o miolo)
    │   ├── documents.py    # CPF/CNPJ/produtor rural com dígito verificador
    │   ├── dates.py        # normalização de datas + sanidade de ano
    │   └── text.py         # CEP, telefone, num_end, upper, e-mail, bloqueado
    ├── mapping/
    │   └── model.py        # MappingRule, Layout
    ├── pipeline/
    │   ├── runner.py       # aplica layout -> destino + log + fila de revisão
    │   ├── identity.py     # atribuição de IDs (manter/novos, reservados, memória)
    │   ├── dedup.py        # deduplicação (nome/CPF/CNPJ/IE/RG) + merge de cadastro
    │   └── merge.py        # append de fontes no destino (sequencial + dedup CF)
    ├── persistence/
    │   └── repo.py         # SQLite: layouts + transform_log + último ID
    └── ui/
        ├── main_window.py  # fluxo + controles de ID, dedup e append
        ├── mapping_view.py # tabela editável de regras
        ├── preview_view.py # QTableView virtualizado (arquivo inteiro, sem peso)
        ├── pandas_model.py # modelo com fetchMore (carrega em blocos ao rolar)
        ├── review_view.py  # itens needs_review, valor final editável
        └── workers.py      # QThread (não congela a UI em arquivos grandes)
```

## Migrador de estoque

Transforma a planilha de estoque (export DBF, aba `ESTOQUE_DBF`) no
`ESTOQUE_TEMPLATE.xlsx` (aba `TEMPLATE_ESTOQUE`, 41 colunas), preservando as abas
auxiliares e gerando a tabela de **MARCAS** (com SQL na coluna RESULTADO) a partir
dos nomes de marca distintos. Atribui `ID` sequencial e resolve `COD_MARCA`.

```bash
python migrar_estoque_cli.py Estoque.xlsx ESTOQUE_TEMPLATE.xlsx ESTOQUE_SAIDA.xlsx
```

Campos de identificação, preços, estoque e unidade têm mapeamento de alta confiança.
Os campos **fiscais** (marcados com `# (?)` em `config_estoque.py`) são o melhor palpite
por nome e devem ser revisados — vários campos de crédito/natureza de receita estão
vazios na origem e podem vir de outra coluna no seu ERP.

## Campos de domínio (conforme o sistema de destino)

- **TIPOPESSOA:** `F` física · `J` jurídica · `P` produtor rural.
- **TIPO_CADASTRO:** flags combináveis, primeira = principal. `C`liente, `F`ornecedor,
  `T`ransportadora, f`U`ncionário, `V`endedor, técnic`O`. Ex.: `CF`, `CFT`. A
  deduplicação combina as flags automaticamente ao mesclar registros.
- **TIPO_IE:** `1` contribuinte ICMS · `2` isento · `9` não contribuinte.
- **TIPO_CONSUMIDOR:** `0` normal · `1` consumidor final.
- **BLOQUEADO:** `S`/`N` (a origem traz `False`/vazio; convertido automaticamente).

## IDs (CODIGO)

- IDs **1 e 2** são reservados do sistema e nunca são atribuídos.
- Origem com ID 1/2: se for **consumidor final**, é ignorado; senão vai para o fim
  com novo ID.
- **Modo "Manter ID":** preserva o CODIGO de origem; reservados e colisões vão ao fim.
- **Modo "Novos IDs":** renumera tudo a partir de 3.
- **"Continuar numeração":** retoma do último ID salvo (persistido no SQLite) para
  encadear vários arquivos sem repetir IDs.

## Append de fontes no mesmo destino

Fluxo incremental na interface: importe CLIENTES com o layout de clientes e clique
**"➕ Adicionar ao destino"** — eles viram o destino (deduplicados e numerados).
Depois importe FORNECEDORES com o layout de fornecedores e clique de novo em
"Adicionar ao destino": eles recebem **IDs sequenciais continuando do último código
dos clientes**, o conjunto inteiro é deduplicado e quem existe nas duas fontes vira
**CF** (Cliente+Fornecedor). O preview mostra o destino acumulado completo, sem
buracos na numeração. "Limpar destino" zera o acumulador.

## Preview de arquivos grandes

A aba *Preview* usa um `QTableView` com modelo virtualizado: só as linhas visíveis
são desenhadas e o restante é carregado em blocos (200 por vez) conforme a rolagem.
Mostra o destino inteiro — milhares de linhas — sem travar.

## Deduplicação

Compara nome, CPF, CNPJ, INSCRICAO (IE) e IDENTIDADE (RG) normalizados. Usa
union-find (duplicidade transitiva), elege o registro mais completo como
sobrevivente, preenche campos vazios a partir dos demais e combina TIPO_CADASTRO.
Marque "Dedup sem comparar nome" para um critério mais conservador (evita juntar
homônimos).

## Instalação

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Uso

**Interface gráfica:**
```bash
python run.py
```
Fluxo: *Abrir arquivo* → escolher/editar *Layout* → *Migrar (preview)* → aba
*Revisão* (corrige os itens marcados) → *Exportar xlsx*.

**Linha de comando (validação rápida / lotes):**
```bash
python migrar_cli.py CLIENTES.CSV "CLIENTES -> PESSOAS" PESSOAS_CLIENTES.xlsx
python migrar_cli.py FORNECEDORES.CSV "FORNECEDORES -> PESSOAS" PESSOAS_FORNEC.xlsx

# unificação completa: migra as duas fontes, deduplica e atribui IDs
python unificar_cli.py CLIENTES.CSV FORNECEDORES.CSV PESSOAS.xlsx --ids novos
python unificar_cli.py CLIENTES.CSV FORNECEDORES.CSV PESSOAS.xlsx --ids manter --continuar
```

**Testes:**
```bash
PYTHONPATH=. python tests/test_core.py
```

## Decisões de design embutidas (e o que ainda é seu para decidir)

- **Endereço:** classifica em urbano / rural_rodovia / ambíguo *antes* de separar.
  A vírgula decimal de `KM 40,5` é protegida; a parte após vírgula em
  `RUA LAJEDAO,POSTO DA MATA` vira `localidade_extra` (revisão), **não** complemento.
- **NUM_END:** `"0"`, `"9999"` e vazio viram branco — o sistema não inventa número.
- **Rastreabilidade:** cada célula transformada gera uma linha em `transform_log`
  (valor bruto → valor final, transform, motivo). Reprocessar substitui "desfazer".
- **Revisão humana:** só itens com baixa confiança entram na fila — é onde você agrega valor.

Pontos em aberto para você definir: dedup entre CLIENTES×FORNECEDORES por documento;
tratamento de datas implausíveis; e se aprova endereços ambíguos em lote por tipo.

## Como adicionar uma nova transformação

Crie uma classe em `migrador/transforms/` herdando de `Transform`, com `id`, `label`
e `apply()`, e decore com `@register`. Ela aparece automaticamente nos menus da UI.
