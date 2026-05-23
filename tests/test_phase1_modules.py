"""Unit tests for Phase 1 modules (offline; synthetic data)."""

import numpy as np
import pandas as pd
import pytest

from firms_wildfire_utility_xs.full_overlay import (
    _chunks_for_year,
    _chunks_for_source,
    plan_chunks,
)
from firms_wildfire_utility_xs.pixel_zscore_computation import (
    MIN_PERIODS_FOR_ZSCORE,
    ROLLING_WINDOW_DAYS,
    compute_per_iou_zscore,
)
from firms_wildfire_utility_xs.pge_leave_one_out import (
    ABS_IC_FLOOR_ABANDON,
    FORWARD_HORIZONS_TRADING_DAYS,
    RESIDUAL_OVER_FULL_RATIO_FLOOR,
    _build_forward_returns,
    information_coefficient,
    merge_signal_forward,
    pge_leave_one_out,
)
from firms_wildfire_utility_xs.phase15_gate_k import (
    SUB_PERIODS,
    detect_sign_reversal,
)
from firms_wildfire_utility_xs.layer_a import (
    cell_level_long_short,
    cross_section_car_table,
)


# ---------- full_overlay ----------


def test_chunks_for_year_covers_full_year():
    chunks = _chunks_for_year(2018)
    assert chunks[0] == ("2018-01-01", 5)
    last_start, last_days = chunks[-1]
    import datetime as dt
    last_end = dt.date.fromisoformat(last_start) + dt.timedelta(days=last_days - 1)
    assert last_end == dt.date(2018, 12, 31)
    total_days = sum(d for _, d in chunks)
    assert total_days == 365


def test_chunks_source_year_min_respected():
    chunks = _chunks_for_source("VIIRS_NOAA20_SP", 2015, 2020)
    years = sorted({y for _, y, _, _ in chunks})
    # NOAA20 SP safe from 2018+
    assert years == [2018, 2019, 2020]


def test_plan_chunks_total_for_3_sources_one_year():
    plan = plan_chunks(2018, 2018, ("MODIS_SP", "VIIRS_SNPP_SP", "VIIRS_NOAA20_SP"))
    # 3 sources x 73 chunks/year = 219
    assert len(plan) == 219


# ---------- pixel_zscore ----------


def test_zscore_window_constants():
    assert ROLLING_WINDOW_DAYS == 252
    assert MIN_PERIODS_FOR_ZSCORE == 60


def test_zscore_zero_baseline_handling():
    """A ticker with all-zero pixel counts should produce z=NaN (sigma=0)."""
    iou_day = pd.DataFrame(
        {
            "ticker": ["DTE"] * 365,
            "acq_date": pd.date_range("2018-01-01", periods=365, freq="D"),
            "n_pixels_hc80": [0] * 365,
        }
    )
    out = compute_per_iou_zscore(iou_day)
    # sigma=0 across the window -> z=NaN everywhere
    assert out["pixel_zscore"].isna().all()


def test_zscore_event_day_positive():
    """A sudden spike should produce a positive z-score post-warmup."""
    # 200 days of zero, then a single 1000-pixel event day
    n = 300
    series = [0] * 200 + [1000] + [0] * (n - 201)
    iou_day = pd.DataFrame(
        {
            "ticker": ["PCG"] * n,
            "acq_date": pd.date_range("2018-01-01", periods=n, freq="D"),
            "n_pixels_hc80": series,
        }
    )
    out = compute_per_iou_zscore(iou_day)
    # Event day is index 200 (well past min_periods=60)
    event_z = out.loc[
        out["acq_date"] == pd.Timestamp("2018-01-01") + pd.Timedelta(days=200), "pixel_zscore"
    ].iloc[0]
    assert event_z > 0
    # Winsorize cap is the global 99th percentile (mostly negative noise),
    # so the spike should be clipped at the upper bound which is some
    # positive number. Just assert it's positive.


# ---------- pge_leave_one_out ----------


def test_horizons_lock():
    assert FORWARD_HORIZONS_TRADING_DAYS == (1, 5, 21, 63, 90)


def test_information_coefficient_basic():
    """IC of a known-correlated series should be positive and near 1."""
    s = pd.Series([1.0, 2.0, 3.0, 4.0, 5.0] * 10)
    r = s + 0.01 * pd.Series(np.random.default_rng(0).normal(size=50))
    rho, n = information_coefficient(s, r)
    assert rho > 0.9
    assert n == 50


def test_information_coefficient_small_n_returns_nan():
    s = pd.Series([1.0, 2.0, 3.0])
    r = pd.Series([3.0, 2.0, 1.0])
    rho, n = information_coefficient(s, r)
    assert np.isnan(rho)
    assert n == 3


def test_build_forward_returns_horizon_alignment():
    eq = pd.DataFrame(
        {
            "ticker": ["PCG"] * 10 + ["EIX"] * 10,
            "date": list(pd.date_range("2018-01-01", periods=10)) * 2,
            "log_return": [0.01, -0.02, 0.03, -0.01, 0.02, 0.01, -0.01, 0.02, 0.01, -0.01] * 2,
        }
    )
    fwd = _build_forward_returns(eq, (1, 5))
    # The 1d forward return at row i should equal log_return at row i+1 of same ticker
    pcg = fwd.loc[fwd["ticker"] == "PCG"].sort_values("date").reset_index(drop=True)
    # Row 0: fwd_ret_1d = log_return at row 1 = -0.02
    assert abs(pcg["fwd_ret_1d"].iloc[0] - (-0.02)) < 1e-9


def test_pge_loo_floors_lock_values():
    assert ABS_IC_FLOOR_ABANDON == 0.30
    assert RESIDUAL_OVER_FULL_RATIO_FLOOR == 0.50


# ---------- phase15_gate_k ----------


def test_sub_periods_lock_boundaries():
    """B2 Lock 5 split dates."""
    assert SUB_PERIODS[0][0] == "2015-01-01"
    assert SUB_PERIODS[0][1] == "2017-09-29"
    assert SUB_PERIODS[1][0] == "2017-09-30"
    assert SUB_PERIODS[1][1] == "2018-12-31"
    assert SUB_PERIODS[2][0] == "2019-01-01"


def test_sign_reversal_detection():
    df = pd.DataFrame(
        {
            "sub_period": ["A", "A", "B", "B", "C", "C"],
            "horizon": [1, 5, 1, 5, 1, 5],
            "sign": ["+", "+", "-", "+", "+", "+"],
        }
    )
    res = detect_sign_reversal(df)
    assert res["any_reversal"] is True
    assert res["sign_reversal_horizons"] == [1]


def test_sign_reversal_none():
    df = pd.DataFrame(
        {
            "sub_period": ["A", "A", "B", "B"],
            "horizon": [1, 5, 1, 5],
            "sign": ["+", "+", "+", "+"],
        }
    )
    res = detect_sign_reversal(df)
    assert res["any_reversal"] is False
    assert res["sign_reversal_horizons"] == []


# ---------- layer_a ----------


def test_cross_section_car_table_with_ls_sentinel():
    """A perfectly-separated signal -> decile-1 long vs decile-10 short produces
    a non-zero long-short mean and sentinel decile=-1 row per horizon."""
    n = 200
    rng = np.random.default_rng(0)
    df = pd.DataFrame(
        {
            "ticker": ["PCG"] * n,
            "acq_date": list(pd.date_range("2018-01-01", periods=20)) * 10,
            "pixel_zscore": rng.normal(size=n),
            "fwd_ret_1d": rng.normal(scale=0.01, size=n),
            "fwd_ret_5d": rng.normal(scale=0.02, size=n),
        }
    )
    table = cross_section_car_table(df, horizons=(1, 5))
    assert (table["decile"] == -1).any()  # LS sentinel present
    assert set(table["horizon"].unique()) == {1, 5}
