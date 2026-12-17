# DataPilot — Análise Inteligente de Vendas

![Python](https://img.shields.io/badge/Python-3.14%2B-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?logo=streamlit&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-ETL-150458?logo=pandas&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-Gráficos-3F4F75?logo=plotly&logoColor=white)
![OpenRouter](https://img.shields.io/badge/OpenRouter-Assistente%20de%20IA-6467F2)

Projeto desenvolvido para o desafio final do bootcamp **DIO | Santander — Análise de Dados e IA**.

O DataPilot combina um **dashboard interativo de vendas** com um **assistente de IA** que responde perguntas em português sobre os dados. O princípio do projeto é simples: **o Python calcula e a IA explica**.

## Sumário

- [Visão geral](#visão-geral)
- [Captura do projeto](#captura-do-projeto)
- [Como funciona](#como-funciona)
- [Dados](#dados)
- [Assistente de IA](#assistente-de-ia)
- [Evoluções implementadas](#evoluções-implementadas)
- [Estrutura do projeto](#estrutura-do-projeto)
- [Instalação e configuração](#instalação-e-configuração)
- [Executar](#executar)
- [Privacidade e limites](#privacidade-e-limites)

## Visão geral

O dashboard permite filtrar as vendas por **categoria** e acompanhar:

| Indicador | Descrição |
|---|---|
| Receita total | Soma da receita dos pedidos concluídos |
| Pedidos concluídos | Quantidade de pedidos concluídos |
| Ticket médio | Receita média por pedido |
| Receita média por cliente | Receita de pedidos concluídos ÷ número de clientes únicos com pedidos concluídos |
| Evolução mensal | Receita mês a mês |
| Top 5 cidades | As cinco cidades com maior receita de pedidos concluídos |

O assistente conversa em português e pode consultar indicadores e executar cálculos locais sobre o conjunto filtrado. Os resultados das ferramentas são enviados ao modelo para compor a resposta.

## Captura do projeto

![Captura do dashboard DataPilot](screenshots/streamlit1.jpg)

> A imagem acima é a captura atualmente incluída no repositório. O diretório [`screenshots/`](screenshots/) é o local para adicionar capturas atualizadas do dashboard e do chat.

## Como funciona

```mermaid
flowchart LR
    A[data/sales.csv<br/>dados de origem] --> B[src/preprocess.py<br/>ETL]
    B --> C[data_processed/<br/>sales_clean.csv]
    C --> D[Dashboard Streamlit<br/>filtro por categoria]
    D --> E[Cálculos locais<br/>métricas e ferramentas]
    D --> F[Chat]
    F <--> G[OpenRouter<br/>modelo de IA]
    G -- pede ferramenta --> E
    E -- resultado --> G
```

1. O ETL limpa os dados de origem e grava o arquivo processado.
2. O dashboard carrega **somente** o arquivo processado.
3. O chat recebe o DataFrame **filtrado pelo dashboard**.
4. O modelo escolhe qual ferramenta chamar; o app executa o cálculo localmente e devolve o resultado para o modelo redigir a resposta.

## Dados

O projeto trabalha com arquivos CSV:

| Arquivo | Função |
|---|---|
| `data/sales.csv` | Dados de origem, usados pelo processo de ETL |
| `data_processed/sales_clean.csv` | Dados preparados, carregados pelo dashboard e pelo chat |

### Origem dos dados

O `data/sales.csv` é um **conjunto de dados sintético (fictício)**. Ele foi
gerado com apoio do Claude (Anthropic), a partir da estrutura de colunas
exibida no desafio, porque o CSV original do Expert não estava disponível.

- **Tamanho:** 300 pedidos, 10 colunas, referentes ao ano de 2025.
- **Sujeiras inseridas de propósito**, para exercitar a etapa de limpeza:
  6 datas inválidas (`data-invalida`) e 55 valores de `status` com
  capitalização diferente (`CONCLUIDO`, `Concluido`, `concluido`).
- **Reprodutível:** gerado com sorteio fixo (`seed=42`).

Por serem dados fictícios, os resultados (como o produto mais vendido em
um mês) não representam uma operação real.

O script `src/preprocess.py` lê o CSV de origem e realiza as seguintes etapas:

1. Trata as datas.
2. Padroniza o status dos pedidos.
3. Remove duplicatas.
4. Calcula a receita da linha (`quantidade × preço unitário`).

O resultado é gravado em `data_processed/sales_clean.csv`.

Se o arquivo processado não existir ou precisar ser regenerado, execute o ETL a partir da raiz do repositório:

```bash
python src/preprocess.py
```

## Assistente de IA

O modelo recebe as descrições das ferramentas e pode solicitá-las. O app executa os cálculos localmente, com os dados filtrados, e devolve os resultados ao modelo.

| Ferramenta | Parâmetros | O que retorna |
|---|---|---|
| `sales_summary` | Nenhum | Indicadores gerais: receita, pedidos, unidades, clientes, ticket médio e receita média por cliente |
| `monthly_revenue` | Nenhum | Receita por mês, considerando pedidos concluídos |
| `cancellation_rate` | Nenhum | Percentual de pedidos cancelados sobre o total de pedidos filtrados |
| `top_in_month` | `year` e `month` (obrigatórios); `by` e `criterion` (opcionais) | Produto ou categoria líder no mês. `by` usa `produto` por padrão; `criterion` usa `quantidade` por padrão e também aceita `receita` |
| `sales_in_date_range` | `start_date` e `end_date` (obrigatórios, formato `YYYY-MM-DD`) | Resumo das vendas no intervalo, incluindo as datas inicial e final. Ambas as datas são inclusivas |

**Comportamento do assistente**

- Se faltar alguma data em uma consulta por intervalo, o assistente **pergunta** em vez de inventar um período.
- As chamadas de ferramentas têm limite, para evitar ciclos longos.

**Exemplos de perguntas**

- "Qual produto mais vendeu em fevereiro de 2025?"
- "Qual foi a receita entre 2025-03-01 e 2025-03-31?"
- "Qual a taxa de cancelamento?"
- "Como está a receita mês a mês?"

## Evoluções implementadas

A melhoria principal escolhida foi permitir perguntas sobre um **intervalo explícito de datas**, por meio da ferramenta `sales_in_date_range`.

Também foram adicionadas:

1. A métrica de **receita média por cliente**.
2. O gráfico das **cinco cidades com maior receita**.

**Regras de cálculo**

- As métricas de vendas e receita consideram **pedidos concluídos**.
- A taxa de cancelamento considera **todos os pedidos filtrados**:

  `taxa de cancelamento = pedidos cancelados distintos ÷ total de pedidos distintos × 100`

## Estrutura do projeto

```text
.
├── .streamlit/          # Configurações do Streamlit
├── .vscode/             # Configurações do editor
├── data/                # Dados de origem (sales.csv)
├── data_processed/      # Dados tratados (sales_clean.csv)
├── notebook/            # Notebook de exploração e limpeza
├── screenshots/         # Capturas do dashboard e do chat
├── src/                 # Código-fonte (ETL, métricas, agente e interface)
├── .env.example         # Modelo das variáveis de ambiente
├── .gitignore
├── LICENSE
├── main.py              # Ponto de entrada do app
├── pyproject.toml
├── requirements.txt     # Dependências
└── README.md
```

## Instalação e configuração

**Requisito:** Python **3.14 ou superior**.

### 1. Clonar o repositório

```bash
git clone https://github.com/Camilarmota/DataPilot.git
cd DataPilot
```

### 2. Criar o ambiente virtual e instalar as dependências

Linux e macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

No Windows, ative o ambiente com:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Configurar as variáveis de ambiente

Copie o modelo de configuração e edite o `.env`:

```bash
cp .env.example .env
```

```env
OPENROUTER_API_KEY=sua_chave_da_api
OPENROUTER_MODEL=openrouter/auto
```

| Variável | Descrição |
|---|---|
| `OPENROUTER_API_KEY` | Necessária para usar o chat |
| `OPENROUTER_MODEL` | Seleciona o modelo. Se omitida, o app usa `openrouter/auto` |

> O arquivo `.env` está no `.gitignore`. Mantenha sua chave fora do repositório.

## Executar

Com o ambiente virtual ativado, execute na raiz do projeto:

```bash
streamlit run main.py
```

O Streamlit exibirá o endereço local do dashboard. O dashboard pode ser usado **sem** enviar perguntas ao modelo; para usar o chat, configure uma chave válida do OpenRouter.

## Privacidade e limites

- O assistente envia ao OpenRouter o **contexto agregado** e os **resultados das ferramentas**, não os registros individuais de clientes.
- Os cálculos são feitos **localmente** e respeitam o filtro de categorias.
- O projeto **não contém** campos de custo, margem ou vendedor. Perguntas que dependam desses dados não podem ser respondidas com precisão.

## Autoria e contato

**Camila Rodrigues Mota** · Profissional com foco em Análise de Dados, IA e Cloud ·

| LinkedIn | GitHub |
|:---:|:---:|
| [![LinkedIn](https://img.shields.io/badge/LinkedIn-Camila%20Rodrigues-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white)](https://www.linkedin.com/in/camila-rodrigues-mota/) | [![GitHub](https://img.shields.io/badge/GitHub-Camilarmota-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/Camilarmota) |

### Contexto do projeto

- **Desafio:** Data Pilot - Análise Inteligente de Dados com Agentes de IA
- **Trilha:** Santander - Dados com Python e IA
- **Plataforma:** [DIO (Digital Innovation One)](https://www.dio.me)
- **Data:** 17 de dezembro de 2026
- **Base de código:** aulas do Expert Guilherme Carvalho, com melhorias próprias
  (ver [Evoluções implementadas](#evoluções-implementadas))

### Licença

Distribuído sob a licença descrita no arquivo [LICENSE](LICENSE).
