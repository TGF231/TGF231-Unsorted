# Analisador SPED Fiscal — versão com motor genérico de parsing

## O que mudou em relação ao código original

- **Novo motor genérico** (`layout.py` + `parser.py`): substitui os três
  métodos hardcoded (`contar_c100`/`extrair_c170`/`extrair_c190`, cada um
  com sua própria leitura completa do arquivo) por um único parser
  configurado por JSON. Adicionar um registro novo, ou um leiaute novo,
  não exige mais escrever Python — só editar/criar um arquivo `.json`.
- **Dois leiautes prontos** em `layouts/`: `icms_ipi.json` (C100/C170/C190)
  e `contribuicoes.json` (C100/C170/C181/C185) — propositalmente com
  registros filhos diferentes, para mostrar que a mesma engine lida com
  estruturas de campos distintas sem nenhuma alteração de código.
- **Encoding corrigido** para `latin-1` (o leiaute SPED é, por definição,
  ISO-8859-1; o código original usava `utf-8` com `errors="ignore"`, o
  que corrompe acentos silenciosamente).
- **Escrita do `.xlsx` movida para o Model** (`model.exportar_xlsx`).
  Antes era feita dentro do `control.py`, o que violava a separação MVC.
- **Repositório de persistência** (`repository.py`): grava registros
  customizados em `config/registros_customizados.json`, sobrevivendo
  entre sessões. Hoje não há tela de "adicionar registro" na GUI — isso
  fica como próximo passo —, mas a camada de persistência já existe e
  está testada (`model.registrar_novo_tipo(...)`).
- **Registros órfãos** (filho sem pai correspondente) agora são contados
  e logados, em vez de descartados em silêncio.
- `validar_arquivo` agora é de fato chamado antes de processar.

## O que **não** foi feito nesta entrega (e por quê)

- **Sem paralelismo real de leitura.** Como expliquei na revisão, paralelizar
  um formato hierárquico sem quebrar a ordem dos blocos é arriscado e tem
  retorno questionável para os tamanhos típicos de arquivo SPED. Preferi
  entregar primeiro uma base correta e testável; paralelismo fica como
  próxima etapa, só se o profiling em arquivos reais mostrar que vale a pena.
- **Sem tela de "adicionar registro" na interface.** A camada que
  persiste (`repository.py`) já existe e já é usada pelo `model.py`, mas não criei o diálogo Qt para isso — o foco desta entrega foi te dar
  algo que você possa testar agora. Posso montar essa tela a seguir.
- **`view.py` e `main.py` não foram alterados.** Continuam exatamente como
  no seu projeto original.

## Importante: um ponto que encontrei e quero te avisar

No `model.py` original, a extração de C170/C190 usava `campos[7]` como o
"número do documento" para agrupar os itens. Pela ordem mais comum do
registro C100 no Guia Prático EFD ICMS/IPI, essa posição corresponde ao
campo `CHV_NFE` (chave de acesso da NF-e), não ao `NUM_DOC`. Pode ser que
isso nunca tenha causado problema visível no seu uso porque os dois
campos normalmente identificam o documento de forma única de qualquer
forma — mas tecnicamente parece uma inconsistência.

Na nova arquitetura, a chave de agrupamento é definida **pelo nome do
campo** no JSON (`"chave_agrupamento": ["SER", "NUM_DOC"]`), não por uma
posição numérica solta no meio do código — isso elimina esse tipo de erro
silencioso no futuro. Se ao testar com seus arquivos reais a coluna
`NUM_DOC` não bater com o que você espera, é só ajustar a lista `campos`
do `C100` em `layouts/icms_ipi.json` para refletir a ordem real do seu
arquivo (vale conferir contra o Guia Prático vigente da versão usada).

## Sobre o leiaute `contribuicoes.json`

É uma representação **simplificada**, pensada para testar a arquitetura
genérica (mostrar registros filhos diferentes do ICMS/IPI), não uma
transcrição literal e completa do Guia Prático EFD-Contribuições vigente.
Antes de usar com arquivos reais de Contribuições, confira a lista exata
de campos na documentação oficial atual.

## Estrutura de arquivos

```
sped_analyzer/
├── layout.py              # LayoutSped / RegistroDefinicao (carrega o JSON)
├── parser.py               # SpedParser (motor genérico de leitura)
├── repository.py           # RegistroRepository (persistência JSON)
├── model.py                 # Model do MVC (usa os três acima)
├── control.py                # Controller (ajustado: exportação via Model)
├── view.py                    # View — sem alterações
├── main.py                     # Ponto de entrada — sem alterações
├── SPED_report.ui               # Interface Qt Designer — sem alterações
├── layouts/
│   ├── icms_ipi.json              # Leiaute ICMS/IPI (C100/C170/C190)
│   └── contribuicoes.json          # Leiaute Contribuições (C100/C170/C181/C185)
├── exemplos/                        # Gerado pelo script abaixo
├── gerar_arquivos_teste.py            # Cria arquivos SPED sintéticos para teste
├── testar_parsers.py                   # Testa o motor SEM precisar abrir a GUI
└── requirements.txt
```

## Como testar — passo a passo

### 1) Teste rápido, sem instalar nada além do Python (recomendado primeiro)

`layout.py` e `parser.py` não dependem de pandas nem PyQt — só da
biblioteca padrão do Python. Dá pra validar o motor de parsing isolado:

```bash
cd sped_analyzer
python gerar_arquivos_teste.py    # cria exemplos/exemplo_icms_ipi.txt e exemplo_contribuicoes.txt
python testar_parsers.py          # roda o parser nos dois leiautes e imprime o resultado
```

Isso já testei aqui e funcionou corretamente para os dois leiautes (cada
um extraindo seus próprios tipos de registro filho, com a contagem de
entradas/saídas certa e zero registros órfãos).

### 2) Teste da camada Model completa (com pandas/Excel)

```bash
pip install pandas openpyxl
python -c "
from model import SpedModel
m = SpedModel('icms_ipi')
print(m.contar_c100('exemplos/exemplo_icms_ipi.txt'))
df, qtd = m.extrair_c170('exemplos/exemplo_icms_ipi.txt')
print(df.head())
m.exportar_xlsx(df, 'teste_c170.xlsx')
"
```

Também testei essa parte aqui (troca de leiaute em tempo de execução,
filtro de entrada/saída, exportação para `.xlsx`, e os tratamentos de
erro de arquivo inexistente / arquivo não-SPED) — tudo funcionando.

### 3) Aplicação completa (GUI)

```bash
pip install -r requirements.txt
python main.py
```

**Atenção:** não tenho como abrir uma janela PyQt6 neste ambiente onde
gerei o código (é um sandbox sem interface gráfica e sem acesso à
internet para instalar o PyQt6), então não pude testar a GUI de ponta a
ponta com seus próprios olhos — testei tudo que ela depende por baixo
(`model.py`) isoladamente, e `control.py`/`view.py`/`main.py` mudaram o
mínimo possível em relação ao original para reduzir risco. Mas vale você
rodar `python main.py` na sua máquina e me avisar se algo não comportar
como esperado, especialmente com um arquivo SPED real seu.

## Próximos passos sugeridos (se quiser que eu continue)

1. Testar com um arquivo SPED real seu (ICMS/IPI) e ajustar os nomes/posições
   de campo em `layouts/icms_ipi.json` para bater exatamente com a ordem
   real do seu arquivo.
2. Tela de "Adicionar novo registro" na GUI, usando `model.registrar_novo_tipo(...)`
   (a persistência já está pronta, só falta a interface).
3. Medir o tempo de processamento em um arquivo grande real antes de
   decidir se vale investir em paralelismo.
