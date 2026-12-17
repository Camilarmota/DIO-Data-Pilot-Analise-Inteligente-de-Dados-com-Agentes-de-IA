from decimal import Decimal
import pandas as pd

def completed_orders(df: pd.DataFrame) -> pd.DataFrame:
    return df[df["status"] == "concluido"].copy()

def total_revenue(df: pd.DataFrame) -> Decimal:
    validos = completed_orders(df)
    return Decimal(validos["receita"].sum())

def total_orders(df: pd.DataFrame) -> int:
    return completed_orders(df)["pedido_id"].nunique()

def products_sold(df: pd.DataFrame) -> int:
    return int(completed_orders(df)["quantidade"].sum())

def unique_clients(df: pd.DataFrame) -> int:
    return completed_orders(df)["cliente_id"].nunique()

def average_ticket_value(df: pd.DataFrame) -> Decimal:
    orders = total_orders(df)
    if orders == 0:
        return Decimal(0)
    return total_revenue(df) / orders

def monthly_revenue(df: pd.DataFrame) -> pd.DataFrame:
    validos = completed_orders(df).dropna(subset=["data"]).copy()
    validos["mes"] = pd.to_datetime(validos["data"]).dt.to_period("M").dt.to_timestamp()
    return validos.groupby("mes", as_index=False)["receita"].sum()

def top_in_month(
    df: pd.DataFrame,
    year: int,
    month: int,
    by: str = "produto",
    criterion: str = "quantidade",
) -> dict:
    if by not in ("produto", "categoria"):
        return {"erro": "'by' deve ser 'produto' ou 'categoria'."}
    if criterion not in ("quantidade", "receita"):
        return {"erro": "'criterion' deve ser 'quantidade' ou 'receita'."}

    vendas = completed_orders(df).copy()
    vendas["data"] = pd.to_datetime(vendas["data"], errors="coerce")
    vendas = vendas.dropna(subset=["data"])
    do_mes = vendas[(vendas["data"].dt.year == year) & (vendas["data"].dt.month == month)]

    if do_mes.empty:
        return {"erro": f"Não há vendas concluídas em {month:02d}/{year}."}

    ranking = (
        do_mes.groupby(by)[["quantidade", "receita"]]
        .sum()
        .sort_values(criterion, ascending=False)
    )
    vencedor = ranking.index[0]
    return {
        "periodo": f"{month:02d}/{year}",
        by: vencedor,
        "quantidade": int(ranking.loc[vencedor, "quantidade"]),
        "receita": round(float(ranking.loc[vencedor, "receita"]), 2),
        "criterio": criterion,
    }