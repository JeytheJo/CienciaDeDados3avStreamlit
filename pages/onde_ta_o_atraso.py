import plotly.express as px
import streamlit as st

from utils import (
    agregar_por_pedido,
    classificar_origem_atraso,
    fmt_dias,
    fmt_pct,
    prazos_disponiveis,
    preparar_analise,
)

st.set_page_config(page_title="Onde está o atraso?", page_icon="", layout="wide")
st.title("Onde está o atraso?")
st.caption("Pergunta 1 · despacho pelo vendedor × transporte até o cliente")

_, df_validos, _ = preparar_analise(key_periodo="periodo_onde")

if df_validos.empty:
    st.warning("Não há pedidos com `prazo_valido == 1` no período filtrado.")
    st.stop()

pedidos = agregar_por_pedido(df_validos)

st.subheader("Decomposição do tempo entre compra e entrega")
prazos = prazos_disponiveis(pedidos)

if prazos:
    medias = pedidos[prazos].mean().dropna()
    if not medias.empty:
        fig = px.bar(
            x=medias.values,
            y=medias.index,
            orientation="h",
            labels={"x": "média (dias)", "y": "prazo"},
            text=[f"{v:.1f}".replace(".", ",") for v in medias.values],
            color=medias.values,
            color_continuous_scale="Blues",
        )
        fig.update_traces(textposition="outside")
        fig.update_layout(
            coloraxis_showscale=False,
            height=380,
            margin=dict(l=10, r=40, t=10, b=10),
        )
        st.plotly_chart(fig, use_container_width=True)
        st.caption(
            "Se `purchase_ate_approve_dias` + `approve_ate_carrier_dias` + "
            "`carrier_ate_deliver_dias` ≈ `purchase_ate_deliver_dias`, o caminho "
            "está completo. A distância entre essas colunas mostra o gargalo."
        )

st.subheader("Atribuição dos atrasos")

atrasados = pedidos[pedidos["entrega_atrasada"] == 1]
if atrasados.empty:
    st.success("Nenhum pedido atrasado no período filtrado. 🎉")
    st.stop()

categoria = classificar_origem_atraso(atrasados).value_counts().reset_index()
categoria.columns = ["origem", "pedidos"]
categoria["pct"] = categoria["pedidos"] / categoria["pedidos"].sum()

col_pizza, col_metricas = st.columns([3, 2])

with col_pizza:
    fig = px.pie(
        categoria,
        values="pedidos",
        names="origem",
        hole=0.45,
        title=f"Entre {len(atrasados):,} pedidos atrasados".replace(",", "."),
        color="origem",
        color_discrete_map={
            "Vendedor postou atrasado": "#d62728",
            "Transportadora atrasou": "#1f77b4",
            "Indefinido": "#999999",
        },
    )
    st.plotly_chart(fig, use_container_width=True)

with col_metricas:
    vendedor = categoria.loc[categoria["origem"] == "Vendedor postou atrasado", "pct"]
    transp = categoria.loc[categoria["origem"] == "Transportadora atrasou", "pct"]
    st.metric(
        "Vendedor postou atrasado",
        fmt_pct(vendedor.iloc[0] if not vendedor.empty else 0.0),
        help="Pedidos em que `order_delivered_carrier_date` passou do `shipping_limit_date`.",
    )
    st.metric(
        "Transportadora atrasou",
        fmt_pct(transp.iloc[0] if not transp.empty else 0.0),
        help="Pedidos em que o vendedor postou no prazo e a entrega ainda passou do prazo estimado.",
    )
    if "approve_ate_carrier_dias" in pedidos.columns:
        st.metric(
            "Tempo médio até a transportadora",
            fmt_dias(pedidos["approve_ate_carrier_dias"].mean()),
        )
    if "carrier_ate_deliver_dias" in pedidos.columns:
        st.metric(
            "Tempo médio da transportadora",
            fmt_dias(pedidos["carrier_ate_deliver_dias"].mean()),
        )

st.caption(
    "`Vendedor postou atrasado` e `Transportadora atrasou` são **exclusivos**: "
    "o segundo só conta pedidos em que `postagem_atrasada_vendedor == 0`. "
    "Taxas calculadas **por pedido** (`order_id`), não por item."
)