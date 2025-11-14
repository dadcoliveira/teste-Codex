"""Utilities to transform Facebook insights data into dashboard-friendly tables."""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime
from typing import Iterable, List, Mapping, MutableMapping

import pandas as pd

Insights = Iterable[Mapping[str, object]]


@dataclass
class MetricTotals:
    spend: float
    impressions: int
    clicks: int
    messaging_conversations: int
    conversions: int
    cost_per_messaging_conversation: float
    cost_per_conversion: float


def normalize_insights(raw_insights: Insights) -> pd.DataFrame:
    """Convert Facebook API payload into a normalized DataFrame."""

    rows: List[MutableMapping[str, object]] = []
    for entry in raw_insights:
        row: MutableMapping[str, object] = defaultdict(lambda: 0)
        row.update(entry)
        row["date_start"] = pd.to_datetime(row.get("date_start"))
        row["date_stop"] = pd.to_datetime(row.get("date_stop"))
        for numeric_field in [
            "spend",
            "impressions",
            "clicks",
            "cpc",
            "cpm",
            "ctr",
        ]:
            if numeric_field in row:
                row[numeric_field] = float(row[numeric_field])
        actions = entry.get("actions") or []
        action_counts = {a.get("action_type"): int(float(a.get("value", 0))) for a in actions}
        row["messaging_conversations_started"] = action_counts.get(
            "omni_event:MessagingConversationStarted", 0
        )
        row["conversions"] = action_counts.get("offsite_conversion.fb_pixel_purchase", 0)
        rows.append(row)

    df = pd.DataFrame(rows)
    if not df.empty:
        df = df.fillna(0)
        df["spend"] = df["spend"].astype(float)
        df["impressions"] = df["impressions"].astype(int)
        df["clicks"] = df["clicks"].astype(int)
        df["messaging_conversations_started"] = df["messaging_conversations_started"].astype(int)
        df["conversions"] = df["conversions"].astype(int)
    return df


def compute_totals(df: pd.DataFrame) -> MetricTotals:
    """Compute aggregate metrics from the insights DataFrame."""

    if df.empty:
        return MetricTotals(0, 0, 0, 0, 0, 0.0, 0.0)

    spend = float(df["spend"].sum())
    impressions = int(df["impressions"].sum())
    clicks = int(df["clicks"].sum())
    messaging = int(df["messaging_conversations_started"].sum())
    conversions = int(df["conversions"].sum())
    cost_per_messaging = spend / messaging if messaging else 0.0
    cost_per_conversion = spend / conversions if conversions else 0.0
    return MetricTotals(
        spend=spend,
        impressions=impressions,
        clicks=clicks,
        messaging_conversations=messaging,
        conversions=conversions,
        cost_per_messaging_conversation=cost_per_messaging,
        cost_per_conversion=cost_per_conversion,
    )


def group_by_campaign(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate metrics by campaign name."""

    if df.empty:
        return df
    grouped = (
        df.groupby("campaign_name")
        .agg(
            spend=("spend", "sum"),
            impressions=("impressions", "sum"),
            clicks=("clicks", "sum"),
            messaging_conversations=("messaging_conversations_started", "sum"),
            conversions=("conversions", "sum"),
        )
        .reset_index()
    )
    grouped["cpm"] = grouped["spend"] / grouped["impressions"] * 1000
    grouped["ctr"] = grouped["clicks"] / grouped["impressions"]
    grouped["cpc"] = grouped["spend"] / grouped["clicks"]
    grouped["cost_per_messaging_conversation"] = grouped["spend"] / grouped[
        "messaging_conversations"
    ]
    grouped["cost_per_conversion"] = grouped["spend"] / grouped["conversions"]
    grouped = grouped.replace([pd.NA, pd.NaT, float("inf")], 0).fillna(0)
    return grouped


def time_series(df: pd.DataFrame, column: str, freq: str = "D") -> pd.DataFrame:
    """Generate a time series for the selected metric."""

    if df.empty:
        return pd.DataFrame(columns=["date", column])
    ts = (
        df.set_index("date_start")
        .resample(freq)[column]
        .sum()
        .reset_index()
        .rename(columns={"date_start": "date"})
    )
    return ts


def format_currency(value: float, currency: str = "BRL") -> str:
    """Format monetary values for display."""

    return f"{value:,.2f} {currency}"


def format_date_range(since: datetime, until: datetime) -> str:
    """Format a date range for subtitles."""

    return f"{since:%d/%m/%Y} — {until:%d/%m/%Y}"


__all__ = [
    "MetricTotals",
    "normalize_insights",
    "compute_totals",
    "group_by_campaign",
    "time_series",
    "format_currency",
    "format_date_range",
]
