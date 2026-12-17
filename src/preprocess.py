import os
import pandas as pd

# ==========================================
# 1. Extração (Extract / Data Ingestion)
# ==========================================

df = pd.read_csv("data/sales.csv")

print("--- Diagnóstico Inicial ---")
print(df.head())
print(df.shape)
print(df.dtypes)
print("-" * 30)

# ==========================================
# 2. Transformação (Transform / Data prep)
# ==========================================

# O argumento errors="coerce" transforma datas inválidas em nulo (NaT)
df["data"] = pd.to_datetime(df["data"], errors="coerce")

# Criação de feature (variável): extrai o período de ano-mês (ex: 2026-07)
df["mes"] = df["data"].dt.to_period("M").astype(str)

# Padronização de texto: remove espaços em branco extras e padroniza em minúsculas
df["status"] = df["status"].str.strip().str.lower()

# Limpeza de dados: remove linhas idênticas duplicadas
df = df.drop_duplicates()

df['receita'] = df['quantidade'] * df['preco_unitario']

# ==========================================
# 3. CARREGAMENTO (Load / Data Export)
# ==========================================

# Cria a pasta de saída caso ela não exista
os.makedirs("data_processed", exist_ok=True)

# Salva o DataFrame limpo em um novo arquivo CSV
# index=False evita que o pandas crie uma coluna extra de números sem nome
df.to_csv("data_processed/sales_clean.csv", index=False, decimal=",", sep=";")
print("\n[Sucesso] O dado limpo foi salvo em 'data_processed/sales_clean.csv'")