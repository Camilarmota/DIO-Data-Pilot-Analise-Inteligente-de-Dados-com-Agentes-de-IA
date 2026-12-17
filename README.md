# Data-Pilot-Analise-Inteligente-de-Dados-com-Agentes-de-IA
Desafio DIO | Santander - Análise de dados e IA

## Executar o dashboard e o chat

Instale as dependências com `pip install -r requirements.txt` e configure no arquivo `.env` da raiz:

```env
OPENROUTER_API_KEY=sua-chave
OPENROUTER_MODEL=openrouter/auto
```

Inicie com `streamlit run main.py`. O chat considera os filtros do dashboard e envia ao OpenRouter apenas indicadores agregados, não os registros individuais de clientes.

Para consultas sobre o produto ou a categoria mais vendidos em um mês, o assistente executa um cálculo local considerando apenas pedidos concluídos.
