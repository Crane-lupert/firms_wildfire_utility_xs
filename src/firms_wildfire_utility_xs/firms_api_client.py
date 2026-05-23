"""NASA FIRMS Area API client.

Free public REST API. MAP_KEY required (loaded from .env at FIRMS_MAP_KEY).
Two endpoint families used in this project:
  - MODIS_SP / VIIRS_SNPP_SP / VIIRS_NOAA20_SP: Standard Product archive
    (acq_date >= 2000 for MODIS, 2012 for VIIRS_SNPP, 2018 for VIIRS_NOAA20)
  - MODIS_NRT / VIIRS_SNPP_NRT / VIIRS_NOAA20_NRT: Near-Real-Time (last ~60d)

Day-range cap is 5 per call for both NRT and SP based on observed server-side
validation (verified 2026-05-23 against live API; documentation suggested 10
but the endpoint returns 400 "Invalid day range. Expects [1..5]" above 5).

CLAUDE.md s2 lock: confidence >= 80 primary filter. MODIS confidence is numeric
0-100; VIIRS is categorical {l, n, h} where 'h' == high (>= 80% equivalent).
"""

from __future__ import annotations

import io
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

import pandas as pd
import requests
from dotenv import load_dotenv
from tenacity import (
    retry,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential,
)

load_dotenv()

FirmsSource = Literal[
    "MODIS_SP",
    "MODIS_NRT",
    "VIIRS_SNPP_SP",
    "VIIRS_SNPP_NRT",
    "VIIRS_NOAA20_SP",
    "VIIRS_NOAA20_NRT",
]

_VIIRS_HIGH_CONF = {"h", "H"}

# US continental bbox (west, south, east, north). Buffered slightly past
# 12-IOU territory extremes (CA south to FL east) for safety.
USA_BBOX = (-125.0, 24.0, -66.0, 49.5)


@dataclass(frozen=True)
class FirmsFetchResult:
    source: FirmsSource
    bbox: tuple[float, float, float, float]
    start_date: str  # ISO YYYY-MM-DD; for NRT this is end-of-window
    day_range: int
    rows_total: int
    rows_high_conf: int
    df: pd.DataFrame  # high-confidence subset only


class FirmsApiError(RuntimeError):
    pass


def _map_key() -> str:
    key = os.environ.get("FIRMS_MAP_KEY", "").strip().strip('"').strip("'")
    if not key:
        raise FirmsApiError("FIRMS_MAP_KEY missing from environment (.env)")
    return key


def _bbox_str(bbox: tuple[float, float, float, float]) -> str:
    w, s, e, n = bbox
    return f"{w},{s},{e},{n}"


def _is_modis(source: FirmsSource) -> bool:
    return source.startswith("MODIS_")


def _filter_high_confidence(df: pd.DataFrame, source: FirmsSource) -> pd.DataFrame:
    """Apply CLAUDE.md s2 lock confidence>=80 filter.

    MODIS confidence is numeric (0-100); VIIRS confidence is categorical
    {l(low), n(nominal), h(high)} where h corresponds to >=80% equivalent.
    """
    if df.empty:
        return df
    if _is_modis(source):
        conf = pd.to_numeric(df["confidence"], errors="coerce")
        return df.loc[conf >= 80].copy()
    return df.loc[df["confidence"].isin(_VIIRS_HIGH_CONF)].copy()


@retry(
    reraise=True,
    stop=stop_after_attempt(4),
    wait=wait_exponential(multiplier=2, min=2, max=30),
    retry=retry_if_exception_type((requests.RequestException, FirmsApiError)),
)
def _http_get_csv(url: str, timeout: int = 60) -> str:
    resp = requests.get(url, timeout=timeout)
    if resp.status_code >= 500:
        raise FirmsApiError(f"FIRMS 5xx: {resp.status_code} url={url[:120]}")
    if resp.status_code != 200:
        raise FirmsApiError(f"FIRMS HTTP {resp.status_code}: {resp.text[:200]}")
    return resp.text


def fetch_area_csv(
    source: FirmsSource,
    bbox: tuple[float, float, float, float] = USA_BBOX,
    day_range: int = 5,
    start_date: str | None = None,
) -> FirmsFetchResult:
    """Fetch FIRMS active-fire pixels.

    Parameters
    ----------
    source: One of FirmsSource literals.
    bbox: (west, south, east, north).
    day_range: integer 1..10 (FIRMS API limit). For MODIS_NRT, effective cap=5.
    start_date: YYYY-MM-DD or None. If None, the API returns the most recent
        `day_range` days (NRT only). For SP archive, start_date is required
        to be non-None; if None, will default to the most recent 10 days.

    Returns
    -------
    FirmsFetchResult with high-confidence subset DataFrame attached.
    """
    if day_range < 1 or day_range > 5:
        raise ValueError(
            f"day_range must be in [1,5] per FIRMS server-side cap; got {day_range}"
        )

    base = "https://firms.modaps.eosdis.nasa.gov/api/area/csv"
    url = f"{base}/{_map_key()}/{source}/{_bbox_str(bbox)}/{day_range}"
    if start_date is not None:
        url = f"{url}/{start_date}"

    text = _http_get_csv(url)
    if text.startswith("Invalid"):
        raise FirmsApiError(f"FIRMS validation error: {text.strip()[:200]} url={url[:140]}")

    df = pd.read_csv(io.StringIO(text))
    if df.empty:
        return FirmsFetchResult(
            source=source,
            bbox=bbox,
            start_date=start_date or "",
            day_range=day_range,
            rows_total=0,
            rows_high_conf=0,
            df=df,
        )
    df_hc = _filter_high_confidence(df, source)
    return FirmsFetchResult(
        source=source,
        bbox=bbox,
        start_date=start_date or "",
        day_range=day_range,
        rows_total=len(df),
        rows_high_conf=len(df_hc),
        df=df_hc,
    )


def save_csv_cache(result: FirmsFetchResult, cache_dir: Path) -> Path:
    """Persist high-confidence subset to parquet for resumable archive."""
    cache_dir.mkdir(parents=True, exist_ok=True)
    label = result.start_date or "recent"
    fname = f"{result.source}_{label}_{result.day_range}d_hc80.parquet"
    out = cache_dir / fname
    result.df.to_parquet(out, index=False)
    return out


def verify_api_key() -> dict:
    """Day 1 obligatory probe: confirm MAP_KEY works on NRT + SP endpoints.

    Returns a status dict with row counts for monitoring.
    """
    # NRT: full US, last 5 days
    nrt = fetch_area_csv("MODIS_NRT", USA_BBOX, day_range=5)
    # SP: Camp Fire region around 2018-11-08 (CA bbox), 3 days
    ca_bbox = (-125.0, 32.0, -114.0, 42.0)
    sp = fetch_area_csv("MODIS_SP", ca_bbox, day_range=3, start_date="2018-11-08")
    return {
        "modis_nrt": {
            "rows_total": nrt.rows_total,
            "rows_hc80": nrt.rows_high_conf,
            "bbox": "USA",
            "window": "last 5d",
        },
        "modis_sp_camp_fire": {
            "rows_total": sp.rows_total,
            "rows_hc80": sp.rows_high_conf,
            "bbox": "CA",
            "window": "2018-11-08 +3d",
        },
    }
