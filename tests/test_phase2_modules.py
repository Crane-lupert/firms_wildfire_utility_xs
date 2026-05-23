"""Unit tests for Phase 2 modules (Layer D, Gate L, walk-forward)."""

import numpy as np
import pandas as pd
import pytest

from firms_wildfire_utility_xs.layer_d import (
    GATE_M_GROSS_OVER_COST_MIN,
    NET_SHARPE_BINDING_FLOOR,
    NET_SHARPE_KILL_FLOOR,
    ROUNDTRIP_COST_BP,
    annualized_cost_bp,
    sharpe_annualized,
)
from firms_wildfire_utility_xs.gate_l_shift_sweep import (
    GATE_L_RATIO_FLOOR,
    SHIFT_DAYS_RANGE,
    gate_l_decision,
)
from firms_wildfire_utility_xs.walk_forward_cv import (
    FOLDS,
    WF_PASS_MIN,
    walk_forward_decision,
)


# ---------- layer_d locks ----------


def test_cost_lock_values():
    assert ROUNDTRIP_COST_BP == 6.0  # CLAUDE.md s1.19 utility low-cost class
    assert NET_SHARPE_BINDING_FLOOR == 0.35
    assert NET_SHARPE_KILL_FLOOR == 0.20
    assert GATE_M_GROSS_OVER_COST_MIN == 2.0


def test_annualized_cost_increases_with_higher_frequency():
    # Holding 1 day -> 252 rebalances/year
    c1 = annualized_cost_bp(1)
    c5 = annualized_cost_bp(5)
    c63 = annualized_cost_bp(63)
    # More rebalances -> higher annual cost
    assert c1 > c5 > c63
    assert abs(c1 - 252 * ROUNDTRIP_COST_BP) < 1e-6
    assert abs(c5 - (252.0 / 5) * ROUNDTRIP_COST_BP) < 1e-6


def test_sharpe_annualized_constant_signal():
    """Mean-0 noise has Sharpe ~= 0."""
    rng = np.random.default_rng(0)
    returns = pd.Series(rng.normal(scale=0.01, size=1000))
    s = sharpe_annualized(returns)
    assert abs(s) < 1.5  # noise-only Sharpe near 0 (some sampling noise)


def test_sharpe_annualized_positive_drift():
    """Positive mean returns -> positive Sharpe."""
    returns = pd.Series([0.001] * 252 + [-0.0005] * 252)  # net positive
    s = sharpe_annualized(returns)
    # Mean = 0.00025, std stable -> positive Sharpe
    assert s > 0


# ---------- gate_l ----------


def test_shift_range_lock():
    assert SHIFT_DAYS_RANGE == (1, 2, 3, 4, 5, 6, 7)
    assert GATE_L_RATIO_FLOOR == 0.50


def test_gate_l_decision_pass():
    sweep = pd.DataFrame(
        {
            "horizon": [5, 5, 5, 5, 5, 5, 5],
            "shift_days": [1, 2, 3, 4, 5, 6, 7],
            "net_sharpe": [1.0, 0.95, 0.9, 0.85, 0.8, 0.75, 0.7],  # decay ~30% over 7d
            "n_obs": [100] * 7,
            "ratio_vs_shift1": [1.0, 0.95, 0.9, 0.85, 0.8, 0.75, 0.7],
        }
    )
    decision = gate_l_decision(sweep)
    assert decision["decision"] == "PASS"
    assert decision["shift_7_over_shift_1_ratio"] == pytest.approx(0.70)


def test_gate_l_decision_fail_decay_too_fast():
    sweep = pd.DataFrame(
        {
            "horizon": [5, 5, 5, 5, 5, 5, 5],
            "shift_days": [1, 2, 3, 4, 5, 6, 7],
            "net_sharpe": [1.0, 0.7, 0.5, 0.3, 0.2, 0.1, 0.05],  # decay ~95%
            "n_obs": [100] * 7,
            "ratio_vs_shift1": [1.0, 0.7, 0.5, 0.3, 0.2, 0.1, 0.05],
        }
    )
    decision = gate_l_decision(sweep)
    assert decision["decision"] == "FROZEN_TWO_LAYER"


def test_gate_l_decision_no_positive_signal_at_shift_1():
    sweep = pd.DataFrame(
        {
            "horizon": [1, 1, 1, 1, 1, 1, 1],
            "shift_days": [1, 2, 3, 4, 5, 6, 7],
            "net_sharpe": [-0.5, -0.4, -0.3, -0.2, -0.1, 0.0, 0.1],
            "n_obs": [100] * 7,
            "ratio_vs_shift1": [1.0, 0.8, 0.6, 0.4, 0.2, 0.0, -0.2],
        }
    )
    decision = gate_l_decision(sweep)
    assert decision["decision"] == "NO_POSITIVE_SIGNAL_AT_SHIFT_1"


# ---------- walk_forward_cv ----------


def test_folds_lock():
    assert len(FOLDS) == 5
    assert FOLDS[0][0] == "2015-01-01"
    assert FOLDS[-1][1] == "2025-12-31"
    assert WF_PASS_MIN == 3  # thin-event-study class relax


def test_walk_forward_decision_pass_3_of_5():
    wf = pd.DataFrame(
        {
            "fold": ["a", "b", "c", "d", "e"],
            "net_sharpe": [0.5, -0.1, 0.3, 0.4, -0.2],
            "fold_pass": [True, False, True, True, False],
        }
    )
    decision = walk_forward_decision(wf)
    assert decision["decision"] == "PASS"
    assert decision["pass_count"] == 3


def test_walk_forward_decision_fail_2_of_5():
    wf = pd.DataFrame(
        {
            "fold": ["a", "b", "c", "d", "e"],
            "net_sharpe": [0.5, -0.1, -0.3, 0.4, -0.2],
            "fold_pass": [True, False, False, True, False],
        }
    )
    decision = walk_forward_decision(wf)
    assert decision["decision"] == "FROZEN_TWO_LAYER"
    assert decision["pass_count"] == 2
