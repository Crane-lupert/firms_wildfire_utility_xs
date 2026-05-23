"""Unit tests for iou_universe_builder."""

import pytest

from firms_wildfire_utility_xs.iou_universe_builder import (
    CA_MAJOR,
    IOU_UNIVERSE,
    NON_CA_FIRE_EXPOSED,
    NON_CA_LOW,
    all_subsidiary_names,
    firm_by_ticker,
    ticker_for_subsidiary,
    universe_summary,
)


def test_universe_size_12():
    assert len(IOU_UNIVERSE) == 12


def test_all_tickers_unique():
    tickers = [f.ticker for f in IOU_UNIVERSE]
    assert len(set(tickers)) == 12


def test_pcg_in_ca_major():
    pcg = firm_by_ticker("PCG")
    assert pcg.tier is CA_MAJOR
    assert "PACIFIC GAS & ELECTRIC CO." in pcg.hifld_subsidiary_names


def test_pcg_eix_sre_only_ca_major():
    ca_major = [f.ticker for f in IOU_UNIVERSE if f.tier is CA_MAJOR]
    assert sorted(ca_major) == ["EIX", "PCG", "SRE"]


def test_ticker_for_subsidiary_round_trip():
    assert ticker_for_subsidiary("PACIFIC GAS & ELECTRIC CO.") == "PCG"
    assert ticker_for_subsidiary("FLORIDA POWER & LIGHT CO") == "NEE"
    assert ticker_for_subsidiary("DTE ELECTRIC COMPANY") == "DTE"
    assert ticker_for_subsidiary("not a real utility") is None


def test_aep_has_multiple_subsidiaries():
    aep = firm_by_ticker("AEP")
    assert len(aep.hifld_subsidiary_names) >= 5


def test_unknown_ticker_raises():
    with pytest.raises(KeyError):
        firm_by_ticker("ZZZ")


def test_summary_subsidiary_count():
    s = universe_summary()
    assert s["count"] == 12
    assert s["subsidiary_count"] == len(all_subsidiary_names())
    assert s["subsidiary_count"] >= 30
