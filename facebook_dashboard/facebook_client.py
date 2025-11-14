"""Client helpers for the Facebook Marketing API."""
from __future__ import annotations

from datetime import date
from typing import Iterable, List, Mapping, MutableMapping, Optional

import requests

from .config import DashboardConfig

Insights = List[MutableMapping[str, object]]


class FacebookInsightsClient:
    """Simple wrapper around the Marketing API insights endpoint."""

    def __init__(self, config: DashboardConfig) -> None:
        self._config = config

    def fetch_insights(
        self,
        fields: Iterable[str],
        breakdowns: Optional[Iterable[str]] = None,
        time_range: Optional[Mapping[str, str]] = None,
        level: str = "campaign",
        filtering: Optional[Iterable[Mapping[str, object]]] = None,
    ) -> Insights:
        """Fetch insights data from the Marketing API.

        Parameters
        ----------
        fields:
            Metrics to collect.
        breakdowns:
            Optional breakdowns (e.g. ``["publisher_platform"]``).
        time_range:
            ``{"since": "YYYY-MM-DD", "until": "YYYY-MM-DD"}``.
        level:
            Aggregation level, defaults to ``"campaign"``.
        filtering:
            Optional API filters.
        """

        params = {
            "fields": ",".join(fields),
            "level": level,
            "access_token": self._config.access_token,
            "time_increment": 1,
            "time_range": time_range
            or _default_time_range(
                self._config.default_since, self._config.default_until
            ),
        }
        if breakdowns:
            params["breakdowns"] = ",".join(breakdowns)
        if filtering:
            params["filtering"] = filtering

        url = (
            f"https://graph.facebook.com/{self._config.api_version}/"
            f"act_{self._config.account_id}/insights"
        )
        response = requests.get(url, params=params, timeout=30)
        response.raise_for_status()
        payload = response.json()
        data = payload.get("data", [])
        if not isinstance(data, list):
            raise ValueError("Unexpected response structure from Facebook API")
        return data  # type: ignore[return-value]


def _default_time_range(since: Optional[date], until: Optional[date]) -> Mapping[str, str]:
    today = date.today()
    start_date = since or today.replace(day=1)
    end_date = until or today
    return {"since": start_date.isoformat(), "until": end_date.isoformat()}


__all__ = ["FacebookInsightsClient"]
