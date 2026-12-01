## qual ponto da cadeia atacar em cada região
import numpy as np
import plotly.express as px
import streamlit as st

from utils import NOME_UF, agregar_por_pedido, fmt_pct, preparar_analise

st.set_page_config(page_title="Recomendação por região", layout="wide")
st.title("Qual ponto da cadeia atacar em cada região?")
st.caption("Pergunta 3 · vendedor × transportadora, estado por estado")

_, df_validos, _ = preparar_analise(key_periodo="periodo_recomendacao")

if df_validos.empty:
    st.warning("Sem pedidos com `prazo_valido == 1` no período.")
    st.stop()

if not {"entrega_atrasada", "postagem_atrasada_vendedor"}.issubset(df_validos.columns):
    st.error(
        "Faltam as colunas `entrega_atrasada` ou `postagem_atrasada_vendedor`. "
        "Rode o pipeline.py da Frente 3."
    )
    st.stop()

pedidos = agregar_por_pedido(df_validos)

# Métricas por estado 
resumo = (
    pedidos.groupby("customer_state")
    .agg(
        pedidos=("order_id", "nunique"),
        atraso=("entrega_atrasada", "mean"),
        postagem_atrasada=("postagem_atrasada_vendedor", "mean"),
    )
)

# taxa de "transportadora atrasou" só entre pedidos postados no prazo
sub = pedidos[pedidos["postagem_atrasada_vendedor"] == 0]
transp = (
    sub.groupby("customer_state")["entrega_atrasada"]
    .mean()
    .rename("transportadora_atrasou")
)
resumo = resumo.join(transp)
resumo["transportadora_atrasou"] = resumo["transportadora_atrasou"].fillna(0.0)

# Regra de decisão: maior taxa entre os dois elos
resumo["ponto_de_ataque"] = np.where(
    resumo["postagem_atrasada"] >= resumo["transportadora_atrasou"],
    "Vendedor (postagem)",
    "Transportadora (transporte)",
)

resumo = resumo.sort_values("atraso", ascending=False).reset_index()
resumo["estado"] = resumo["customer_state"].map(NOME_UF).fillna(resumo["customer_state"])

#gráfico comparativo 
st.subheader("Contribuição de cada elo no atraso (top 15 estados)")
plot_df = resumo.head(15).melt(
    id_vars=["customer_state", "estado"],
    value_vars=["postagem_atrasada", "transportadora_atrasou"],
    var_name="origem",
    value_name="taxa",
)
plot_df["origem"] = plot_df["origem"].map(
    {
        "postagem_atrasada": "Vendedor postou atrasado",
        "transportadora_atrasou": "Transportadora atrasou",
    }
)

fig = px.bar(
    plot_df,
    x="taxa",
    y="estado",
    color="origem",
    orientation="h",
    barmode="group",
    labels={"taxa": "Taxa", "estado": "", "origem": "Origem do atraso"},
    color_discrete_map={
        "Vendedor postou atrasado": "#d62728",
        "Transportadora atrasou": "#1f77b4",
    },
)
fig.update_layout(
    yaxis=dict(autorange="reversed"),
    height=560,
    margin=dict(l=10, r=10, t=20, b=10),
    xaxis_tickformat=".0%",
)
st.plotly_chart(fig, use_container_width=True)

# tabela de recomendação 
st.subheader("Recomendação por estado")
tabela = resumo.copy()
tabela["atraso_pct"] = (tabela["atraso"] * 100).round(2)
tabela["postagem_atrasada_pct"] = (tabela["postagem_atrasada"] * 100).round(2)
tabela["transportadora_atrasou_pct"] = (tabela["transportadora_atrasou"] * 100).round(2)

st.dataframe(
    tabela[
        [
            "customer_state", "estado", "pedidos", "atraso_pct",
            "postagem_atrasada_pct", "transportadora_atrasou_pct", "ponto_de_ataque",
        ]
    ].rename(
        columns={
            "customer_state": "UF",
            "estado": "Estado",
            "pedidos": "Pedidos",
            "atraso_pct": "Atraso (%)",
            "postagem_atrasada_pct": "Vendedor atrasou (%)",
            "transportadora_atrasou_pct": "Transportadora atrasou (%)",
            "ponto_de_ataque": "Ponto de ataque",
        }
    ),
    hide_index=True,
    use_container_width=True,
    column_config={
        "Pedidos": st.column_config.NumberColumn(format="%d"),
        "Atraso (%)": st.column_config.NumberColumn(format="%.2f"),
        "Vendedor atrasou (%)": st.column_config.NumberColumn(format="%.2f"),
        "Transportadora atrasou (%)": st.column_config.NumberColumn(format="%.2f"),
    },
)

# recomendação executiva 
st.subheader("Recomendação executiva")
for _, linha in resumo.head(3).iterrows():
    st.markdown(
        f"- **{linha['customer_state']} – {linha['estado']}**: "
        f"taxa de atraso {fmt_pct(linha['atraso'])}; "
        f"vendedor postou atrasado em {fmt_pct(linha['postagem_atrasada'])} dos pedidos; "
        f"transportadora atrasou em {fmt_pct(linha['transportadora_atrasou'])}. "
        f"Atacar primeiro: **{linha['ponto_de_ataque']}**."
    )

st.info(
    "**Regra de decisão:** comparamos, no mesmo estado, a taxa de postagem atrasada "
    "pelo vendedor com a taxa de atraso da transportadora (condicionada a o vendedor "
    "ter postado no prazo). O elo com maior taxa é o primeiro a atacar. "
    "Decisão registrada no Diário da Frente 4."
)