# Data-Pilot-Analise-Inteligente-de-Dados-com-Agentes-de-IA
Desafio DIO | Santander - Análise de dados e IA

## Executar o dashboard e o chat

Instale as dependências com `pip install -r requirements.txt` e configure no arquivo `.env` da raiz:

```env
OPENROUTER_API_KEY=sua-chave
OPENROUTER_MODEL=openrouter/auto
```

Inicie com `streamlit run main.py`. O chat considera os filtros do dashboard e envia ao OpenRouter apenas indicadores agregados, não os registros individuais de clientes.

O dashboard exibe receita média por cliente e as cinco cidades com maior receita. O assistente oferece indicadores gerais, receita mensal, taxa de cancelamento, ranking mensal de produtos/categorias e resumo por intervalo de datas (`YYYY-MM-DD`). Os cálculos locais respeitam os filtros do dashboard; métricas de vendas consideram pedidos concluídos e a taxa de cancelamento considera todos os pedidos filtrados.
