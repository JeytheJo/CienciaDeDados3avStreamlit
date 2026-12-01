##atrasos por estado do cliente.
import plotly.express as px
import streamlit as st

from utils import NOME_UF, agregar_por_pedido, preparar_analise

st.set_page_config(page_title="Atrasos por estado", page_icon="🗺️", layout="wide")
st.title(" Atrasos por estado")
st.caption("Pergunta 2 · estados que mais sofrem com entregas atrasadas")

_, df_validos, _ = preparar_analise(key_periodo="periodo_estado")

if df_validos.empty:
    st.warning("Sem pedidos com `prazo_valido == 1` no período.")
    st.stop()

pedidos = agregar_por_pedido(df_validos)

# ranking por UF do cliente 
agg = {
    "pedidos": ("order_id", "nunique"),
    "taxa_atraso": ("entrega_atrasada", "mean"),
    "taxa_postagem_atrasada": ("postagem_atrasada_vendedor", "mean"),
}
if "carrier_ate_deliver_dias" in pedidos.columns:
    agg["dias_transporte"] = ("carrier_ate_deliver_dias", "mean")

resumo = (
    pedidos.groupby("customer_state").agg(**agg)
    .sort_values("taxa_atraso", ascending=False)
    .reset_index()
)
resumo["estado"] = resumo["customer_state"].map(NOME_UF).fillna(resumo["customer_state"])

#  gráfico top 15 
top = resumo.head(15).copy()
fig = px.bar(
    top,
    x="taxa_atraso",
    y="estado",
    orientation="h",
    text=top["taxa_atraso"].map(lambda v: f"{v*100:.1f}%".replace(".", ",")),
    labels={"taxa_atraso": "Taxa de atraso", "estado": ""},
    title="Top 15 estados com maior taxa de atraso (por pedido)",
    color="taxa_atraso",
    color_continuous_scale="Reds",
)
fig.update_layout(
    yaxis=dict(autorange="reversed"),
    coloraxis_showscale=False,
    height=520,
    margin=dict(l=10, r=10, t=40, b=10),
    xaxis_tickformat=".0%",
)
st.plotly_chart(fig, use_container_width=True)

# Tabela completa 
st.subheader("Ranking completo (27 UFs)")
tabela = resumo.copy()
tabela["taxa_atraso_pct"] = (tabela["taxa_atraso"] * 100).round(2)
tabela["taxa_postagem_atrasada_pct"] = (tabela["taxa_postagem_atrasada"] * 100).round(2)

colunas = ["customer_state", "estado", "pedidos", "taxa_atraso_pct", "taxa_postagem_atrasada_pct"]
if "dias_transporte" in tabela.columns:
    colunas.append("dias_transporte")

st.dataframe(
    tabela[colunas].rename(
        columns={
            "customer_state": "UF",
            "estado": "Estado",
            "pedidos": "Pedidos",
            "taxa_atraso_pct": "Atraso (%)",
            "taxa_postagem_atrasada_pct": "Postagem atrasada (%)",
            "dias_transporte": "Transporte (dias)",
        }
    ),
    hide_index=True,
    use_container_width=True,
    column_config={
        "Pedidos": st.column_config.NumberColumn(format="%d"),
        "Atraso (%)": st.column_config.NumberColumn(format="%.2f"),
        "Postagem atrasada (%)": st.column_config.NumberColumn(format="%.2f"),
        "Transporte (dias)": st.column_config.NumberColumn(format="%.1f"),
    },
)

st.caption(
    "`Atraso` = proporção de pedidos com `entrega_atrasada == 1` no estado do cliente. "
    "`Postagem atrasada` = proporção de pedidos com `postagem_atrasada_vendedor == 1`. "
    "`Transporte` = média de `carrier_ate_deliver_dias`. **Agregação por pedido.**"
)