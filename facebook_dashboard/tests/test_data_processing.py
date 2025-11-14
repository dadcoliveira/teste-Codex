import pytest

pd = pytest.importorskip("pandas")

from facebook_dashboard.data_processing import (
    MetricTotals,
    compute_totals,
    group_by_campaign,
    normalize_insights,
    time_series,
)


def sample_insights():
    return [
        {
            "campaign_name": "Campanha Conversão",
            "date_start": "2024-05-01",
            "date_stop": "2024-05-01",
            "spend": "120.50",
            "impressions": "1000",
            "clicks": "120",
            "actions": [
                {"action_type": "omni_event:MessagingConversationStarted", "value": "20"},
                {"action_type": "offsite_conversion.fb_pixel_purchase", "value": "5"},
            ],
        },
        {
            "campaign_name": "Campanha Leads",
            "date_start": "2024-05-02",
            "date_stop": "2024-05-02",
            "spend": "80.00",
            "impressions": "800",
            "clicks": "90",
            "actions": [
                {"action_type": "omni_event:MessagingConversationStarted", "value": "15"},
                {"action_type": "offsite_conversion.fb_pixel_purchase", "value": "3"},
            ],
        },
    ]


def test_normalize_insights_creates_dataframe():
    df = normalize_insights(sample_insights())
    assert not df.empty
    assert set(["campaign_name", "spend", "messaging_conversations_started", "conversions"]).issubset(df.columns)


def test_compute_totals():
    df = normalize_insights(sample_insights())
    totals = compute_totals(df)
    assert isinstance(totals, MetricTotals)
    assert totals.spend == 200.5
    assert totals.messaging_conversations == 35
    assert totals.conversions == 8


def test_group_by_campaign():
    df = normalize_insights(sample_insights())
    grouped = group_by_campaign(df)
    assert len(grouped) == 2
    assert "cost_per_conversion" in grouped.columns


def test_time_series_returns_daily_aggregation():
    df = normalize_insights(sample_insights())
    ts = time_series(df, "spend")
    assert list(ts.columns) == ["date", "spend"]
    assert len(ts) == 2

