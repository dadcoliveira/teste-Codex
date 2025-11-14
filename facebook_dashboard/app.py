"""Streamlit dashboard for Facebook Ads conversion and messaging campaigns."""
from __future__ import annotations

from datetime import datetime
from typing import List

import pandas as pd
import streamlit as st

from .config import DashboardConfig
from .data_processing import (
    compute_totals,
    format_currency,
    format_date_range,
    group_by_campaign,
    normalize_insights,
    time_series,
)
from .facebook_client import FacebookInsightsClient

DEFAULT_FIELDS: List[str] = [
    "campaign_name",
    "date_start",
    "date_stop",
    "spend",
    "impressions",
    "clicks",
    "cpc",
    "cpm",
    "ctr",
    "actions",
]


@st.cache_data(show_spinner=False)
def _load_data(
    config: DashboardConfig,
    since: datetime,
    until: datetime,
) -> pd.DataFrame:
    client = FacebookInsightsClient(config)
    insights = client.fetch_insights(
        fields=DEFAULT_FIELDS,
        time_range={"since": since.strftime("%Y-%m-%d"), "until": until.strftime("%Y-%m-%d")},
    )
    return normalize_insights(insights)


def render_dashboard() -> None:
    """Render the Streamlit dashboard."""

    st.set_page_config(page_title="Facebook Ads Dashboard", layout="wide")
    st.title("Facebook Ads Dashboard")
    st.caption(
        "Acompanhamento automatizado de campanhas de conversão e mensagens (Direct e WhatsApp)."
    )

    with st.sidebar:
        st.header("Configurações")
        try:
            config = DashboardConfig.from_env()
        except RuntimeError as err:
            st.error(str(err))
            st.stop()

        since = st.date_input("Data inicial", value=config.default_since or datetime.today())
        until = st.date_input("Data final", value=config.default_until or datetime.today())
        if since > until:
            st.error("A data inicial deve ser anterior à data final.")
            st.stop()

    df = _load_data(config, datetime.combine(since, datetime.min.time()), datetime.combine(until, datetime.min.time()))

    if df.empty:
        st.warning("Nenhum dado encontrado para o período selecionado.")
        st.stop()

    totals = compute_totals(df)

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Investimento", format_currency(totals.spend))
    col2.metric("Conversas iniciadas", totals.messaging_conversations)
    col3.metric("Conversões", totals.conversions)
    col4.metric("Custo por Conversa", format_currency(totals.cost_per_messaging_conversation))

    st.markdown("---")
    st.subheader("Desempenho por campanha")
    campaign_df = group_by_campaign(df)
    st.dataframe(
        campaign_df,
        use_container_width=True,
        hide_index=True,
    )

    st.markdown("---")
    st.subheader("Evolução diária")
    metric_option = st.selectbox(
        "Métrica",
        options={
            "Investimento": "spend",
            "Conversas iniciadas": "messaging_conversations_started",
            "Conversões": "conversions",
            "Cliques": "clicks",
        },
    )

    series = time_series(df, metric_option)
    st.line_chart(series.set_index("date"))

    st.caption(
        f"Período analisado: {format_date_range(df['date_start'].min(), df['date_stop'].max())}"
    )


if __name__ == "__main__":
    render_dashboard()
