"""Phase 2 Step 2.7 — Walk-forward 5-fold chronological CV.

CLAUDE.md s1.17 lock + s4 task 2.7:
  5-fold chronological split:
    fold 0: 2015-01-01..2017-12-31
    fold 1: 2018-01-01..2018-12-31
    fold 2: 2019-01-01..2020-12-31
    fold 3: 2021-01-01..2022-12-31
    fold 4: 2023-01-01..2025-12-31
  >= 3/5 folds positive net-cost Sharpe -> PASS (thin-event-study class relax,
  S3 Gate N v2 direct transfer; CLAUDE.md s1.17/s1.18)
"""

from __future__ import annotations

import pandas as pd

from .layer_d import (
    build_decile_ls_portfolio,
    net_of_cost_returns,
    sharpe_annualized,
    xlu_hedged_ls,
)

FOLDS = (
    ("2015-01-01", "2017-12-31", "fold_0_2015_2017"),
    ("2018-01-01", "2018-12-31", "fold_1_2018"),
    ("2019-01-01", "2020-12-31", "fold_2_2019_2020"),
    ("2021-01-01", "2022-12-31", "fold_3_2021_2022"),
    ("2023-01-01", "2025-12-31", "fold_4_2023_2025"),
)
WF_PASS_MIN = 3  # 3 of 5


def _filter_period(df: pd.DataFrame, start: str, end: str, date_col: str) -> pd.DataFrame:
    if date_col not in df.columns:
        return df.iloc[0:0]
    out = df.copy()
    out[date_col] = pd.to_datetime(out[date_col])
    mask = (out[date_col] >= pd.Timestamp(start)) & (out[date_col] <= pd.Timestamp(end))
    return out.loc[mask]


def walk_forward_evaluate(
    merged_signal_fwd: pd.DataFrame,
    xlu_long: pd.DataFrame,
    horizon_days: int = 5,
) -> pd.DataFrame:
    """One row per fold with net-cost XLU-hedged Sharpe.

    Picks horizon_days=5 by default (typical PEAD-analogue mid-horizon).
    """
    rows = []
    for start, end, label in FOLDS:
        sub = _filter_period(merged_signal_fwd, start, end, "acq_date")
        if sub.empty:
            rows.append({"fold": label, "start": start, "end": end, "n_obs": 0, "net_sharpe": float("nan"), "fold_pass": False})
            continue
        ls = build_decile_ls_portfolio(sub, horizon_days=horizon_days)
        hedged = xlu_hedged_ls(ls, xlu_long, horizon_days=horizon_days)
        net = net_of_cost_returns(hedged, horizon_days=horizon_days)
        sharpe = sharpe_annualized(net["ls_car_hedged_net"])
        rows.append(
            {
                "fold": label,
                "start": start,
                "end": end,
                "n_obs": int(net["ls_car_hedged_net"].dropna().shape[0]),
                "net_sharpe": sharpe,
                "fold_pass": bool(pd.notna(sharpe) and sharpe > 0.0),
            }
        )
    return pd.DataFrame(rows)


def walk_forward_decision(wf_table: pd.DataFrame) -> dict:
    if wf_table.empty:
        return {"decision": "INSUFFICIENT_DATA", "pass_count": 0, "of_total": len(FOLDS)}
    pass_count = int(wf_table["fold_pass"].sum())
    decision = "PASS" if pass_count >= WF_PASS_MIN else "FROZEN_TWO_LAYER"
    return {
        "decision": decision,
        "pass_count": pass_count,
        "of_total": len(FOLDS),
        "pass_min": WF_PASS_MIN,
    }
