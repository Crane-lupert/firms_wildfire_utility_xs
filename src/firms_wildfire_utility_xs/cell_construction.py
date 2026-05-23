"""Phase 0/1 cell construction: 4 IOU-tier x 3 high-fire-season-tier = 12 cells
(Bonferroni-12 primary; relax to 6 if cell-power lemma fires).

CLAUDE.md s1.11 lock:
  IOU-tier: CA-major | CA-other | non-CA-fire-exposed | non-CA-low
  Season-tier: peak (Jul-Oct) | shoulder (Apr-Jun + Nov) | off (Dec-Mar)
  Per-cell n_min: 15 (F1-1 sample-thin relax from 20, s1.7)
  Effective cells minimum: 6

Dedup-by-default rule (F6 downgrade Lock A): per (firm_id, fire_date) unique
tuple. Welch/t-test/Bonferroni-K all on dedup tuples. row-iteration aggregation
must persist `pre_dedup_raw_for_audit` separately and disclose in paper.
"""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from .iou_universe_builder import IOU_UNIVERSE, IouTier

SEASON_PEAK_MONTHS = {7, 8, 9, 10}
SEASON_SHOULDER_MONTHS = {4, 5, 6, 11}
SEASON_OFF_MONTHS = {12, 1, 2, 3}

PER_CELL_N_MIN = 15  # CLAUDE.md s1.7 F1-1 sample-thin relax
EFFECTIVE_CELLS_MIN = 6  # CLAUDE.md s1.11 effective cells floor


@dataclass(frozen=True)
class CellId:
    iou_tier: str  # IouTier.label
    season_tier: str  # 'peak' | 'shoulder' | 'off'


def season_tier(month: int) -> str:
    if month in SEASON_PEAK_MONTHS:
        return "peak"
    if month in SEASON_SHOULDER_MONTHS:
        return "shoulder"
    return "off"


def iou_tier(ticker: str) -> IouTier:
    for firm in IOU_UNIVERSE:
        if firm.ticker == ticker:
            return firm.tier
    raise KeyError(f"ticker {ticker!r} not in IOU universe")


def assign_cell(ticker: str, acq_date) -> CellId:
    """Map a (IOU, fire_date) event to a (iou_tier, season_tier) cell.

    `acq_date` accepts anything pd.to_datetime can parse.
    """
    ts = pd.to_datetime(acq_date)
    return CellId(iou_tier=iou_tier(ticker).label, season_tier=season_tier(ts.month))


def dedup_unique_tuples(tagged_pixels: pd.DataFrame) -> pd.DataFrame:
    """F6 Lock A: collapse multi-pixel events to one (ticker, acq_date) tuple.

    Adds `pre_dedup_raw_count` for audit transparency.
    """
    if tagged_pixels.empty:
        return tagged_pixels.copy()
    pre_count = len(tagged_pixels)
    dedup = (
        tagged_pixels.drop_duplicates(subset=["ticker", "acq_date"])
        .reset_index(drop=True)
        .copy()
    )
    dedup.attrs["pre_dedup_raw_count"] = pre_count
    dedup.attrs["post_dedup_count"] = len(dedup)
    return dedup


def per_cell_event_counts(dedup_tuples: pd.DataFrame) -> pd.DataFrame:
    """Aggregate dedup (ticker, acq_date) tuples to (iou_tier, season_tier) cells.

    Returns columns: iou_tier, season_tier, n_events, p_n_min_pass.
    """
    if dedup_tuples.empty:
        return pd.DataFrame(columns=["iou_tier", "season_tier", "n_events", "n_min_pass"])
    df = dedup_tuples.copy()
    df["acq_date"] = pd.to_datetime(df["acq_date"])
    df["iou_tier"] = df["ticker"].map(lambda t: iou_tier(t).label)
    df["season_tier"] = df["acq_date"].dt.month.map(season_tier)
    grouped = (
        df.groupby(["iou_tier", "season_tier"], as_index=False)
        .size()
        .rename(columns={"size": "n_events"})
    )
    grouped["n_min_pass"] = grouped["n_events"] >= PER_CELL_N_MIN
    return grouped.sort_values(["iou_tier", "season_tier"]).reset_index(drop=True)


def effective_cells(per_cell: pd.DataFrame) -> int:
    """Count cells with n_events >= per-cell floor."""
    if per_cell.empty:
        return 0
    return int(per_cell["n_min_pass"].sum())


def cell_decision(per_cell: pd.DataFrame) -> dict:
    """Decide Bonferroni-12 vs Bonferroni-6 vs frozen-two-layer.

    Returns dict with keys:
      effective_cells: int
      bonferroni_mode: 'BONF_12' | 'BONF_6' | 'INSUFFICIENT'
      critical_t: float
      pass_min: int
    """
    eff = effective_cells(per_cell)
    if eff >= 6:
        return {
            "effective_cells": eff,
            "bonferroni_mode": "BONF_12",
            "critical_t": 2.81,
            "pass_min": 3,
        }
    if eff >= 4:
        return {
            "effective_cells": eff,
            "bonferroni_mode": "BONF_6",
            "critical_t": 2.64,
            "pass_min": 2,
        }
    return {
        "effective_cells": eff,
        "bonferroni_mode": "INSUFFICIENT",
        "critical_t": None,
        "pass_min": None,
    }


def project_cell_counts_from_sample(
    sampled_tagged: pd.DataFrame,
    multiplier: float,
) -> pd.DataFrame:
    """Project per-cell event counts to 11-year scale.

    Applies dedup-by-default Lock A, computes per-cell sample n, then scales
    by `multiplier` and tests against PER_CELL_N_MIN floor.
    """
    dedup = dedup_unique_tuples(sampled_tagged)
    per_cell = per_cell_event_counts(dedup)
    if per_cell.empty:
        return per_cell
    per_cell = per_cell.rename(columns={"n_events": "sample_n_events"})
    per_cell["projected_11y_n"] = (per_cell["sample_n_events"] * multiplier).round().astype(int)
    per_cell["n_min_pass"] = per_cell["projected_11y_n"] >= PER_CELL_N_MIN
    return per_cell
