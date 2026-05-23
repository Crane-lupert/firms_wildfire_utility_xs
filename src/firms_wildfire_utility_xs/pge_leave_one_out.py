"""Phase 1 Step 1.3 — PG&E leave-one-out information coefficient.

CLAUDE.md s1.5 lock (P0-K3 CRITICAL + P1-K6 binding):
  Full-sample IC vs PG&E-drop residual IC, residual / full >= 0.5 PASS.
  residual IC < 0.30 absolute -> ABANDON (single-firm dominance).

IC defined here as Spearman rank correlation between pixel_zscore (signal at
time t per ticker) and forward equity return at horizon h. Computed pooled
across all (ticker, date) observations within the sample window.

Horizons evaluated: T+1, T+5, T+21, T+63, T+90 trading days post detection
(CLAUDE.md s1.11 lock).
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

FORWARD_HORIZONS_TRADING_DAYS = (1, 5, 21, 63, 90)

ABS_IC_FLOOR_ABANDON = 0.30  # P0-K3 CRITICAL absolute floor
RESIDUAL_OVER_FULL_RATIO_FLOOR = 0.50  # P1-K6 binding ratio
PGE_TICKER = "PCG"


def _build_forward_returns(equity_long: pd.DataFrame, horizons: tuple[int, ...]) -> pd.DataFrame:
    """Add fwd_ret_h columns (continuously compounded over h trading days).

    Input columns: ticker, date, log_return. Per-ticker forward sum of log_return
    over each horizon, expressed as cumulative log-return at +h trading days.
    """
    if equity_long.empty:
        cols = ["ticker", "date"] + [f"fwd_ret_{h}d" for h in horizons]
        return pd.DataFrame(columns=cols)
    eq = equity_long.sort_values(["ticker", "date"]).copy()
    eq["date"] = pd.to_datetime(eq["date"])
    for h in horizons:
        eq[f"fwd_ret_{h}d"] = (
            eq.groupby("ticker")["log_return"]
            .transform(lambda s: s.shift(-1).rolling(window=h, min_periods=h).sum())
        )
    return eq


def merge_signal_forward(
    zscore_panel: pd.DataFrame,
    forward_returns: pd.DataFrame,
) -> pd.DataFrame:
    """Inner-join FIRMS z-score signal at date t with equity forward returns at t.

    The pixel_zscore at acq_date t represents an event observable that day,
    aligned to the next trading day's open as the entry timestamp.
    """
    sig = zscore_panel.copy()
    sig["acq_date"] = pd.to_datetime(sig["acq_date"])
    # Align FIRMS calendar day -> next NYSE trading day for entry timing
    # Simple approach: merge on equal date, then rely on log_return shift(-1)
    # in _build_forward_returns to skip to t+1.
    eq = forward_returns.copy()
    eq["date"] = pd.to_datetime(eq["date"])
    return sig.merge(eq, left_on=["ticker", "acq_date"], right_on=["ticker", "date"], how="inner")


def information_coefficient(
    signal: pd.Series,
    forward_return: pd.Series,
) -> tuple[float, int]:
    """Pooled Spearman rank correlation between signal and forward return.

    Drops NaN pairs. Returns (rho, n_obs).
    """
    df = pd.DataFrame({"s": signal, "r": forward_return}).dropna()
    if len(df) < 30:
        return float("nan"), len(df)
    rho, _ = spearmanr(df["s"], df["r"])
    return float(rho), int(len(df))


def compute_ic_table(
    merged: pd.DataFrame,
    horizons: tuple[int, ...] = FORWARD_HORIZONS_TRADING_DAYS,
    ticker_exclude: str | None = None,
) -> pd.DataFrame:
    """IC at each horizon, optionally excluding one ticker (for LOO)."""
    df = merged.copy()
    if ticker_exclude is not None:
        df = df.loc[df["ticker"] != ticker_exclude]
    rows = []
    for h in horizons:
        rho, n = information_coefficient(df["pixel_zscore"], df[f"fwd_ret_{h}d"])
        rows.append({"horizon": h, "ic": rho, "n_obs": n, "ticker_excluded": ticker_exclude})
    return pd.DataFrame(rows)


def pge_leave_one_out(
    zscore_panel: pd.DataFrame,
    equity_long: pd.DataFrame,
    horizons: tuple[int, ...] = FORWARD_HORIZONS_TRADING_DAYS,
) -> dict:
    """P0-K3 / P1-K6 binding gate.

    Returns dict with:
      full_ic_by_horizon: DataFrame
      residual_ic_by_horizon: DataFrame (PG&E excluded)
      ratio_by_horizon: residual_ic / full_ic
      p0_k3_pass: bool (max |residual_ic| >= ABS_IC_FLOOR_ABANDON)
      p1_k6_pass: bool (min(|residual_ic / full_ic|) >= RESIDUAL_OVER_FULL_RATIO_FLOOR at horizons where |full_ic| >= 0.01)
      decision: 'PASS' | 'P0_K3_ABANDON' | 'P1_K6_FROZEN_TWO_LAYER' | 'MARGINAL'
    """
    fwd = _build_forward_returns(equity_long, horizons)
    merged = merge_signal_forward(zscore_panel, fwd)
    full = compute_ic_table(merged, horizons, ticker_exclude=None)
    resid = compute_ic_table(merged, horizons, ticker_exclude=PGE_TICKER)

    full_dict = {int(r["horizon"]): r["ic"] for _, r in full.iterrows()}
    resid_dict = {int(r["horizon"]): r["ic"] for _, r in resid.iterrows()}
    ratio_rows = []
    for h in horizons:
        f_ic = full_dict.get(h, np.nan)
        r_ic = resid_dict.get(h, np.nan)
        ratio = (r_ic / f_ic) if (f_ic and not np.isnan(f_ic) and abs(f_ic) > 1e-6) else np.nan
        ratio_rows.append(
            {
                "horizon": h,
                "full_ic": f_ic,
                "residual_ic": r_ic,
                "abs_residual_over_abs_full": (
                    abs(r_ic) / abs(f_ic) if (f_ic and abs(f_ic) > 1e-6) else np.nan
                ),
                "signed_ratio": ratio,
            }
        )
    ratios = pd.DataFrame(ratio_rows)

    max_abs_resid = ratios["residual_ic"].abs().max()
    p0_k3_pass = bool(pd.notna(max_abs_resid) and max_abs_resid >= ABS_IC_FLOOR_ABANDON)

    # Evaluate P1-K6 ratio floor only over horizons where full_ic is non-trivial
    meaningful = ratios.loc[ratios["full_ic"].abs() >= 0.01]
    if meaningful.empty:
        p1_k6_pass = False
        p1_k6_reason = "no horizon with |full_ic| >= 0.01"
    else:
        min_ratio = meaningful["abs_residual_over_abs_full"].min()
        p1_k6_pass = bool(pd.notna(min_ratio) and min_ratio >= RESIDUAL_OVER_FULL_RATIO_FLOOR)
        p1_k6_reason = f"min |resid/full|={min_ratio:.3f} vs floor {RESIDUAL_OVER_FULL_RATIO_FLOOR}"

    if not p0_k3_pass:
        decision = "P0_K3_ABANDON"
    elif not p1_k6_pass:
        decision = "P1_K6_FROZEN_TWO_LAYER"
    else:
        decision = "PASS"

    return {
        "full_ic_by_horizon": full,
        "residual_ic_by_horizon": resid,
        "ratio_by_horizon": ratios,
        "p0_k3_pass": p0_k3_pass,
        "p1_k6_pass": p1_k6_pass,
        "p1_k6_reason": p1_k6_reason,
        "decision": decision,
    }
