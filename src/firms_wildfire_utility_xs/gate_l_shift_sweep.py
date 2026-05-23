"""Phase 2 Step 2.5 — Gate L CalFire perimeter shift sweep (P2-K3 binding).

CLAUDE.md s1.6 + s1.11 lock:
  Shift the FIRMS-pixel detection signal forward by 1..7 trading days
  before entry. shift_n / shift_1 Sharpe ratio >= 0.5 -> lag-exploitation
  framing is real. ratio < 0.5 -> narrow novel residual disappears
  (P2-K3 -> frozen-two-layer).

Implementation: for each shift `s` in {1..7}, take the original (ticker, t)
detection signal and entry the next trading day at t + s (instead of t + 1).
Holding horizon stays the same (T+1..T+90 from entry).
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from .layer_d import (
    NET_SHARPE_BINDING_FLOOR,
    annualized_cost_bp,
    build_decile_ls_portfolio,
    net_of_cost_returns,
    sharpe_annualized,
    xlu_hedged_ls,
)
from .pge_leave_one_out import FORWARD_HORIZONS_TRADING_DAYS

SHIFT_DAYS_RANGE = (1, 2, 3, 4, 5, 6, 7)
GATE_L_RATIO_FLOOR = 0.50  # P0-K4 / P2-K3 binding


def _shifted_forward_returns(
    equity_long: pd.DataFrame,
    horizons: tuple[int, ...],
    shift_days: int,
) -> pd.DataFrame:
    """Forward-shifted log returns: entry at t + shift, exit at t + shift + h."""
    eq = equity_long.sort_values(["ticker", "date"]).copy()
    eq["date"] = pd.to_datetime(eq["date"])
    for h in horizons:
        eq[f"fwd_ret_{h}d"] = (
            eq.groupby("ticker")["log_return"]
            .transform(lambda s: s.shift(-shift_days).rolling(window=h, min_periods=h).sum())
        )
    return eq


def gate_l_sweep(
    zscore_panel: pd.DataFrame,
    equity_long: pd.DataFrame,
    xlu_long: pd.DataFrame,
    horizons: tuple[int, ...] = FORWARD_HORIZONS_TRADING_DAYS,
    shift_days_range: tuple[int, ...] = SHIFT_DAYS_RANGE,
) -> pd.DataFrame:
    """For each shift in shift_days_range, compute XLU-hedged net Sharpe at every
    horizon. Reports the ratio shift_n / shift_1 per horizon (CLAUDE.md s1.6).
    """
    from .pge_leave_one_out import merge_signal_forward

    sharpe_by_shift_horizon: dict[tuple[int, int], float] = {}
    n_obs_by_shift_horizon: dict[tuple[int, int], int] = {}
    for shift in shift_days_range:
        fwd = _shifted_forward_returns(equity_long, horizons, shift_days=shift)
        merged = merge_signal_forward(zscore_panel, fwd)
        for h in horizons:
            ls = build_decile_ls_portfolio(merged, horizon_days=h)
            hedged = xlu_hedged_ls(ls, xlu_long, horizon_days=h)
            net = net_of_cost_returns(hedged, horizon_days=h)
            sharpe = sharpe_annualized(net["ls_car_hedged_net"])
            sharpe_by_shift_horizon[(shift, h)] = sharpe
            n_obs_by_shift_horizon[(shift, h)] = int(net["ls_car_hedged_net"].dropna().shape[0])
    rows = []
    for h in horizons:
        base = sharpe_by_shift_horizon.get((shift_days_range[0], h), float("nan"))
        for shift in shift_days_range:
            sh = sharpe_by_shift_horizon.get((shift, h), float("nan"))
            ratio = (sh / base) if (pd.notna(sh) and pd.notna(base) and abs(base) > 1e-6) else float("nan")
            rows.append(
                {
                    "horizon": h,
                    "shift_days": shift,
                    "net_sharpe": sh,
                    "n_obs": n_obs_by_shift_horizon.get((shift, h), 0),
                    "ratio_vs_shift1": ratio,
                }
            )
    return pd.DataFrame(rows)


def gate_l_decision(sweep_table: pd.DataFrame) -> dict:
    """Apply CLAUDE.md s1.6 binding test.

    PASS if max(shift_7 sharpe / shift_1 sharpe) over horizons >= 0.50 AND
    shift_1 Sharpe itself is positive (otherwise ratio is meaningless).
    """
    if sweep_table.empty:
        return {"decision": "INSUFFICIENT_DATA", "reason": "empty sweep table"}
    shift7 = sweep_table.loc[sweep_table["shift_days"] == 7]
    shift1 = sweep_table.loc[sweep_table["shift_days"] == 1]
    if shift7.empty or shift1.empty:
        return {"decision": "INSUFFICIENT_DATA", "reason": "missing shift_1 or shift_7"}
    # Best horizon: pick the horizon where shift_1 net_sharpe is largest (positive)
    pos1 = shift1.loc[shift1["net_sharpe"] > 0]
    if pos1.empty:
        return {
            "decision": "NO_POSITIVE_SIGNAL_AT_SHIFT_1",
            "reason": "shift_1 net Sharpe non-positive at all horizons",
        }
    best_h = int(pos1.sort_values("net_sharpe", ascending=False).iloc[0]["horizon"])
    base = float(shift1.loc[shift1["horizon"] == best_h, "net_sharpe"].iloc[0])
    seven = shift7.loc[shift7["horizon"] == best_h]
    if seven.empty:
        return {"decision": "INSUFFICIENT_DATA", "best_horizon": best_h}
    seven_sharpe = float(seven["net_sharpe"].iloc[0])
    ratio = seven_sharpe / base if abs(base) > 1e-6 else float("nan")
    decision = "PASS" if pd.notna(ratio) and ratio >= GATE_L_RATIO_FLOOR else "FROZEN_TWO_LAYER"
    return {
        "decision": decision,
        "best_horizon": best_h,
        "shift_1_net_sharpe": base,
        "shift_7_net_sharpe": seven_sharpe,
        "shift_7_over_shift_1_ratio": ratio,
        "floor": GATE_L_RATIO_FLOOR,
    }
