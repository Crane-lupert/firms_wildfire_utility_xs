"""Phase 2 Step 2.1-2.2-2.3 — Layer D tradability (decile L/S + XLU hedge + cost).

CLAUDE.md s2 + s4 task 2.1-2.3 locks:
  L = bottom decile pixel-zscore (low ignition, clean signal) -> LONG IOU equity
  S = top decile pixel-zscore (high ignition, liability) -> SHORT IOU equity
  Stratum: IOU-tier x season-tier (Bonferroni cells)
  Equal-weight intra-decile
  Hold T+1 ~ T+90 trading days, market-neutral cross-section
  XLU 1xbeta systemic utility ETF hedge (D8 architecture answered + utility class)
  Cost ~ 6bp roundtrip (utility low-cost class)
  Net Sharpe binding floor 0.35 XLU-hedged
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from .layer_a import _signed_decile_assign
from .pge_leave_one_out import FORWARD_HORIZONS_TRADING_DAYS

# Cost regime (CLAUDE.md s1.19): equity rebalance bid-ask half-spread x 2
# (round-trip) ~3bp + market impact ~1bp + borrow 30bp annualized = ~6bp
# roundtrip. Utility low-cost class.
ROUNDTRIP_COST_BP = 6.0  # basis points

# Net Sharpe locks (CLAUDE.md s1.15 / s1.19)
NET_SHARPE_BINDING_FLOOR = 0.35  # P2-K1 lower bound for LAYER A LOCKED
NET_SHARPE_KILL_FLOOR = 0.20  # P2-K1 hard kill below this

# Gross alpha / annual cost (CLAUDE.md s1.19)
GATE_M_GROSS_OVER_COST_MIN = 2.0  # P2-K4 binding


def build_decile_ls_portfolio(
    merged_signal_fwd: pd.DataFrame,
    horizon_days: int = 5,
) -> pd.DataFrame:
    """Build daily decile L/S portfolio with intra-decile equal weights.

    Returns one row per acq_date with the realized LS-CAR at the given holding
    horizon. The LS spread = bottom_decile_mean_fwd_ret - top_decile_mean_fwd_ret.

    Parameters
    ----------
    merged_signal_fwd: signal x forward-return panel (must contain `pixel_zscore`,
        `fwd_ret_{horizon_days}d`, `acq_date`, `ticker`).
    horizon_days: trading-day holding horizon.
    """
    fwd_col = f"fwd_ret_{horizon_days}d"
    if fwd_col not in merged_signal_fwd.columns:
        raise ValueError(f"missing forward-return column {fwd_col!r}")
    df = _signed_decile_assign(merged_signal_fwd).dropna(subset=[fwd_col]).copy()
    if df.empty:
        return pd.DataFrame(columns=["acq_date", "ls_car", "n_long", "n_short"])
    daily = df.groupby("acq_date").apply(
        lambda g: pd.Series(
            {
                "ls_car": (
                    g.loc[g["decile"] == g["decile"].min(), fwd_col].mean()
                    - g.loc[g["decile"] == g["decile"].max(), fwd_col].mean()
                ),
                "n_long": int((g["decile"] == g["decile"].min()).sum()),
                "n_short": int((g["decile"] == g["decile"].max()).sum()),
            }
        ),
        include_groups=False,
    ).reset_index()
    return daily


def xlu_hedged_ls(
    ls_daily: pd.DataFrame,
    xlu_long: pd.DataFrame,
    horizon_days: int,
    beta: float = 1.0,
) -> pd.DataFrame:
    """Subtract XLU 1xbeta return over the same holding horizon.

    LS_hedged = LS_raw - beta * XLU_fwd_ret_h
    """
    if ls_daily.empty:
        return ls_daily.copy()
    xlu = xlu_long.copy()
    xlu["date"] = pd.to_datetime(xlu["date"])
    xlu = xlu.sort_values("date").reset_index(drop=True)
    xlu["xlu_fwd_h"] = (
        xlu["log_return"].shift(-1).rolling(window=horizon_days, min_periods=horizon_days).sum()
    )
    out = ls_daily.copy()
    out["acq_date"] = pd.to_datetime(out["acq_date"])
    out = out.merge(xlu[["date", "xlu_fwd_h"]], left_on="acq_date", right_on="date", how="left")
    out["ls_car_hedged"] = out["ls_car"] - beta * out["xlu_fwd_h"]
    return out


def annualized_cost_bp(horizon_days: int, roundtrip_cost_bp: float = ROUNDTRIP_COST_BP) -> float:
    """Convert per-roundtrip bp cost to an annualized cost given the holding horizon.

    Assume 252 trading days/yr; rebalances = 252 / horizon_days.
    """
    rebalances_per_year = 252.0 / max(horizon_days, 1)
    return roundtrip_cost_bp * rebalances_per_year


def net_of_cost_returns(
    ls_hedged_daily: pd.DataFrame,
    horizon_days: int,
    cost_bp_per_roundtrip: float = ROUNDTRIP_COST_BP,
) -> pd.DataFrame:
    """Subtract per-rebalance cost from each LS observation.

    Per-rebalance cost = roundtrip_cost_bp / 10000 (proportional log-return drag).
    """
    if ls_hedged_daily.empty:
        return ls_hedged_daily.copy()
    out = ls_hedged_daily.copy()
    per_rebal_cost = cost_bp_per_roundtrip / 10000.0
    # Each LS observation realises one rebalance cost (entry+exit pair).
    out["ls_car_hedged_net"] = out["ls_car_hedged"] - per_rebal_cost
    return out


def sharpe_annualized(daily_ret: pd.Series, periods_per_year: int = 252) -> float:
    """Annualized Sharpe = mean(daily_ret) / std(daily_ret) * sqrt(periods)."""
    ret = pd.Series(daily_ret).dropna()
    if len(ret) < 30 or ret.std(ddof=0) < 1e-12:
        return float("nan")
    return float(ret.mean() / ret.std(ddof=0) * np.sqrt(periods_per_year))


def evaluate_layer_d(
    merged_signal_fwd: pd.DataFrame,
    xlu_long: pd.DataFrame,
    horizons: tuple[int, ...] = FORWARD_HORIZONS_TRADING_DAYS,
) -> pd.DataFrame:
    """Net Sharpe at 5 horizons + gross/cost ratio.

    Returns one row per horizon with:
      gross_sharpe (XLU-hedged, pre-cost)
      net_sharpe (XLU-hedged, post-cost)
      annual_cost_bp
      gross_alpha_bp (mean LS-hedged * sqrt(252) * 10000 — rough annual return bp)
      gross_over_cost_ratio
      p2_k1_pass (net_sharpe >= NET_SHARPE_BINDING_FLOOR)
      p2_k4_pass (gross_alpha / annual_cost >= GATE_M_GROSS_OVER_COST_MIN)
    """
    rows = []
    for h in horizons:
        ls = build_decile_ls_portfolio(merged_signal_fwd, horizon_days=h)
        hedged = xlu_hedged_ls(ls, xlu_long, horizon_days=h)
        net = net_of_cost_returns(hedged, horizon_days=h)
        gross_sharpe = sharpe_annualized(net["ls_car_hedged"])
        net_sharpe = sharpe_annualized(net["ls_car_hedged_net"])
        annual_cost = annualized_cost_bp(h)
        annual_return_bp = float(net["ls_car_hedged"].mean()) * (252.0 / h) * 10000.0 if not net.empty else float("nan")
        gross_over_cost = (annual_return_bp / annual_cost) if (pd.notna(annual_return_bp) and annual_cost > 1e-6) else float("nan")
        rows.append(
            {
                "horizon": h,
                "n_obs": int(net["ls_car_hedged_net"].dropna().shape[0]),
                "gross_sharpe": gross_sharpe,
                "net_sharpe": net_sharpe,
                "annual_cost_bp": round(annual_cost, 1),
                "annual_return_bp": annual_return_bp,
                "gross_over_cost_ratio": gross_over_cost,
                "p2_k1_pass_binding": bool(pd.notna(net_sharpe) and net_sharpe >= NET_SHARPE_BINDING_FLOOR),
                "p2_k1_kill": bool(pd.notna(net_sharpe) and net_sharpe < NET_SHARPE_KILL_FLOOR),
                "p2_k4_pass": bool(pd.notna(gross_over_cost) and gross_over_cost >= GATE_M_GROSS_OVER_COST_MIN),
            }
        )
    return pd.DataFrame(rows)
