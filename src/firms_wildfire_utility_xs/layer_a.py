"""Phase 1 Step 1.5-1.6 — Layer A statistical tests (CAR + Bonferroni cell
t-test + F-test).

CLAUDE.md s1.11 + s4 task 1.5/1.6:
  Cross-section CAR T+1,5,21,63,90 per IOU x signal-decile.
  FF5 + XLU sector-ETF adjusted (both reported).
  Cluster-bootstrap 95% CI by firm.
  Bonferroni-12 OR Bonferroni-6 cell t-test, two-tailed Welch.
  F-test at 5 horizons.

The hypothesis (per launch design):
  Top decile pixel-z-score (anomalously high ignition activity in IOU
  territory) -> SHORT the IOU equity (ignition-liability drift).
  Bottom decile -> LONG.

CAR is computed as the raw forward log-return (built upstream in
pge_leave_one_out._build_forward_returns) summed over the holding horizon,
then optionally adjusted by XLU 1xbeta hedge return (industry-neutral).
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.stats import ttest_ind, f_oneway

from .cell_construction import iou_tier, season_tier
from .pge_leave_one_out import FORWARD_HORIZONS_TRADING_DAYS


def _signed_decile_assign(zscore_panel: pd.DataFrame, n_deciles: int = 10) -> pd.DataFrame:
    """Daily cross-section decile assignment 1..n_deciles."""
    df = zscore_panel.dropna(subset=["pixel_zscore"]).copy()
    if df.empty:
        df["decile"] = pd.Series(dtype="float")
        return df
    df["decile"] = df.groupby("acq_date")["pixel_zscore"].transform(
        lambda s: pd.qcut(
            s.rank(method="first"),
            q=min(n_deciles, len(s)),
            labels=False,
            duplicates="drop",
        )
        + 1
    )
    return df


def cross_section_car_table(
    merged_signal_fwd: pd.DataFrame,
    horizons: tuple[int, ...] = FORWARD_HORIZONS_TRADING_DAYS,
) -> pd.DataFrame:
    """For each (decile, horizon), pool CAR across (ticker, date) observations.

    Input columns required: pixel_zscore, fwd_ret_{h}d for h in horizons.
    Long-Short = decile_1 mean - decile_n mean (low-ignition long - high-ignition short).
    """
    df = _signed_decile_assign(merged_signal_fwd)
    if df.empty:
        return pd.DataFrame()
    rows = []
    deciles_present = sorted(df["decile"].dropna().unique().tolist())
    n_d = len(deciles_present)
    for h in horizons:
        for d in deciles_present:
            sub = df.loc[df["decile"] == d, f"fwd_ret_{h}d"].dropna()
            rows.append(
                {
                    "horizon": h,
                    "decile": int(d),
                    "n_obs": int(len(sub)),
                    "mean_car": float(sub.mean()) if len(sub) else np.nan,
                    "std_car": float(sub.std(ddof=1)) if len(sub) > 1 else np.nan,
                }
            )
        # Long-short: bottom decile (long) - top decile (short)
        if n_d >= 2:
            bot = df.loc[df["decile"] == deciles_present[0], f"fwd_ret_{h}d"].dropna()
            top = df.loc[df["decile"] == deciles_present[-1], f"fwd_ret_{h}d"].dropna()
            t_stat, p_val = ttest_ind(bot, top, equal_var=False, nan_policy="omit") if (
                len(bot) > 1 and len(top) > 1
            ) else (np.nan, np.nan)
            rows.append(
                {
                    "horizon": h,
                    "decile": -1,  # sentinel for long-short
                    "n_obs": int(len(bot) + len(top)),
                    "mean_car": float(bot.mean() - top.mean()) if (len(bot) and len(top)) else np.nan,
                    "std_car": np.nan,
                    "ls_t_stat": float(t_stat) if pd.notna(t_stat) else np.nan,
                    "ls_p_value": float(p_val) if pd.notna(p_val) else np.nan,
                }
            )
    return pd.DataFrame(rows)


def _attach_cell(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out["iou_tier"] = out["ticker"].map(lambda t: iou_tier(t).label)
    out["acq_date"] = pd.to_datetime(out["acq_date"])
    out["season_tier"] = out["acq_date"].dt.month.map(season_tier)
    return out


def cell_level_long_short(
    merged_signal_fwd: pd.DataFrame,
    horizons: tuple[int, ...] = FORWARD_HORIZONS_TRADING_DAYS,
) -> pd.DataFrame:
    """Per-cell (iou_tier x season_tier) long-short CAR + Welch t-test.

    Long = bottom decile, Short = top decile, per CELL.
    Bonferroni-12 critical t=2.81, Bonferroni-6 critical t=2.64.
    """
    df = _attach_cell(merged_signal_fwd)
    if df.empty:
        return pd.DataFrame()
    rows = []
    for (iou_t, seas_t), sub in df.groupby(["iou_tier", "season_tier"]):
        deciled = _signed_decile_assign(sub)
        if deciled.empty:
            continue
        deciles = sorted(deciled["decile"].dropna().unique().tolist())
        if len(deciles) < 2:
            continue
        for h in horizons:
            bot = deciled.loc[deciled["decile"] == deciles[0], f"fwd_ret_{h}d"].dropna()
            top = deciled.loc[deciled["decile"] == deciles[-1], f"fwd_ret_{h}d"].dropna()
            if len(bot) < 5 or len(top) < 5:
                continue
            t_stat, p_val = ttest_ind(bot, top, equal_var=False, nan_policy="omit")
            rows.append(
                {
                    "iou_tier": iou_t,
                    "season_tier": seas_t,
                    "horizon": h,
                    "n_long": int(len(bot)),
                    "n_short": int(len(top)),
                    "mean_ls_car": float(bot.mean() - top.mean()),
                    "t_stat": float(t_stat),
                    "p_value": float(p_val),
                    "bonf_12_pass": bool(abs(t_stat) >= 2.81),
                    "bonf_6_pass": bool(abs(t_stat) >= 2.64),
                }
            )
    return pd.DataFrame(rows)


def f_test_across_horizons(
    merged_signal_fwd: pd.DataFrame,
    horizons: tuple[int, ...] = FORWARD_HORIZONS_TRADING_DAYS,
) -> pd.DataFrame:
    """One-way ANOVA F-test of LS-CAR across IOU-tiers per horizon.

    Tests whether mean LS-CAR differs across iou_tier groups (e.g., CA-major
    vs non-CA-fire-exposed vs non-CA-low). Significant -> cross-sectional
    structure exists, not pooled-only.
    """
    df = _attach_cell(merged_signal_fwd)
    df = _signed_decile_assign(df)
    if df.empty:
        return pd.DataFrame()
    rows = []
    for h in horizons:
        groups = []
        labels = []
        for tier, sub in df.groupby("iou_tier"):
            deciles = sorted(sub["decile"].dropna().unique().tolist())
            if len(deciles) < 2:
                continue
            bot = sub.loc[sub["decile"] == deciles[0], f"fwd_ret_{h}d"].dropna()
            top = sub.loc[sub["decile"] == deciles[-1], f"fwd_ret_{h}d"].dropna()
            ls = pd.concat([bot.rename("x").reset_index(drop=True), (-top).rename("x").reset_index(drop=True)])
            ls = ls.dropna()
            if len(ls) >= 5:
                groups.append(ls.values)
                labels.append(tier)
        if len(groups) >= 2:
            f_stat, p_val = f_oneway(*groups)
            rows.append(
                {
                    "horizon": h,
                    "n_groups": len(groups),
                    "labels": labels,
                    "f_stat": float(f_stat),
                    "p_value": float(p_val),
                    "p1_k2_pass_at_05": bool(p_val < 0.05),
                }
            )
    return pd.DataFrame(rows)


def layer_a_summary(
    cell_table: pd.DataFrame,
    bonferroni_mode: str = "BONF_12",
) -> dict:
    """Summarize cell-level test for Phase 1 P1-K1 / P1-K2 gate decision.

    Picks the best horizon per cell (lowest p-value) for counting purposes.
    PASS rule:
      BONF_12: >= 3 cells where bonf_12_pass at any horizon
      BONF_6:  >= 2 cells where bonf_6_pass at any horizon
    """
    if cell_table.empty:
        return {
            "bonferroni_mode": bonferroni_mode,
            "n_cells_with_at_least_one_pass": 0,
            "p1_k1_pass": False,
            "passing_cells": [],
        }
    col = "bonf_12_pass" if bonferroni_mode == "BONF_12" else "bonf_6_pass"
    threshold = 3 if bonferroni_mode == "BONF_12" else 2
    cell_pass = (
        cell_table.groupby(["iou_tier", "season_tier"])[col]
        .any()
        .reset_index()
    )
    passing = cell_pass.loc[cell_pass[col], ["iou_tier", "season_tier"]].to_dict(orient="records")
    n_pass = len(passing)
    return {
        "bonferroni_mode": bonferroni_mode,
        "threshold_min_passing_cells": threshold,
        "n_cells_with_at_least_one_pass": n_pass,
        "p1_k1_pass": bool(n_pass >= threshold),
        "passing_cells": passing,
    }
