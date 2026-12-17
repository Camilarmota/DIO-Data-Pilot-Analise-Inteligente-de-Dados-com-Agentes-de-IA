from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from src.llm import LLMError, ask_openrouter
from src.metrics import (
    average_revenue_per_client,
    average_ticket_value,
    monthly_revenue,
    top_cities_by_revenue,
    total_orders,
    total_revenue,
)

DATA_FILE = Path(__file__).resolve().parents[1] / "data_processed" / "sales_clean.csv"


@st.cache_data
def load_data() -> pd.DataFrame:
    return pd.read_csv(DATA_FILE, sep=";", decimal=",")

def main() -> pd.DataFrame:
    st.set_page_config(
        page_title="DataPilot",
        page_icon=":material/analytics:",
        layout="wide",
    )

    df = load_data()

    with st.sidebar:
        st.subheader(":material/tune: Controle")
        st.caption("Filtre a visualização")
        categories = st.pills(
            "Categorias",
            sorted(df["categoria"].unique()),
            selection_mode="multi",
            width="stretch",
            key="categories",
        )

    filtered_df = df[df["categoria"].isin(categories)] if categories else df

    data = monthly_revenue(filtered_df)

    with st.container(horizontal=True, horizontal_alignment="distribute", vertical_alignment="center"):
        with st.container(gap="xxsmall"):
            st.title(":material/space_dashboard: :violet[DataPilot]", anchor=False)
            st.caption("Visão consolidada das vendas por categoria e período.")
        st.badge("Painel de vendas", icon=":material/space_dashboard:", color="violet")

    st.space("small")

    revenue_panel, secondary_panel = st.columns([1.65, 1])
    revenue_panel.metric(
        ":violet-badge[:material/paid: Receita total]",
        f"R$ {total_revenue(filtered_df):,.2f}",
        border=True,
        height=300,
        chart_data=data["receita"],
        chart_type="area",
        delta_color="violet",
    )
    with secondary_panel:
        st.metric(
            ":blue-badge[:material/receipt_long: Pedidos]",
            total_orders(filtered_df),
            border=True,
            height=88,
        )
        st.metric(
            ":green-badge[:material/analytics: Ticket médio]",
            f"R$ {average_ticket_value(filtered_df):,.2f}",
            border=True,
            height=88,
        )
        st.metric(
            ":violet-badge[:material/group: Receita média por cliente]",
            f"R$ {average_revenue_per_client(filtered_df):,.2f}",
            border=True,
            height=88,
        )

    st.space("small")

    fig = px.line(data, x="mes", y="receita", markers=True)
    fig.update_traces(
        line={"color": "#cba6f7", "width": 3},
        marker={"color": "#b4befe", "size": 7},
        fill="tozeroy",
        fillcolor="rgba(203, 166, 247, 0.08)",
    )
    fig.update_layout(
        height=380,
        margin={"l": 20, "r": 20, "t": 20, "b": 16},
        hovermode="x unified",
        xaxis_title=None,
        yaxis_title=None,
    )
    fig.update_yaxes(tickprefix="R$ ", tickformat="~s")

    with st.container(border=True):
        with st.container(horizontal=True, horizontal_alignment="distribute", vertical_alignment="center"):
            st.subheader(":material/show_chart: Receita por mês")
            st.badge("Mensal", color="blue")
        st.plotly_chart(
            fig,
            width="stretch",
            config={"displayModeBar": False, "scrollZoom": False},
        )

    city_data = top_cities_by_revenue(filtered_df)
    with st.container(border=True):
        with st.container(horizontal=True, horizontal_alignment="distribute", vertical_alignment="center"):
            st.subheader(":material/location_city: Cinco cidades com maior receita")
            st.badge("Top 5", color="violet")
        if city_data.empty:
            st.info("Não há vendas concluídas para exibir por cidade.")
        else:
            city_fig = px.bar(
                city_data,
                x="receita",
                y="cidade",
                orientation="h",
            )
            city_fig.update_traces(
                marker={"color": "#cba6f7"},
                hovertemplate="%{y}<br>Receita: R$ %{x:,.2f}<extra></extra>",
            )
            city_fig.update_layout(
                height=340,
                margin={"l": 20, "r": 20, "t": 20, "b": 16},
                xaxis_title=None,
                yaxis_title=None,
            )
            city_fig.update_xaxes(tickprefix="R$ ", tickformat="~s")
            city_fig.update_yaxes(autorange="reversed")
            st.plotly_chart(
                city_fig,
                width="stretch",
                config={"displayModeBar": False, "scrollZoom": False},
            )

    return filtered_df


def data_chat(df: pd.DataFrame) -> None:
    st.markdown(
        """
        <style>
        [data-testid="stChatMessage"] p { font-size: 1.15rem; line-height: 1.7; }
        [data-testid="stChatInput"] textarea { font-size: 1.1rem; }
        </style>
        """,
        unsafe_allow_html=True,
    )
    st.title(":material/forum: :violet[Converse com os dados]", anchor=False)
    st.caption("Pergunte sobre os indicadores calculados no painel.")

    messages = st.session_state.setdefault("data_chat_messages", [])
    for message in messages:
        with st.chat_message(message["role"], avatar=message.get("avatar")):
            st.write(message["content"])

    if question := st.chat_input("Faça uma pergunta sobre os dados", submit_mode="disable"):
        messages.append({"role": "user", "content": question})
        with st.chat_message("user"):
            st.write(question)

        with st.chat_message("assistant", avatar=":material/robot_2:"):
            with st.spinner("Consultando os dados..."):
                try:
                    answer = ask_openrouter(question, df, messages[:-1])
                except LLMError as error:
                    st.error(str(error))
                else:
                    st.write(answer)
                    messages.append(
                        {
                            "role": "assistant",
                            "content": answer,
                            "avatar": ":material/robot_2:",
                        }
                    )

if __name__ == "__main__":
    data_chat(main())