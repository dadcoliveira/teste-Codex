"""Configuration utilities for the Facebook Ads dashboard."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
import os
from typing import Optional


@dataclass
class DashboardConfig:
    """Runtime configuration for the dashboard.

    Attributes
    ----------
    access_token:
        Long-lived Facebook Marketing API access token.
    account_id:
        Numeric identifier of the ad account without the ``act_`` prefix.
    api_version:
        Facebook Marketing API version, e.g. ``"v17.0"``. Defaults to ``"v18.0"``.
    default_since:
        Start date for the insights query.
    default_until:
        End date for the insights query.
    timezone:
        Olson timezone name used for aggregations.
    """

    access_token: str
    account_id: str
    api_version: str = "v18.0"
    default_since: Optional[date] = None
    default_until: Optional[date] = None
    timezone: str = "America/Sao_Paulo"

    @classmethod
    def from_env(cls) -> "DashboardConfig":
        """Create a configuration instance using environment variables."""

        access_token = os.getenv("FACEBOOK_ACCESS_TOKEN")
        account_id = os.getenv("FACEBOOK_ACCOUNT_ID")
        if not access_token:
            raise RuntimeError("FACEBOOK_ACCESS_TOKEN environment variable is required")
        if not account_id:
            raise RuntimeError("FACEBOOK_ACCOUNT_ID environment variable is required")
        api_version = os.getenv("FACEBOOK_API_VERSION", cls.api_version)
        return cls(
            access_token=access_token,
            account_id=account_id,
            api_version=api_version,
        )


__all__ = ["DashboardConfig"]
