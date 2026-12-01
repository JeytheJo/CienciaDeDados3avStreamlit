import streamlit as st

from utils import (
    agregar_por_pedido,
    carregar_tabela,
    colunas_faltando,
    filtro_periodo,
    fmt_pct,
)

st.set_page_config(
    page_title="Olist · Briefing 1 (Logística)",
    page_icon="🚚",
    layout="wide",
)

st.title("Olist · Onde está o atraso?")
st.caption("Briefing 1 · Diretoria de Logística · Painel da Frente 4")

# carga + validação 
try:
    df = carregar_tabela()
except FileNotFoundError as erro:
    st.error(str(erro))
    st.stop()

faltando = colunas_faltando(df)
if faltando:
    st.error(
        "A `tabela_analitica.csv` não tem as colunas esperadas pelo painel: **"
        + "**, **".join(faltando)
        + "**. Rode o `pipeline.py` da Frente 3 para gerar a versão mais recente."
    )
    st.stop()

#  filtro (vale para todas as páginas)
df_filtrado, (inicio, fim) = filtro_periodo(df, key="periodo_home")
if inicio:
    st.caption(
        f"Período: **{inicio:%d/%m/%Y} a {fim:%d/%m/%Y}** · "
        f"{len(df_filtrado):,} itens de pedido".replace(",", ".")
    )

#  KPIs
pedidos = agregar_por_pedido(df_filtrado)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Pedidos analisados", f"{len(pedidos):,}".replace(",", "."))
c2.metric(
    "Pedidos com prazo válido",
    fmt_pct(pedidos["prazo_valido"].mean()),
)
c3.metric(
    "Taxa de atraso (por pedido)",
    fmt_pct(pedidos["entrega_atrasada"].mean()),
)
c4.metric(
    "Postagem atrasada pelo vendedor",
    fmt_pct(pedidos["postagem_atrasada_vendedor"].mean()),
)

# mapa das páginas 
st.markdown("---")
st.subheader("As perguntas do Briefing 1")

col_a, col_b, col_c = st.columns(3)
with col_a:
    st.markdown(
        "#### 1. Onde está o atraso?\n"
        "No despacho do vendedor ou no transporte até o cliente.\n"
    )
with col_b:
    st.markdown(
        "#### 2. Quais estados mais sofrem?\n"
        "Ranking de taxa de atraso por UF do cliente.\n"
    )
with col_c:
    st.markdown(
        "#### 3. Qual ponto atacar por região?\n"
        "Recomendação do elo (vendedor × transportadora) a priorizar em cada UF.\n"
    )

st.markdown(
    """
---
**Fonte:** `tabela_analitica.csv` (112.650 linhas × 43 colunas; assinatura `840919412302`),
gerada pelo `pipeline.py` da Frente 3. O painel **não refaz tratamento**: só lê, agrega
por pedido e mostra. Regra herdada da Frente 1: toda métrica de prazo usa `prazo_valido == 1`.
"""
)