import os
from typing import Iterable

import numpy as np
import pandas as pd
import streamlit as st

CAMINHO_PADRAO = "tabela_analitica.csv"

COLUNAS_DATA = [
    "order_purchase_timestamp",
    "order_approved_at",
    "shipping_limit_date",
    "order_delivered_carrier_date",
    "order_delivered_customer_date",
    "order_estimated_delivery_date",]
    
COLUNAS_OBRIGATORIAS = [
    "order_id",
    "order_item_id",
    "customer_state",
    "seller_state",
    "order_purchase_timestamp",
    "order_estimated_delivery_date",
    "entrega_atrasada",
    "postagem_atrasada_vendedor",
    "prazo_valido",]
    
PRAZOS_DIAS = [
    "purchase_ate_approve_dias",
    "approve_ate_carrier_dias",
    "carrier_ate_deliver_dias",
    "purchase_ate_deliver_dias",
    "shipping_limit_ate_carrier_dias",]
    
NOME_UF = {
    "AC": "Acre", "AL": "Alagoas", "AM": "Amazonas", "AP": "Amapá",
    "BA": "Bahia", "CE": "Ceará", "DF": "Distrito Federal", "ES": "Espírito Santo",
    "GO": "Goiás", "MA": "Maranhão", "MG": "Minas Gerais", "MS": "Mato Grosso do Sul",
    "MT": "Mato Grosso", "PA": "Pará", "PB": "Paraíba", "PE": "Pernambuco",
    "PI": "Piauí", "PR": "Paraná", "RJ": "Rio de Janeiro", "RN": "Rio Grande do Norte",
    "RO": "Rondônia", "RR": "Roraima", "RS": "Rio Grande do Sul", "SC": "Santa Catarina",
    "SE": "Sergipe", "SP": "São Paulo", "TO": "Tocantins",}


@st.cache_data(show_spinner="Carregando tabela_analitica.csv...")
def carregar_tabela(caminho: str = CAMINHO_PADRAO) -> pd.DataFrame:
    if not os.path.exists(caminho):
        raise FileNotFoundError(
            f"'{caminho}' não encontrado. Coloque o arquivo na mesma pasta do app "
            f"(gerado por: python pipeline.py --saida tabela_analitica.csv)."
        )
    df = pd.read_csv(caminho, low_memory=False)
    for coluna in COLUNAS_DATA:
        if coluna in df.columns:
            df[coluna] = pd.to_datetime(df[coluna], errors="coerce")
    return df


def colunas_faltando(
    df: pd.DataFrame, exigidas: Iterable[str] = COLUNAS_OBRIGATORIAS
) -> list[str]:
    return [c for c in exigidas if c not in df.columns]


def prazos_disponiveis(df: pd.DataFrame) -> list[str]:
    return [c for c in PRAZOS_DIAS if c in df.columns]


# filtros
def filtrar_prazo_valido(df: pd.DataFrame) -> pd.DataFrame:
    """Só pedidos com prazo_valido = 1 entram nas análises de atraso."""
    if "prazo_valido" not in df.columns:
        return df.copy()
    return df[df["prazo_valido"] == 1].copy()


def filtro_periodo(df: pd.DataFrame, key: str = "periodo"):
    """date_input no sidebar. Retorna (df filtrado, (inicio, fim))."""
    datas = df["order_purchase_timestamp"].dropna()
    if datas.empty:
        return df, (None, None)

    data_min, data_max = datas.min().date(), datas.max().date()
    intervalo = st.sidebar.date_input(
        "Período da compra",
        value=(data_min, data_max),
        min_value=data_min,
        max_value=data_max,
        key=key,
    )
    if isinstance(intervalo, tuple) and len(intervalo) == 2:
        inicio, fim = intervalo
    else:
        inicio, fim = data_min, data_max

    mascara = (df["order_purchase_timestamp"].dt.date >= inicio) & (
        df["order_purchase_timestamp"].dt.date <= fim
    )
    return df[mascara], (inicio, fim)


def preparar_analise(caminho: str = CAMINHO_PADRAO, key_periodo: str = "periodo"):
    """Pipeline padrão de qualquer página: carrega, filtra período, filtra válidos."""
    df = carregar_tabela(caminho)
    df, intervalo = filtro_periodo(df, key=key_periodo)
    df_validos = filtrar_prazo_valido(df)
    return df, df_validos, intervalo


def agregar_por_pedido(df: pd.DataFrame) -> pd.DataFrame:
    
    if "order_id" not in df.columns:
        return df.copy()

    aggs = {}
    for col in df.columns:
        if col == "order_id":
            continue
        if col in {"entrega_atrasada", "postagem_atrasada_vendedor", "prazo_valido",
                   "outlier_transporte", "outlier_total", "outlier_postagem"}:
            aggs[col] = "max"
        elif col in prazos_disponiveis(df):
            aggs[col] = "mean"
        elif col in {"customer_state", "seller_state"}:
            aggs[col] = "first"

    if not aggs:
        return df.groupby("order_id", as_index=False).first()

    return df.groupby("order_id", as_index=False).agg(aggs)



def classificar_origem_atraso(df: pd.DataFrame) -> pd.Series:
    """Entre pedidos atrasados, classifica a origem predominante do atraso.

    - 'Sem atraso'                 : entrega_atrasada == 0
    - 'Vendedor postou atrasado'   : postagem_atrasada_vendedor == 1
    - 'Transportadora atrasou'     : postou no prazo e a entrega passou do estimado
    """
    if not {"entrega_atrasada", "postagem_atrasada_vendedor"}.issubset(df.columns):
        return pd.Series(["Indefinido"] * len(df), index=df.index)

    categoria = np.select(
        [
            df["entrega_atrasada"].fillna(0).eq(0),
            df["postagem_atrasada_vendedor"].fillna(0).eq(1),
        ],
        ["Sem atraso", "Vendedor postou atrasado"],
        default="Transportadora atrasou",
    )
    return pd.Series(categoria, index=df.index)


def fmt_pct(x, casas: int = 1) -> str:
    if x is None or pd.isna(x):
        return "–"
    return f"{x * 100:.{casas}f}%".replace(".", ",")


def fmt_dias(x, casas: int = 1) -> str:
    if x is None or pd.isna(x):
        return "–"
    return f"{x:.{casas}f} dias".replace(".", ",")