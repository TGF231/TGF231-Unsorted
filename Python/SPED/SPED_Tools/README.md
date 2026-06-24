# SPED MVP — EFD ICMS/IPI e EFD Contribuições

Protótipo funcional (MVP) em **Python + PyQt6** para carregar, inspecionar,
editar layouts, executar procedimentos e recalcular valores de arquivos
**SPED** (EFD ICMS/IPI e EFD Contribuições).

> **Terminologia importante.** O que distingue os *arquivos* é o **tipo de
> SPED**: `EFD ICMS/IPI` ou `EFD Contribuições` (internamente `sped_type =
> 'icms_ipi' | 'contribuicoes'`). Já **55 e 65 são o MODELO DO DOCUMENTO**
> fiscal (`COD_MOD` do registro `C100`: 55 = NF-e, 65 = NFC-e) — usado como
> *filtro*, nunca como discriminador de arquivo.

Arquitetura **modular e desacoplada** — grafo de dependências acíclico:

```
main.py
  └─ main_window.py   (PyQt6 / GUI)
        ├─ database.py        (SQLite — layouts, procedimentos, funções)
        ├─ sped_file.py       (carga, parsing, hierarquia, detecção de tipo)
        └─ sped_processor.py  (transformações, recálculos, funções built-in)
```

`database.py`, `sped_file.py` e `sped_processor.py` **não importam a GUI** e
**não dependem entre si de forma circular**, então cada um roda e é testável
isoladamente (veja `tests_headless.py`).

---

## Instalação

```bash
pip install -r requirements.txt   # PyQt6
python main.py
```

> Encoding fixo **ISO-8859-1 (Latin-1)** em toda leitura/gravação de SPED.
> O arquivo `requirements.txt` que você enviou citava PySide6; aqui usei
> **PyQt6** conforme o requisito explícito. Para usar PySide6, basta trocar
> os imports `from PyQt6...` por `from PySide6...` (a API é quase idêntica;
> em PySide6, `app.exec()` no lugar de `app.exec()` já funciona igual).

Teste rápido sem interface gráfica (não exige PyQt6):

```bash
python tests_headless.py
python tests_headless.py /caminho/para/seu_arquivo.txt
```

---

## Os módulos

### 1. `database.py` — Persistência (SQLite3)
Cria/abre `sped_app.db` e mantém três tabelas:

- **`layouts`** — estrutura de cada registro: `field_number` (nº do campo),
  `field_name` (nome), `field_index` (índice na linha após `split('|')`),
  `parent_register` (registro pai, `NULL` = raiz), por `sped_type`
  (`icms_ipi`/`contribuicoes`). Há migração automática do schema antigo.
- **`procedures`** — procedimentos em Python (devem definir `def executar(ctx)`).
- **`functions`** — funções reutilizáveis em Python, persistidas pelo usuário.

Faz *seed* automático na primeira execução com os layouts dos registros
principais (`0000`, `C100`, `C170`, `C190`, `E110`, `M100`, `M200`, `M600`),
dois procedimentos de exemplo e uma função de exemplo. Expõe CRUD completo.

### 2. `sped_file.py` — `SpedFile`
- Lê o arquivo em ISO-8859-1 (com *fallback* tolerante a bytes inválidos).
- Tokeniza cada linha por `|` em `SpedRecord` (acesso seguro por índice).
- Monta a hierarquia pai/filho (itens de detalhe ligados à âncora vigente,
  ex.: `C170` → `C100`).
- **Detecta o tipo automaticamente**: marcadores `M100/M200/M600/C175` →
  `contribuicoes`; `C190/C195/E110` → `icms_ipi` (com desempate pelo `0000`).
- Faz o parsing do **cabeçalho `0000`** guiado pelo layout do banco
  (índices distintos entre 55 e 65): empresa, versão, data início/fim. A
  *data de modificação* usa o `mtime` do arquivo (o `0000` não a contém).
- `save()` regrava em ISO-8859-1 preservando o formato `|a|b|c|`.

### 3. `sped_processor.py` — `SpedProcessor`
Lógica pura, independente da GUI e do banco (opera por *duck typing* sobre
`SpedFile`):

- `to_float` / `to_sped_number`: conversão do padrão brasileiro
  (`1.234,56` ↔ `1234.56`), ignorando códigos como `3.1.1`.
- `normalizar_cst`: zero-fill de CST (`'6'` → `'06'`).
- `recalcular_pis_cofins`: recalcula `VL_PIS`/`VL_COFINS` dos itens `C170`
  (base × alíquota) e lista divergências, **sem** alterar o arquivo.
- `aplicar_correcao_pis_cofins`: aplica os valores recalculados em memória.
- `zerar_icms_normal`: zera `VL_BC_ICMS`, `ALIQ_ICMS` e `VL_ICMS` dos itens
  `C170` (mantém o ICMS-ST), com **filtros por tipo de movimento**
  (entradas/saídas, lido de `IND_OPER` do C100), **modelo do documento**
  (`COD_MOD` 55/65 do C100) e **CFOP** (do C170). Retorna relatório com os
  valores originais; aplica em memória (persistir com `SpedFile.save`).
- `somar_campo`: soma um campo numérico em um registro.
- Mantém o **registro de funções compiladas (built-in)** que os
  procedimentos podem chamar via `ctx.call(...)`.

### 4. `main_window.py` — `MainWindow` (PyQt6)
Três abas:

1. **Processar SPED** — caminho do arquivo (colar ou diálogo), botão
   **Carregar Dados** (mostra total de registros, tipo identificado e
   cabeçalho parseado), **radio buttons** ICMS/Contribuições sincronizados
   com a detecção, arquivo de saída + cabeçalho, seleção de procedimento,
   botão **Executar**, área de **campos dinâmicos**, log e resultado.
2. **Editor de Layouts** — CRUD visual da tabela de layout (nº, nome, índice,
   registro pai) por modelo; criar novos registros.
3. **Procedimentos / Funções** — editor do código Python persistido, com
   listas de procedimentos, funções do usuário e funções built-in (somente
   leitura).

**Sistema de procedimentos** — cada procedimento recebe um `ProcedureContext`
(`ctx`) que expõe `ctx.sped`, `ctx.processor`, `ctx.db`, `ctx.call(nome, …)`
e construtores de UI dinâmica: `ctx.add_text_field`, `ctx.add_checkbox`,
`ctx.add_filter`, `ctx.add_button(rotulo, callback)` (procedimentos
**interativos**: os filtros são criados na execução e o botão dispara a ação
lendo os valores atuais), além de `ctx.log`, `ctx.show_result`,
`ctx.get_output_path()` e `ctx.save_output()`.

Procedimentos semeados: *Resumo de Registros*, *Recalcular PIS/COFINS (C170)*
e *Zerar ICMS normal (C170)* (este último com os filtros de movimento, modelo
do documento e CFOP).

### 5. `main.py`
Apenas composição: cria `QApplication`, instancia `Database` e `MainWindow`
(injeção do banco) e inicia o loop de eventos.

### 6. `tests_headless.py`
Roda os módulos de dados/lógica e executa todos os procedimentos **sem GUI**,
comprovando a testabilidade independente.

---

## Como escrever um procedimento

```python
def executar(ctx):
    contagem = ctx.call('contar_por_registro', ctx.sped)   # função built-in
    ctx.log('Tipos de registro: %d' % len(contagem))
    filtro = ctx.add_text_field('Filtrar registro')        # campo dinâmico
    ctx.add_checkbox('Somente C170')
    ctx.show_result('\n'.join(f'{r}: {n}' for r, n in sorted(contagem.items())))
```

## Nota de segurança (escopo do MVP)
Procedimentos e funções são **código Python executado via `exec`** — é um
sistema de *macros/plugins* local e confiável. Em produção, recomenda-se um
*sandbox* (lista branca de nomes, processo isolado) antes de aceitar código
de terceiros.
