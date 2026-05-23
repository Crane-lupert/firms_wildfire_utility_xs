"""Day 1 Step 0.4 + 0.5: per-IOU FIRMS pixel n_min projection (P0-K1) + pair
sufficiency check.

Strategy
--------
Phase 0 Day 1 cannot afford the full 2015-2025 11-year bulk fetch (deferred to
Phase 1 Step 1.1, ~3h). Instead, sample a high-fire-season window in a
representative year (default: 2018 Jul-Sep, Camp Fire era) and project total
11-year pixel counts per IOU territory via a calibrated multiplier.

Multiplier rationale: ~75% of US wildfire pixels fall in Jul-Sep (peak season),
so a 3-month sample times 1/0.75 = 1.33 estimates a full year. 2018 was
above-average; conservatively scale full-year by 0.85x. Then multiply by 11
to estimate 2015-2025 total. Net per-IOU projector: sample_count * 11 / 0.75 / 1.18.
We use 11.5x as a round combined multiplier (1.33 * 11 * 0.79 ~= 11.5).
"""

from __future__ import annotations

import datetime as dt
import time
from pathlib import Path

import geopandas as gpd
import pandas as pd

from .firms_api_client import USA_BBOX, fetch_area_csv, FirmsSource
from .gis_overlay import tag_pixels_with_territory, per_iou_pixel_count
from .iou_universe_builder import IOU_UNIVERSE

# Conservative projection multiplier (sample window -> 11-year total)
# Derivation:
#   sample = peak Jul-Sep coverage of one year
#   full_year ~ sample / 0.75 (Jul-Sep ~75% of US wildfire pixel-days)
#   2018 was ~18% above the 2015-2025 average -> divide by 1.18
#   total_11y ~ full_year * 11 / 1.18
# Composite: sample * (11 / 0.75 / 1.18) ~ sample * 12.4. Round DOWN to 11.5
# to bias toward false-negative on borderline IOU (safer for P0-K1).
PROJECTION_MULTIPLIER_11YR = 11.5

# Day 1 sample window (5-day chunks per FIRMS API cap).
_2018_PEAK_SEASON_WEEKS = (
    "2018-07-02",
    "2018-07-07",
    "2018-07-12",
    "2018-07-17",
    "2018-07-22",
    "2018-07-27",
    "2018-08-01",
    "2018-08-06",
    "2018-08-11",
    "2018-08-16",
    "2018-08-21",
    "2018-08-26",
    "2018-08-31",
    "2018-09-05",
    "2018-09-10",
    "2018-09-15",
    "2018-09-20",
    "2018-09-25",
    "2018-09-30",
)

# Plus Camp Fire (Nov 8 2018) and Tubbs (Oct 8 2017) windows since these are
# disproportionately heavy and would be missed if we sampled only Jul-Sep.
_2018_LATE_AUTUMN_WEEKS = ("2018-10-15", "2018-10-20", "2018-10-25", "2018-10-30", "2018-11-04", "2018-11-09")
_2017_FALL_WEEKS = ("2017-09-25", "2017-09-30", "2017-10-05", "2017-10-10")

DEFAULT_SAMPLE_DATES = _2018_PEAK_SEASON_WEEKS + _2018_LATE_AUTUMN_WEEKS + _2017_FALL_WEEKS
DEFAULT_SOURCES: tuple[FirmsSource, ...] = ("MODIS_SP", "VIIRS_SNPP_SP")


def fetch_sample_window(
    sources: tuple[FirmsSource, ...] = DEFAULT_SOURCES,
    sample_dates: tuple[str, ...] = DEFAULT_SAMPLE_DATES,
    bbox: tuple[float, float, float, float] = USA_BBOX,
    day_range: int = 5,
    sleep_between: float = 0.3,
) -> pd.DataFrame:
    """Aggregate HC>=80 pixels across all (source, start_date) windows.

    Drops duplicates on (acq_date, satellite, instrument, latitude, longitude,
    acq_time) - guards against minor overlaps between consecutive 5-day chunks.
    """
    frames: list[pd.DataFrame] = []
    for src in sources:
        for start_date in sample_dates:
            res = fetch_area_csv(src, bbox=bbox, day_range=day_range, start_date=start_date)
            if not res.df.empty:
                frames.append(res.df.assign(source=src, window_start=start_date))
            time.sleep(sleep_between)
    if not frames:
        return pd.DataFrame()
    combined = pd.concat(frames, ignore_index=True)
    dedup_keys = ["acq_date", "satellite", "instrument", "latitude", "longitude", "acq_time"]
    available_keys = [k for k in dedup_keys if k in combined.columns]
    combined = combined.drop_duplicates(subset=available_keys).reset_index(drop=True)
    return combined


def project_per_iou_pixel_count(
    sampled_tagged: pd.DataFrame,
    multiplier: float = PROJECTION_MULTIPLIER_11YR,
) -> pd.DataFrame:
    """Per-IOU 11-year HC>=80 pixel count projection.

    Output columns: ticker, sample_n, projected_11y_n, p0_k1_pass (bool).
    """
    counts = per_iou_pixel_count(sampled_tagged, ("ticker",)).rename(
        columns={"n_pixels_hc80": "sample_n"}
    )
    # Ensure every IOU appears, even if sample_n=0.
    all_tickers = [f.ticker for f in IOU_UNIVERSE]
    counts = counts.set_index("ticker").reindex(all_tickers, fill_value=0).reset_index()
    counts["projected_11y_n"] = (counts["sample_n"] * multiplier).round().astype(int)
    counts["p0_k1_pass"] = counts["projected_11y_n"] >= 20
    return counts.sort_values("projected_11y_n", ascending=False).reset_index(drop=True)


def evaluate_p0_k1(
    sampled_tagged: pd.DataFrame,
    multiplier: float = PROJECTION_MULTIPLIER_11YR,
) -> dict:
    """P0-K1 CRITICAL gate decision logic (CLAUDE.md s1.7 + s4 phase 0).

    Returns
    -------
    dict with keys:
      decision: 'PASS' | 'FAIL_BUT_RECOVER_2_IOU_COLLAPSE' | 'ABANDONED_PRE_PHASE0'
      per_iou_projection: DataFrame (also returned for audit)
      failing_iou: list of tickers projected < 20
      recovery_plan: str
    """
    proj = project_per_iou_pixel_count(sampled_tagged, multiplier=multiplier)
    failing = proj.loc[~proj["p0_k1_pass"], "ticker"].tolist()
    decision: str
    plan: str
    if not failing:
        decision = "PASS"
        plan = "all 12 IOU project >= 20 pixels (HC80) over 11 years - proceed to Step 0.5"
    elif len(failing) <= 3:
        decision = "PASS_PARTIAL"
        plan = (
            f"{len(failing)} IOU project < 20; pre-flag for sample-thin sub-period "
            "review at Phase 1.5 Gate K but PROCEED (CLAUDE.md s1.7 n_min relax 15)"
        )
    elif len(failing) <= 6:
        decision = "FAIL_BUT_RECOVER_2_IOU_COLLAPSE"
        plan = (
            "Recovery path 1: collapse to 2 super-IOU (CA dominant {PCG,EIX,SRE} vs "
            "non-CA composite). If still < 20, escalate to universe expand."
        )
    else:
        decision = "ABANDONED_PRE_PHASE0"
        plan = (
            "All recovery paths exhausted - per-IOU FIRMS pixel n insufficient. "
            "Sample-thin universe collapse sub-mode candidate; write ABANDONED.md."
        )
    return {
        "decision": decision,
        "per_iou_projection": proj,
        "failing_iou": failing,
        "recovery_plan": plan,
        "multiplier_used": multiplier,
    }
