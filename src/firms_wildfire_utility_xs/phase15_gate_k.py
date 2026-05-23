"""Phase 1.5 dedicated Gate K — 3 sub-period sign-reversal check (B2 Lock 5)
plus inflated-n trap warning (B2 Lock 6).

CLAUDE.md s1.8/s1.9 locks + s4 task 1.7:
  Sub-period 1: 2015-01-01 .. 2017-09-29 (pre-PG&E catastrophic)
  Sub-period 2: 2017-09-30 .. 2018-12-31 (Tubbs + Camp Fire + PG&E bankruptcy)
  Sub-period 3: 2019-01-01 .. 2025-12-31 (post-bankruptcy + recent)

B2 Lock 5: sign reversal at 1+ horizon in any sub-period -> frozen-two-layer
B2 Lock 6: sub-period 1+ insignificant but pooled significant -> inflated-n
  trap warning -> frozen-two-layer

PG&E LOO re-confirmation here (Phase 1.5 binding): ratio >= 0.5 absolute floor.
"""

from __future__ import annotations

import datetime as dt

import numpy as np
import pandas as pd
from scipy.stats import ttest_ind

from .layer_a import _attach_cell, _signed_decile_assign
from .pge_leave_one_out import (
    FORWARD_HORIZONS_TRADING_DAYS,
    PGE_TICKER,
    RESIDUAL_OVER_FULL_RATIO_FLOOR,
    compute_ic_table,
)

SUB_PERIODS = (
    ("2015-01-01", "2017-09-29", "pre_pge"),
    ("2017-09-30", "2018-12-31", "pge_catastrophic"),
    ("2019-01-01", "2025-12-31", "post_bankruptcy_recent"),
)

# Critical thresholds for "significant" sub-period LS-CAR (relaxed from full
# sample because sub-period n is smaller). t > 2.0 nominal two-tailed alpha=0.05.
SUB_PERIOD_T_FLOOR = 2.0


def _filter_period(df: pd.DataFrame, start: str, end: str, date_col: str = "acq_date") -> pd.DataFrame:
    d = df.copy()
    if date_col not in d.columns:
        return d.iloc[0:0]
    d[date_col] = pd.to_datetime(d[date_col])
    mask = (d[date_col] >= pd.Timestamp(start)) & (d[date_col] <= pd.Timestamp(end))
    return d.loc[mask]


def sub_period_long_short_sign(
    merged_signal_fwd: pd.DataFrame,
    horizons: tuple[int, ...] = FORWARD_HORIZONS_TRADING_DAYS,
) -> pd.DataFrame:
    """Per sub-period x horizon: LS-CAR sign + t-statistic (pooled across cells)."""
    rows = []
    for start, end, label in SUB_PERIODS:
        sub = _filter_period(merged_signal_fwd, start, end)
        if sub.empty:
            continue
        deciled = _signed_decile_assign(sub)
        deciles = sorted(deciled["decile"].dropna().unique().tolist())
        if len(deciles) < 2:
            continue
        for h in horizons:
            bot = deciled.loc[deciled["decile"] == deciles[0], f"fwd_ret_{h}d"].dropna()
            top = deciled.loc[deciled["decile"] == deciles[-1], f"fwd_ret_{h}d"].dropna()
            if len(bot) < 5 or len(top) < 5:
                continue
            t_stat, p_val = ttest_ind(bot, top, equal_var=False, nan_policy="omit")
            ls_car = float(bot.mean() - top.mean())
            rows.append(
                {
                    "sub_period": label,
                    "start": start,
                    "end": end,
                    "horizon": h,
                    "n_long": int(len(bot)),
                    "n_short": int(len(top)),
                    "ls_car": ls_car,
                    "sign": "+" if ls_car > 0 else ("-" if ls_car < 0 else "0"),
                    "t_stat": float(t_stat),
                    "p_value": float(p_val),
                    "significant_at_t2": bool(abs(t_stat) >= SUB_PERIOD_T_FLOOR),
                }
            )
    return pd.DataFrame(rows)


def detect_sign_reversal(sub_table: pd.DataFrame) -> dict:
    """B2 Lock 5: flag any horizon where sub-period sign reverses."""
    if sub_table.empty:
        return {"sign_reversal_horizons": [], "any_reversal": False}
    reversals = []
    for h, sub in sub_table.groupby("horizon"):
        signs = set(sub["sign"].tolist())
        if "+" in signs and "-" in signs:
            reversals.append(int(h))
    return {"sign_reversal_horizons": reversals, "any_reversal": bool(reversals)}


def detect_inflated_n_trap(
    sub_table: pd.DataFrame,
    pooled_t_by_horizon: dict[int, float],
) -> dict:
    """B2 Lock 6: pooled significant + sub-period 1+ insignificant -> trap."""
    if sub_table.empty:
        return {"trap_horizons": [], "any_trap": False}
    traps = []
    for h, pooled_t in pooled_t_by_horizon.items():
        if abs(pooled_t) < SUB_PERIOD_T_FLOOR:
            continue
        sub_h = sub_table.loc[sub_table["horizon"] == h]
        if sub_h.empty:
            continue
        n_sub_signif = int(sub_h["significant_at_t2"].sum())
        if n_sub_signif < len(sub_h):  # at least one insignificant
            traps.append(int(h))
    return {"trap_horizons": traps, "any_trap": bool(traps)}


def pge_loo_per_subperiod(
    merged_signal_fwd: pd.DataFrame,
    horizons: tuple[int, ...] = FORWARD_HORIZONS_TRADING_DAYS,
) -> dict:
    """Sub-period PG&E LOO IC ratio per horizon."""
    rows = []
    for start, end, label in SUB_PERIODS:
        sub = _filter_period(merged_signal_fwd, start, end)
        if sub.empty:
            continue
        full = compute_ic_table(sub, horizons, ticker_exclude=None)
        resid = compute_ic_table(sub, horizons, ticker_exclude=PGE_TICKER)
        for h in horizons:
            f_ic = float(full.loc[full["horizon"] == h, "ic"].iloc[0]) if not full.empty else np.nan
            r_ic = float(resid.loc[resid["horizon"] == h, "ic"].iloc[0]) if not resid.empty else np.nan
            ratio = (abs(r_ic) / abs(f_ic)) if (f_ic and abs(f_ic) > 1e-6) else np.nan
            rows.append(
                {
                    "sub_period": label,
                    "horizon": h,
                    "full_ic": f_ic,
                    "residual_ic": r_ic,
                    "abs_residual_over_abs_full": ratio,
                    "p1_k6_pass_at_05_floor": bool(pd.notna(ratio) and ratio >= RESIDUAL_OVER_FULL_RATIO_FLOOR),
                }
            )
    df = pd.DataFrame(rows)
    if df.empty:
        return {"per_period_per_horizon": df, "any_period_fail": True}
    any_fail = bool(((df["p1_k6_pass_at_05_floor"] == False) & df["abs_residual_over_abs_full"].notna()).any())
    return {"per_period_per_horizon": df, "any_period_fail": any_fail}


def phase15_gate_k_decision(
    merged_signal_fwd: pd.DataFrame,
    pooled_t_by_horizon: dict[int, float],
    horizons: tuple[int, ...] = FORWARD_HORIZONS_TRADING_DAYS,
) -> dict:
    """Compose B2 Lock 5 + Lock 6 + PG&E LOO sub-period into the gate decision."""
    sub_table = sub_period_long_short_sign(merged_signal_fwd, horizons)
    reversal = detect_sign_reversal(sub_table)
    trap = detect_inflated_n_trap(sub_table, pooled_t_by_horizon)
    pge = pge_loo_per_subperiod(merged_signal_fwd, horizons)
    fail_reasons = []
    if reversal["any_reversal"]:
        fail_reasons.append(f"B2 Lock 5 sign-reversal at horizons {reversal['sign_reversal_horizons']}")
    if trap["any_trap"]:
        fail_reasons.append(f"B2 Lock 6 inflated-n trap at horizons {trap['trap_horizons']}")
    if pge["any_period_fail"]:
        fail_reasons.append("PG&E LOO sub-period ratio below 0.50 floor")
    decision = "PASS" if not fail_reasons else "FROZEN_TWO_LAYER"
    return {
        "sub_period_table": sub_table,
        "sign_reversal": reversal,
        "inflated_n_trap": trap,
        "pge_loo_subperiod": pge["per_period_per_horizon"],
        "pge_loo_any_period_fail": pge["any_period_fail"],
        "fail_reasons": fail_reasons,
        "decision": decision,
    }
