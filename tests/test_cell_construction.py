"""Unit tests for cell_construction."""

import pandas as pd

from firms_wildfire_utility_xs.cell_construction import (
    EFFECTIVE_CELLS_MIN,
    PER_CELL_N_MIN,
    assign_cell,
    cell_decision,
    dedup_unique_tuples,
    effective_cells,
    per_cell_event_counts,
    season_tier,
)


def test_season_tier_peak_months():
    for m in (7, 8, 9, 10):
        assert season_tier(m) == "peak"


def test_season_tier_shoulder_months():
    for m in (4, 5, 6, 11):
        assert season_tier(m) == "shoulder"


def test_season_tier_off_months():
    for m in (12, 1, 2, 3):
        assert season_tier(m) == "off"


def test_assign_cell_pcg_camp_fire():
    cell = assign_cell("PCG", "2018-11-08")
    assert cell.iou_tier == "CA-major"
    assert cell.season_tier == "shoulder"


def test_dedup_unique_tuples_reduces_multi_pixel_event():
    df = pd.DataFrame(
        {
            "ticker": ["PCG"] * 5 + ["EIX"] * 3,
            "acq_date": ["2018-11-08"] * 5 + ["2018-11-09"] * 3,
            "latitude": [40.0, 40.01, 40.02, 40.03, 40.04, 34.0, 34.01, 34.02],
            "longitude": [-121.0] * 5 + [-118.0] * 3,
        }
    )
    dedup = dedup_unique_tuples(df)
    # 5 PCG pixels collapse to 1 tuple; 3 EIX pixels collapse to 1 tuple.
    assert len(dedup) == 2
    assert dedup.attrs["pre_dedup_raw_count"] == 8
    assert dedup.attrs["post_dedup_count"] == 2


def test_per_cell_event_counts_grouping():
    df = pd.DataFrame(
        {
            "ticker": ["PCG", "PCG", "EIX", "AEE", "DTE", "DTE"],
            "acq_date": [
                "2018-08-01",
                "2018-11-02",
                "2018-09-05",
                "2018-01-10",
                "2018-07-15",
                "2018-12-20",
            ],
        }
    )
    counts = per_cell_event_counts(df)
    rows = {(r["iou_tier"], r["season_tier"]): r["n_events"] for _, r in counts.iterrows()}
    assert rows[("CA-major", "peak")] == 2  # PCG Aug + EIX Sep
    assert rows[("CA-major", "shoulder")] == 1  # PCG Nov
    assert rows[("non-CA-low", "off")] == 2  # AEE Jan + DTE Dec
    assert rows[("non-CA-low", "peak")] == 1  # DTE Jul


def test_effective_cells_threshold_logic():
    per_cell = pd.DataFrame(
        {
            "iou_tier": ["a", "b", "c"],
            "season_tier": ["x", "y", "z"],
            "n_events": [PER_CELL_N_MIN, PER_CELL_N_MIN - 1, PER_CELL_N_MIN * 10],
            "n_min_pass": [True, False, True],
        }
    )
    assert effective_cells(per_cell) == 2


def test_cell_decision_bonferroni_modes():
    # 6+ effective cells -> BONF_12
    six_pass = pd.DataFrame(
        {
            "iou_tier": ["a"] * 6,
            "season_tier": ["x"] * 6,
            "n_events": [20] * 6,
            "n_min_pass": [True] * 6,
        }
    )
    d = cell_decision(six_pass)
    assert d["bonferroni_mode"] == "BONF_12"
    assert d["critical_t"] == 2.81

    # 4-5 effective cells -> BONF_6
    four_pass = six_pass.iloc[:4].copy()
    d2 = cell_decision(four_pass)
    assert d2["bonferroni_mode"] == "BONF_6"
    assert d2["critical_t"] == 2.64
    assert d2["pass_min"] == 2

    # <4 effective cells -> INSUFFICIENT
    three_pass = six_pass.iloc[:3].copy()
    d3 = cell_decision(three_pass)
    assert d3["bonferroni_mode"] == "INSUFFICIENT"


def test_per_cell_n_min_lock_value():
    # CLAUDE.md s1.7 F1-1 sample-thin relax from 20 -> 15
    assert PER_CELL_N_MIN == 15


def test_effective_cells_min_lock_value():
    # CLAUDE.md s1.11 effective cells floor
    assert EFFECTIVE_CELLS_MIN == 6
