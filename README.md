# DataPilot — análise inteligente de vendas

Projeto desenvolvido para o desafio DIO | Santander — Análise de Dados e IA. O DataPilot combina um dashboard interativo com um assistente que responde perguntas sobre os dados de vendas.

## Visão geral

O dashboard permite filtrar as vendas por categoria e acompanhar:

- Receita total e quantidade de pedidos concluídos.
- Ticket médio por pedido.
- Receita média por cliente, calculada como receita de pedidos concluídos dividida pelo número de clientes únicos com pedidos concluídos.
- Evolução mensal da receita.
- As cinco cidades com maior receita de pedidos concluídos.

O assistente conversa em português e pode consultar indicadores e executar cálculos locais sobre o conjunto filtrado. Os resultados das ferramentas são enviados ao modelo para compor a resposta.

## Captura do projeto

![Captura do dashboard DataPilot](screenshots/streamlit.jpg)

A captura acima é a imagem atualmente incluída no repositório. O diretório [`screenshots/`](screenshots/) é o local para adicionar capturas atualizadas do dashboard e do chat.

## Dados

O projeto trabalha com arquivos CSV:

- `data/sales.csv`: dados de origem usados pelo processo de ETL.
- `data_processed/sales_clean.csv`: dados preparados que o dashboard e o chat carregam.

O script `src/preprocess.py` lê o CSV de origem, trata datas, padroniza o status, remove duplicatas e calcula a receita da linha (`quantidade × preço unitário`). O resultado é gravado em `data_processed/sales_clean.csv`. O app usa somente esse arquivo processado; o chat recebe o DataFrame filtrado pelo dashboard.

Se o arquivo processado não existir ou precisar ser regenerado, execute o ETL a partir da raiz do repositório:

```bash
python src/preprocess.py
```

## Ferramentas do assistente

O modelo recebe as descrições das ferramentas e pode solicitá-las. O app executa os cálculos localmente com os dados filtrados e devolve os resultados ao modelo.

| Ferramenta | Parâmetros | O que retorna |
|---|---|---|
| `sales_summary` | Nenhum | Indicadores gerais, incluindo receita, pedidos, unidades, clientes, ticket médio e receita média por cliente. |
| `monthly_revenue` | Nenhum | Receita por mês, considerando pedidos concluídos. |
| `cancellation_rate` | Nenhum | Percentual de pedidos cancelados sobre o total de pedidos filtrados. |
| `top_in_month` | `year` e `month` obrigatórios; `by` e `criterion` opcionais | Produto ou categoria líder no mês. `by` usa `produto` por padrão; `criterion` usa `quantidade` por padrão e também aceita `receita`. |
| `sales_in_date_range` | `start_date` e `end_date` obrigatórios, no formato `YYYY-MM-DD` | Resumo das vendas no intervalo, incluindo as datas inicial e final. Ambas as datas são inclusivas. |

O assistente pede as datas que faltarem em uma consulta por intervalo em vez de inventar um período. As chamadas de ferramentas são limitadas para evitar ciclos longos.

## Evoluções implementadas

A melhoria principal escolhida foi permitir perguntas sobre um intervalo explícito de datas, por meio da ferramenta `sales_in_date_range`. Também foram adicionadas:

1. A métrica de receita média por cliente.
2. O gráfico das cinco cidades com maior receita.

As métricas de vendas e receita consideram pedidos concluídos. A taxa de cancelamento considera todos os pedidos filtrados. O cálculo da taxa é: pedidos cancelados distintos ÷ total de pedidos distintos × 100.

## Instalação e configuração

Requisito: Python **3.13.14 ou superior**.

Clone o repositório e entre na pasta do projeto:

```bash
git clone https://github.com/Camilarmota/DIO-Data-Pilot-Analise-Inteligente-de-Dados-com-Agentes-de-IA.git
cd DIO-Data-Pilot-Analise-Inteligente-de-Dados-com-Agentes-de-IA
```

Crie e ative um ambiente virtual e instale as dependências:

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

Copie o modelo de configuração e edite `.env`:

```bash
cp .env.example .env
```

Configure as variáveis:

```env
OPENROUTER_API_KEY=sua_chave_da_api
OPENROUTER_MODEL=openrouter/auto
```

`OPENROUTER_API_KEY` é necessária para usar o chat. `OPENROUTER_MODEL` seleciona o modelo e, se omitida, o app usa `openrouter/auto`. O arquivo `.env` está no `.gitignore`; mantenha sua chave fora do repositório.

## Executar

Com o ambiente virtual ativado, execute na raiz do projeto:

```bash
streamlit run main.py
```

O Streamlit exibirá o endereço local do dashboard. O dashboard pode ser usado sem enviar perguntas ao modelo; para usar o chat, configure uma chave válida do OpenRouter.

## Privacidade e limites

O assistente envia ao OpenRouter o contexto agregado e os resultados das ferramentas, não os registros individuais de clientes. Os cálculos são feitos localmente e respeitam o filtro de categorias. O projeto não contém campos de custo, margem ou vendedor; perguntas que dependam desses dados não podem ser respondidas com precisão.
