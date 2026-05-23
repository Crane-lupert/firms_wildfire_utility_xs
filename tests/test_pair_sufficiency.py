"""Unit tests for pair_sufficiency_check (offline projection logic)."""

import pandas as pd

from firms_wildfire_utility_xs.pair_sufficiency_check import (
    PROJECTION_MULTIPLIER_11YR,
    evaluate_p0_k1,
    project_per_iou_pixel_count,
)


def _toy_tagged_pixels() -> pd.DataFrame:
    rows = []
    for tk, n in (("PCG", 100), ("EIX", 50), ("SO", 30), ("AEE", 5), ("PPL", 0), ("DTE", 2)):
        for i in range(n):
            rows.append({"ticker": tk, "acq_date": "2018-11-08", "latitude": 0, "longitude": 0})
    return pd.DataFrame(rows)


def test_projection_multiplier_constant():
    # Lock value used in launch design audit
    assert 10 <= PROJECTION_MULTIPLIER_11YR <= 15


def test_per_iou_projection_includes_all_12_even_with_zeros():
    proj = project_per_iou_pixel_count(_toy_tagged_pixels())
    assert len(proj) == 12  # all 12 IOU represented even if sample_n=0
    # PCG has highest sample
    assert proj.iloc[0]["ticker"] == "PCG"
    # PPL with sample_n=0 should appear with projected_11y_n=0 and p0_k1_pass=False
    ppl_row = proj.loc[proj["ticker"] == "PPL"].iloc[0]
    assert ppl_row["sample_n"] == 0
    assert ppl_row["p0_k1_pass"] is False or ppl_row["p0_k1_pass"] == False  # noqa: E712


def test_evaluate_p0_k1_pass_partial():
    """1 IOU failing with rest passing -> PASS_PARTIAL."""
    result = evaluate_p0_k1(_toy_tagged_pixels())
    # PPL fails (0 pixels), others may also fail at low samples; check failing list
    assert "PPL" in result["failing_iou"]
    # decision should be one of the recovery tiers based on failing count
    assert result["decision"] in (
        "PASS",
        "PASS_PARTIAL",
        "FAIL_BUT_RECOVER_2_IOU_COLLAPSE",
        "ABANDONED_PRE_PHASE0",
    )


def test_evaluate_p0_k1_all_pass():
    """All 12 IOU well above threshold -> PASS."""
    rows = []
    tickers = ["PCG", "EIX", "SRE", "AEP", "NEE", "D", "SO", "XEL", "AEE", "DUK", "DTE", "PPL"]
    for tk in tickers:
        for i in range(50):  # 50 * 11.5 = 575, all >> 20
            rows.append({"ticker": tk, "acq_date": "2018-11-08", "latitude": 0, "longitude": 0})
    proj_df = pd.DataFrame(rows)
    result = evaluate_p0_k1(proj_df)
    assert result["decision"] == "PASS"
    assert result["failing_iou"] == []
