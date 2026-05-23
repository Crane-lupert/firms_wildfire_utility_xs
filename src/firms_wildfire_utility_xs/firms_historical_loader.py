"""Bulk historical FIRMS loader for 2015-2025 archive.

Strategy: iterate the FIRMS Area-CSV SP endpoint in <=10-day chunks per source
per year, persist each chunk to parquet under data/firms_archive/. Resumable
via per-chunk cache file existence check.

NOTE for Phase 0 Day 1 (projection): we DO NOT execute the full 11-year bulk
download here. The CLAUDE.md s4 timeline puts the full overlay in Phase 1
Step 1.1 (4-6h). Day 1 only needs a SAMPLE projection to clear P0-K1 CRITICAL
gate. See sample_per_iou_projection() for the day-1 helper.
"""

from __future__ import annotations

import datetime as dt
import time
from pathlib import Path
from typing import Iterable

import pandas as pd

from .firms_api_client import (
    USA_BBOX,
    FirmsFetchResult,
    FirmsSource,
    fetch_area_csv,
    save_csv_cache,
)

_DEFAULT_SOURCES_2015: tuple[FirmsSource, ...] = ("MODIS_SP",)
# VIIRS SNPP archive starts late 2011; safe from 2012+.
_DEFAULT_SOURCES_2012: tuple[FirmsSource, ...] = ("MODIS_SP", "VIIRS_SNPP_SP")
# VIIRS NOAA-20 archive starts late 2017; safe from 2018+.
_DEFAULT_SOURCES_2018: tuple[FirmsSource, ...] = (
    "MODIS_SP",
    "VIIRS_SNPP_SP",
    "VIIRS_NOAA20_SP",
)


def sources_for_year(year: int) -> tuple[FirmsSource, ...]:
    if year >= 2018:
        return _DEFAULT_SOURCES_2018
    if year >= 2012:
        return _DEFAULT_SOURCES_2012
    return _DEFAULT_SOURCES_2015


def _iter_chunks_for_year(
    year: int, chunk_days: int = 5
) -> Iterable[tuple[str, int]]:
    """Yield (start_date YYYY-MM-DD, day_range) covering Jan 1 -> Dec 31."""
    start = dt.date(year, 1, 1)
    end = dt.date(year, 12, 31)
    cur = start
    while cur <= end:
        remaining = (end - cur).days + 1
        days = min(chunk_days, remaining)
        yield cur.isoformat(), days
        cur += dt.timedelta(days=days)


def fetch_year(
    year: int,
    archive_dir: Path,
    bbox: tuple[float, float, float, float] = USA_BBOX,
    sources: tuple[FirmsSource, ...] | None = None,
    sleep_between: float = 0.5,
) -> dict:
    """Fetch one calendar year of FIRMS data across configured sources.

    Resumable: skips chunks whose parquet already exists.
    Returns per-source counts (rows kept after HC>=80 filter).
    """
    if sources is None:
        sources = sources_for_year(year)
    archive_dir.mkdir(parents=True, exist_ok=True)
    counts: dict[str, dict] = {}
    for src in sources:
        rows_hc_total = 0
        chunks_done = 0
        chunks_skipped = 0
        for start_date, days in _iter_chunks_for_year(year):
            label = f"{src}_{start_date}_{days}d_hc80.parquet"
            cache_path = archive_dir / label
            if cache_path.exists():
                chunks_skipped += 1
                continue
            result = fetch_area_csv(src, bbox, day_range=days, start_date=start_date)
            save_csv_cache(result, archive_dir)
            rows_hc_total += result.rows_high_conf
            chunks_done += 1
            time.sleep(sleep_between)
        counts[src] = {
            "rows_hc_total_year": rows_hc_total,
            "chunks_done": chunks_done,
            "chunks_skipped_already_cached": chunks_skipped,
        }
    return counts


def sample_year_high_fire_week(
    year: int,
    week_start: str,  # YYYY-MM-DD
    sources: tuple[FirmsSource, ...] | None = None,
    bbox: tuple[float, float, float, float] = USA_BBOX,
) -> dict[str, FirmsFetchResult]:
    """Sample one 5-day window for projection diagnostics.

    Used in Day 1 Step 0.4 (per-IOU pixel projection CRITICAL gate). FIRMS API
    caps day_range at 5 per call (server-side, verified 2026-05-23).
    """
    if sources is None:
        sources = sources_for_year(year)
    out: dict[str, FirmsFetchResult] = {}
    for src in sources:
        out[src] = fetch_area_csv(src, bbox, day_range=5, start_date=week_start)
    return out


def combine_archive_parquet(archive_dir: Path) -> pd.DataFrame:
    """Concatenate all cached parquet under archive_dir to one DataFrame.

    Drops duplicates by (acq_date, satellite, instrument, latitude, longitude,
    acq_time) — guards against overlapping chunk-boundary windows.
    """
    files = sorted(archive_dir.glob("*_hc80.parquet"))
    if not files:
        return pd.DataFrame()
    parts = [pd.read_parquet(f) for f in files]
    df = pd.concat(parts, ignore_index=True)
    if not df.empty:
        df = df.drop_duplicates(
            subset=["acq_date", "satellite", "instrument", "latitude", "longitude", "acq_time"]
        ).reset_index(drop=True)
    return df
