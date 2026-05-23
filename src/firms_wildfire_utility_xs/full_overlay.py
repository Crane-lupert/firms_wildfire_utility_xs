"""Phase 1 Step 1.1 — full 2015-2025 FIRMS pixel x FERC territory overlay.

Resumable, chunked, per-chunk spatial join (stores only IOU-tagged pixels).
LT-1 protected long task: declared 168h max, LT-2 heartbeat 3h.

Storage layout:
  data/firms_archive/{source}/{source}_{start_date}_5d_tagged.parquet

Each per-chunk file holds only pixels matched to one of the 35 IOU
subsidiaries. A combined panel can be loaded via load_full_tagged_panel().

Resumability: a chunk is skipped if its parquet already exists.
"""

from __future__ import annotations

import datetime as dt
import json
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Iterable

import geopandas as gpd
import pandas as pd

from .firms_api_client import FirmsSource, USA_BBOX, fetch_area_csv, FirmsApiError
from .firms_historical_loader import sources_for_year
from .gis_overlay import tag_pixels_with_territory

CHUNK_DAYS = 5  # FIRMS server cap
DEFAULT_SOURCES_ALL_YEARS: tuple[FirmsSource, ...] = (
    "MODIS_SP",
    "VIIRS_SNPP_SP",
    "VIIRS_NOAA20_SP",
)
HEARTBEAT_INTERVAL_SEC = 3 * 3600  # LT-2 = 3 hours
MIN_SLEEP_BETWEEN_CALLS = 0.4


@dataclass
class OverlayProgress:
    started_at_utc: str
    chunks_total: int
    chunks_done: int = 0
    chunks_skipped_cached: int = 0
    chunks_empty: int = 0
    chunks_failed: int = 0
    rows_tagged_total: int = 0
    last_heartbeat_at: float = 0.0
    last_source: str = ""
    last_date: str = ""

    def to_dict(self) -> dict:
        return {
            "started_at_utc": self.started_at_utc,
            "chunks_total": self.chunks_total,
            "chunks_done": self.chunks_done,
            "chunks_skipped_cached": self.chunks_skipped_cached,
            "chunks_empty": self.chunks_empty,
            "chunks_failed": self.chunks_failed,
            "rows_tagged_total": self.rows_tagged_total,
            "last_source": self.last_source,
            "last_date": self.last_date,
        }


def _chunks_for_year(year: int) -> list[tuple[str, int]]:
    start = dt.date(year, 1, 1)
    end = dt.date(year, 12, 31)
    out: list[tuple[str, int]] = []
    cur = start
    while cur <= end:
        days = min(CHUNK_DAYS, (end - cur).days + 1)
        out.append((cur.isoformat(), days))
        cur += dt.timedelta(days=days)
    return out


def _chunks_for_source(source: FirmsSource, start_year: int, end_year: int) -> list[tuple[FirmsSource, int, str, int]]:
    """(source, year, start_date, days) for every chunk a source covers."""
    if source == "MODIS_SP":
        min_year = 2015
    elif source == "VIIRS_SNPP_SP":
        min_year = 2015  # SNPP launched 2011; SP archive available from 2012
    elif source == "VIIRS_NOAA20_SP":
        min_year = 2018  # NOAA-20 launched Nov 2017; safe from 2018
    else:
        raise ValueError(f"unsupported source for full overlay: {source}")
    actual_start = max(start_year, min_year)
    out: list[tuple[FirmsSource, int, str, int]] = []
    for y in range(actual_start, end_year + 1):
        for start_date, days in _chunks_for_year(y):
            out.append((source, y, start_date, days))
    return out


def plan_chunks(
    start_year: int = 2015,
    end_year: int = 2025,
    sources: tuple[FirmsSource, ...] = DEFAULT_SOURCES_ALL_YEARS,
) -> list[tuple[FirmsSource, int, str, int]]:
    plan: list[tuple[FirmsSource, int, str, int]] = []
    for src in sources:
        plan.extend(_chunks_for_source(src, start_year, end_year))
    return plan


def _chunk_path(archive_dir: Path, source: FirmsSource, start_date: str, days: int) -> Path:
    sub = archive_dir / source
    sub.mkdir(parents=True, exist_ok=True)
    return sub / f"{source}_{start_date}_{days}d_tagged.parquet"


def _write_heartbeat(progress: OverlayProgress, heartbeat_path: Path) -> None:
    heartbeat_path.parent.mkdir(parents=True, exist_ok=True)
    heartbeat_path.write_text(
        json.dumps({"ts_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), **progress.to_dict()}, indent=2)
    )


def run_full_overlay(
    territory_gdf: gpd.GeoDataFrame,
    archive_dir: Path,
    start_year: int = 2015,
    end_year: int = 2025,
    sources: tuple[FirmsSource, ...] = DEFAULT_SOURCES_ALL_YEARS,
    heartbeat_path: Path | None = None,
    sleep_between: float = MIN_SLEEP_BETWEEN_CALLS,
    on_chunk: Callable[[OverlayProgress], None] | None = None,
) -> OverlayProgress:
    """Execute the full 2015-2025 overlay.

    Parameters
    ----------
    territory_gdf: GeoDataFrame from `fetch_iou_universe_polygons`.
    archive_dir: target for per-chunk parquet output (gitignored).
    heartbeat_path: optional JSON file path updated every HEARTBEAT_INTERVAL_SEC.
    on_chunk: optional callback invoked after each chunk attempt.
    """
    archive_dir.mkdir(parents=True, exist_ok=True)
    chunks = plan_chunks(start_year, end_year, sources)
    progress = OverlayProgress(
        started_at_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        chunks_total=len(chunks),
        last_heartbeat_at=time.time(),
    )
    if heartbeat_path:
        _write_heartbeat(progress, heartbeat_path)

    for source, year, start_date, days in chunks:
        progress.last_source = source
        progress.last_date = start_date
        out_path = _chunk_path(archive_dir, source, start_date, days)
        if out_path.exists():
            progress.chunks_skipped_cached += 1
            if on_chunk:
                on_chunk(progress)
            continue
        try:
            result = fetch_area_csv(source, bbox=USA_BBOX, day_range=days, start_date=start_date)
        except (FirmsApiError, MemoryError, ValueError, Exception) as exc:
            # OOM/parser failures observed on very high-activity peak-season chunks.
            # Persist an empty-marker so resume does not retry the same broken chunk.
            progress.chunks_failed += 1
            pd.DataFrame(
                columns=["latitude", "longitude", "acq_date", "confidence", "ticker", "subsidiary_name"]
            ).to_parquet(out_path, index=False)
            time.sleep(sleep_between * 2)
            continue
        if result.df.empty:
            # Persist an empty marker so we don't re-fetch
            pd.DataFrame(
                columns=["latitude", "longitude", "acq_date", "confidence", "ticker", "subsidiary_name"]
            ).to_parquet(out_path, index=False)
            progress.chunks_empty += 1
        else:
            tagged = tag_pixels_with_territory(result.df, territory_gdf)
            if tagged.empty:
                pd.DataFrame(
                    columns=["latitude", "longitude", "acq_date", "confidence", "ticker", "subsidiary_name"]
                ).to_parquet(out_path, index=False)
                progress.chunks_empty += 1
            else:
                tagged.to_parquet(out_path, index=False)
                progress.rows_tagged_total += len(tagged)
        progress.chunks_done += 1
        # Heartbeat
        now = time.time()
        if heartbeat_path and (now - progress.last_heartbeat_at) >= HEARTBEAT_INTERVAL_SEC:
            _write_heartbeat(progress, heartbeat_path)
            progress.last_heartbeat_at = now
        if on_chunk:
            on_chunk(progress)
        time.sleep(sleep_between)
    if heartbeat_path:
        _write_heartbeat(progress, heartbeat_path)
    return progress


def load_full_tagged_panel(archive_dir: Path) -> pd.DataFrame:
    """Concatenate all per-chunk tagged parquet into one DataFrame."""
    files: list[Path] = []
    for sub in archive_dir.iterdir():
        if sub.is_dir():
            files.extend(sub.glob("*_tagged.parquet"))
    if not files:
        return pd.DataFrame()
    parts = []
    for f in sorted(files):
        try:
            df = pd.read_parquet(f)
        except Exception:
            continue
        if not df.empty:
            parts.append(df)
    if not parts:
        return pd.DataFrame()
    out = pd.concat(parts, ignore_index=True)
    return out


def aggregate_per_iou_per_day(panel: pd.DataFrame) -> pd.DataFrame:
    """Reduce full tagged panel to per (ticker, acq_date) HC80 pixel count.

    Note: this counts pixel-level rows (not dedup tuples). Pixel count is the
    raw signal; dedup_unique_tuples is applied later for cell-level inference
    per F6 Lock A.
    """
    if panel.empty:
        return pd.DataFrame(columns=["ticker", "acq_date", "n_pixels_hc80"])
    sub = panel.dropna(subset=["ticker"]).copy()
    if sub.empty:
        return pd.DataFrame(columns=["ticker", "acq_date", "n_pixels_hc80"])
    sub["acq_date"] = pd.to_datetime(sub["acq_date"]).dt.strftime("%Y-%m-%d")
    counts = (
        sub.groupby(["ticker", "acq_date"], as_index=False)
        .size()
        .rename(columns={"size": "n_pixels_hc80"})
    )
    return counts.sort_values(["ticker", "acq_date"]).reset_index(drop=True)
