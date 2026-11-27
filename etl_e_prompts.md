# Documentação ETL e Engenharia de Prompts — ViaSegura

## 1. Objetivo

Este documento registra como os dados da PRF referentes a 2016 são organizados e preparados para alimentar o projeto ViaSegura, além de apresentar modelos de prompts que podem ser documentados no repositório como apoio ao desenvolvimento.

O projeto segue a Arquitetura Medalhão:

**Fonte PRF → Bronze → Prata → Ouro → MySQL → Dashboard ViaSegura**

A base é histórica (ano de 2016). O processamento e a atualização dos arquivos locais não significam que a fonte pública esteja sendo atualizada em tempo real.

## 2. Origem e escopo dos dados

- **Fonte:** registros de acidentes em rodovias federais da Polícia Rodoviária Federal (PRF).
- **Período analisado:** 01/01/2016 a 31/12/2016.
- **Arquivo tratado utilizado pelo projeto:** `dados/prata/datatran2016_tratada.csv`.
- **Granularidade:** um registro por ocorrência de acidente, conforme o identificador disponível na base.
- **Volume de referência documentado na análise exploratória:** 96.362 registros.

Os indicadores devem ser interpretados dentro desse período e dessa fonte. A base não contém, por si só, volume de tráfego ou exposição ao risco; portanto, contagens e proporções não devem ser apresentadas como taxas de risco de acidentes.

## 3. Etapas da Arquitetura Medalhão

### 3.1 Bronze — dados brutos

**Finalidade:** preservar uma cópia fiel do arquivo de origem, sem correções manuais, para permitir auditoria e rastreabilidade.

**Local previsto no projeto:** `dados/bronze/`

**Arquivo esperado:** `datatran2016.csv` (ou o nome original utilizado na coleta).

**Cuidados:**
- Não sobrescrever nem editar o arquivo bruto.
- Registrar a origem, a data de obtenção e, se possível, o endereço público de download.
- Manter o arquivo original separado dos arquivos tratados.
- Não versionar arquivos volumosos ou credenciais sem necessidade; observar o `.gitignore` e as regras do repositório.

**Situação observada no pacote do projeto revisado:** a pasta `dados/bronze/` existe, mas o ZIP contém somente o arquivo `.gitkeep`. Assim, o arquivo bruto não acompanha esta cópia do repositório. Para fechar a rastreabilidade da etapa, incluir nela o CSV original da PRF e registrar a fonte de obtenção.

> Importante: o código atualmente presente no repositório não implementa a extração/download da PRF nem a transformação Bronze → Prata. A documentação e os metadados indicam que a limpeza da Prata foi realizada em uma etapa anterior do grupo. Não se deve afirmar que essa transformação pode ser reexecutada a partir deste ZIP sem adicionar o script correspondente.

### 3.2 Prata — limpeza e padronização

**Finalidade:** disponibilizar uma base consistente para análise, mantendo informações que permitam rastrear a origem e identificar possíveis problemas.

**Arquivo utilizado:** `dados/prata/datatran2016_tratada.csv`.

O arquivo é lido em `src/data_loader.py`, na função `ler_csv()`, utilizando separador `;` e codificação `utf-8-sig`.

A documentação e os campos presentes na base tratada registram:
- padronização de nomes, datas, horários, textos e tipos de dados;
- padronização de UF;
- tratamento de campos categóricos ausentes com o rótulo `Não informado` durante a normalização;
- colunas de alerta (`alerta_*`) para sinalizar situações de qualidade;
- campo `linha_origem` para rastreabilidade até a linha correspondente da fonte bruta;
- validações de dia da semana e consistência de informações sobre pessoas e vítimas, conforme os alertas disponíveis.

A normalização executada pelo aplicativo está centralizada em `normalizar()` (`src/data_loader.py`). Ela:
1. normaliza nomes de colunas e aplica aliases conhecidos;
2. verifica se as colunas obrigatórias estão presentes;
3. converte campos numéricos;
4. preenche com zero os campos de contagem numérica definidos no código quando estão ausentes;
5. padroniza campos categóricos e UF;
6. converte a data e extrai mês, nome do mês e hora;
7. deriva tipo de dia, região, identificação legível de rodovia e município/UF;
8. chama `adicionar_derivadas_severidade()` para criar os campos derivados de severidade.

**Atenção à interpretação:** a normalização feita no carregamento do aplicativo não substitui o ETL original Bronze → Prata. Ela prepara os dados para uso uniforme no dashboard. Para reproduzir integralmente a limpeza inicial, o grupo deve manter e entregar o script que gerou `datatran2016_tratada.csv`, caso ele exista fora deste pacote.

### 3.3 Ouro — enriquecimento e agregações analíticas

**Finalidade:** gerar uma base enriquecida e tabelas agregadas para relatórios, exportações e conferência dos resultados.

**Implementação:** `src/etl.py`, função `prata_para_ouro()`.

**Execução na raiz do projeto:**

```bash
python -m src.etl
```

O processo:
1. cria a pasta `dados/ouro/`, caso ainda não exista;
2. lê o CSV da Prata;
3. aplica `normalizar()` para padronizar e derivar as colunas utilizadas;
4. grava a base enriquecida em `dados/ouro/acidentes_ouro.csv.gz`;
5. gera tabelas agregadas;
6. executa `relatorio_qualidade()` e salva o resumo em JSON.

**Arquivos gerados na camada Ouro:**

| Arquivo | Conteúdo |
|---|---|
| `acidentes_ouro.csv.gz` | Base enriquecida, com derivadas utilizadas pelo projeto |
| `por_uf.csv` | Agregação por UF e região |
| `por_mes.csv` | Série mensal |
| `por_causa.csv` | Agregação por causa do acidente |
| `por_tipo.csv` | Agregação por tipo de acidente |
| `por_rodovia_uf.csv` | Agregação por rodovia/UF, com prioridade |
| `por_municipio.csv` | Agregação por município/UF, com prioridade |
| `trechos_criticos.csv` | Seleção de trechos críticos conforme os parâmetros da função |
| `relatorio_qualidade.json` | Data/hora de geração, quantidade de registros, situação de qualidade, alertas e KPIs |

As agregações são produzidas por funções de `src/indicadores.py`. Os indicadores exibidos nas páginas do dashboard são calculados sobre o conjunto de dados carregado e filtrado; os CSVs da camada Ouro também servem para relatórios, exportação e conferência.

### 3.4 Persistência e leitura no MySQL

O aplicativo pode ler os dados do MySQL por meio de SQLAlchemy e PyMySQL, usando as configurações de `src/config.py` e a função `ler_mysql()` em `src/data_loader.py`.

As configurações podem vir de variáveis de ambiente, do arquivo `.env` ou de `.streamlit/secrets.toml`. Senhas não devem ser gravadas diretamente no código ou enviadas ao Git.

O leitor aceita:
- uma tabela configurada em `DB_TABLE`; ou
- uma consulta SQL configurada em `DB_QUERY`, útil quando o banco utiliza tabelas fato e dimensões e uma VIEW/consulta reúne as colunas esperadas pelo dashboard.

A consulta/tabela precisa devolver os campos obrigatórios definidos em `COLUNAS_OBRIGATORIAS` em `src/data_loader.py`, com nomes compatíveis com o dicionário em `documentacao/dicionario_dados.md`.

**Ordem de carregamento:**
- `DATA_SOURCE=mysql`: exige conexão MySQL; falhas são apresentadas como erro.
- `DATA_SOURCE=csv`: utiliza somente o CSV tratado local.
- `DATA_SOURCE=auto`: tenta MySQL e, se a conexão/consulta falhar ou não estiver configurada, utiliza o CSV da Prata e apresenta um aviso.

No aplicativo, a fonte também pode ser escolhida na barra lateral em **Fonte dos dados**. O botão de recarga limpa o cache de dados e executa nova leitura.

**Nota sobre os scripts SQL:** `database/mysql_import.py` e `database/schema.sql` pertencem ao caminho alternativo que cria a tabela simples `acidentes` e importa o CSV tratado. O próprio script alerta que o schema recria essa tabela. Se o grupo já utiliza o banco dimensional `datatran_ouro`, não execute esse importador sem revisar o efeito: configure `DB_TABLE` ou `DB_QUERY` para apontar à tabela/VIEW compatível com o modelo existente.

### 3.5 Consumo pelo Dashboard

O ponto de entrada é `app.py`. O aplicativo carrega os dados por `carregar_dados_cache()`, aplica os filtros e disponibiliza o contexto às oito páginas de navegação.

A camada de carregamento registra metadados como fonte utilizada, período dos dados, quantidade de registros e horário do processamento. Como a base é de 2016, o horário exibido representa o processamento/carregamento no aplicativo, não uma atualização dos registros pela PRF.

## 4. Regras de qualidade e validação

A função `relatorio_qualidade()` em `src/validacao.py` verifica, entre outros itens:

| Verificação | Tratamento/documentação |
|---|---|
| Identificador repetido | Sinalizado; a regra informa que o registro é mantido e rastreável |
| UF inválida | Sinalizada para verificação da origem |
| Data nula ou fora de 2016 | Sinalizada |
| Horário inválido | Sinalizado |
| Mortos maior que pessoas | Sinalizado |
| Soma de pessoas diferente de mortos + feridos + ilesos + ignorados | Sinalizada por alerta |
| Feridos diferente de feridos leves + graves | Sinalizado |
| Pessoas/veículos menores que 1 | Observação para revisão |
| KM nulo ou igual a zero | Mantido e documentado como observação |
| BR não informada | Mantida como não informada |
| Causa “Outras” | Mantida; limitação analítica |
| Classificação/meteorologia ignorada | Mantida e identificada |

A política descrita pelo projeto é não excluir arbitrariamente registros suspeitos na validação do dashboard: eles são mantidos e sinalizados quando aplicável. Isso preserva a possibilidade de auditoria.

Para validar uma execução:
1. conferir a quantidade de registros carregados;
2. conferir o período mínimo e máximo;
3. observar os nulos e os alertas na página **Qualidade e engenharia**;
4. comparar os totais com a análise exploratória documentada;
5. conferir se os agregados da camada Ouro foram gerados;
6. quando aplicável, comparar a contagem da consulta MySQL com a contagem do CSV tratado.

## 5. Comandos de execução e testes

Na raiz do projeto, com o ambiente virtual ativado e dependências instaladas:

```bash
# Gerar/regerar os arquivos da camada Ouro a partir da Prata
python -m src.etl

# Executar a suíte de testes
pytest

# Executar o dashboard
streamlit run app.py
```

Os testes relacionados ao ETL estão em `testes/test_etl.py`; os testes de indicadores, filtros e carregamento estão organizados nos demais arquivos da pasta `testes/`.

## 6. Engenharia de Prompt e uso de IA generativa

O guia do trabalho recomenda o uso de IA generativa como copiloto e solicita que os prompts utilizados sejam documentados no repositório. Também apresenta as técnicas Zero-Shot, Few-Shot, Chain-of-Thought (CoT), Tree of Thoughts (ToT) e Autoconsistência.

**Transparência do registro:** o ZIP revisado não contém um histórico verificável das conversas/prompts efetivamente utilizados pelo grupo. Portanto, os exemplos abaixo são **modelos de prompts relacionados às tarefas do ViaSegura**, preparados para documentação e reprodução. Eles não devem ser apresentados como transcrições literais de prompts passados. Substitua ou complemente os modelos com os prompts reais que o grupo efetivamente utilizou.

### 6.1 Zero-Shot Prompting

**Objetivo:** solicitar uma tarefa direta, sem fornecer exemplos de entrada e saída.

**Modelo relacionado ao projeto:**

> Estou desenvolvendo um pipeline ETL em Python para dados abertos de acidentes da PRF de 2016. Analise a estrutura de um CSV e proponha um procedimento com Pandas para identificar valores nulos, duplicidades, tipos incorretos e inconsistências entre pessoas, mortos, feridos, ilesos e ignorados. Não remova registros automaticamente: apresente as regras de validação e indique quais situações devem ser sinalizadas para revisão.

**Aplicação:** apoio à definição de verificações de qualidade e regras de tratamento.

### 6.2 Few-Shot Prompting

**Objetivo:** fornecer exemplos para orientar o formato esperado da resposta.

**Modelo relacionado ao projeto:**

> Padronize os valores de data para o formato AAAA-MM-DD. Siga estes exemplos:
>
> - `15/03/2016` → `2016-03-15`
> - `01/12/2016` → `2016-12-01`
> - `2016-07-09` → `2016-07-09`
>
> Agora proponha uma função Pandas que converta a coluna de datas, trate valores inválidos sem inventar datas e permita identificar as linhas que precisam de revisão.

**Aplicação:** padronização de datas, horários, categorias e nomes de colunas.

### 6.3 Chain-of-Thought (CoT) — solicitação de procedimento verificável

**Objetivo:** decompor uma tarefa complexa em etapas explícitas e verificáveis. O registro abaixo pede uma explicação resumida do procedimento e dos critérios, não uma transcrição de raciocínio interno.

**Modelo relacionado ao projeto:**

> Ajude a revisar o fluxo de validação dos dados de acidentes da PRF. Organize a solução em etapas: (1) identificar as colunas necessárias; (2) validar tipos e datas; (3) verificar duplicidades; (4) conferir as somas de vítimas; (5) definir alertas; (6) propor testes automatizados. Para cada etapa, informe a regra aplicada, o resultado esperado e uma forma de testar em Python/Pandas.

**Aplicação:** planejamento e revisão das etapas de ETL e dos testes.

### 6.4 Tree of Thoughts (ToT)

**Objetivo:** comparar alternativas antes de escolher uma abordagem.

**Modelo relacionado ao projeto:**

> Para disponibilizar os dados tratados do ViaSegura em um banco MySQL, compare três alternativas: (A) uma tabela única de acidentes; (B) um modelo dimensional com tabela fato e dimensões; (C) um modelo dimensional com uma VIEW que reúna as colunas esperadas pelo dashboard. Compare manutenção, integridade referencial, facilidade de consulta e compatibilidade com o aplicativo Python. Apresente vantagens, limitações e recomende uma alternativa considerando que o dashboard precisa consumir os mesmos campos do CSV tratado.

**Aplicação:** decisão de modelagem e integração entre o MySQL e o dashboard.

### 6.5 Autoconsistência

**Objetivo:** produzir alternativas independentes e verificar se chegam a resultados compatíveis.

**Modelo relacionado ao projeto:**

> Proponha três formas independentes de calcular o total de acidentes fatais em uma base de ocorrências. Considere a definição de acidente fatal como ocorrência com `mortos > 0` e compare o resultado com a classificação textual da ocorrência. Explique quais divergências devem ser investigadas e escreva testes que verifiquem a consistência entre as abordagens.

**Aplicação:** conferência de indicadores e criação de testes de consistência.

### 6.6 Registro dos prompts realmente utilizados

Para atender à exigência de documentação, o grupo deve manter um registro real, preenchendo uma linha para cada uso relevante de IA:

| Data | Ferramenta/modelo | Técnica | Prompt efetivamente enviado | Arquivo/etapa afetada | Como o grupo validou |
|---|---|---|---|---|---|
| Preencher | Preencher | Zero-Shot / Few-Shot / CoT / ToT / Autoconsistência | Colar o prompt real | Ex.: `src/validacao.py` | Ex.: testes, revisão manual e comparação dos resultados |

Não incluir senhas, tokens, dados pessoais ou credenciais nos prompts. O código sugerido por IA deve ser revisado, executado e testado pelo grupo antes de ser incorporado ao projeto.

## 7. Limitações conhecidas e cuidados de interpretação

- A base cobre o ano de 2016 e não representa o cenário atual em tempo real.
- Não há dados de fluxo de veículos para calcular risco por volume de tráfego.
- A categoria genérica “Outras” limita a interpretação das causas.
- Associação entre características do acidente e gravidade não comprova causalidade.
- A transformação Bronze → Prata foi realizada antes do fluxo reproduzível presente neste ZIP; o script correspondente e o CSV bruto devem ser incluídos se o grupo precisar demonstrar a reprodução ponta a ponta.
- A conexão MySQL deve apontar para uma tabela ou consulta que devolva os campos obrigatórios do dashboard. No modelo dimensional, uma VIEW/consulta com JOINs pode cumprir essa função.

## 8. Arquivos do projeto relacionados

| Arquivo/pasta | Responsabilidade |
|---|---|
| `dados/bronze/` | Local previsto para o arquivo bruto original |
| `dados/prata/datatran2016_tratada.csv` | Base tratada consumida pelo projeto |
| `dados/ouro/` | Base enriquecida, agregações e relatório de qualidade |
| `src/data_loader.py` | Leitura MySQL/CSV e normalização |
| `src/etl.py` | Transformação Prata → Ouro |
| `src/validacao.py` | Regras e relatório de qualidade |
| `src/indicadores.py` | Cálculos, agregações e indicadores |
| `src/config.py` | Configuração de caminhos e conexão |
| `database/schema.sql` | DDL do caminho alternativo de tabela única |
| `database/mysql_import.py` | Importação do CSV tratado para a tabela simples |
| `testes/` | Testes automatizados |
| `documentacao/analise_exploratoria.md` | Resultados da análise exploratória |
| `documentacao/dicionario_dados.md` | Campos esperados pelo dashboard |
| `documentacao/dicionario_indicadores.md` | Definições dos indicadores |
