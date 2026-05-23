"""Unit tests for firms_api_client (offline; no network)."""

import pandas as pd
import pytest

from firms_wildfire_utility_xs.firms_api_client import (
    USA_BBOX,
    _bbox_str,
    _filter_high_confidence,
    _is_modis,
    fetch_area_csv,
)


def test_bbox_str_format():
    assert _bbox_str((-125.0, 24.0, -66.0, 49.5)) == "-125.0,24.0,-66.0,49.5"


def test_is_modis_classification():
    assert _is_modis("MODIS_SP") is True
    assert _is_modis("MODIS_NRT") is True
    assert _is_modis("VIIRS_SNPP_SP") is False
    assert _is_modis("VIIRS_NOAA20_NRT") is False


def test_filter_modis_confidence_threshold():
    df = pd.DataFrame(
        {
            "confidence": [50, 79, 80, 90, 100],
            "latitude": [40.0] * 5,
            "longitude": [-120.0] * 5,
        }
    )
    filtered = _filter_high_confidence(df, "MODIS_SP")
    # 80, 90, 100 -> 3 rows
    assert len(filtered) == 3
    assert (filtered["confidence"] >= 80).all()


def test_filter_viirs_confidence_categorical():
    df = pd.DataFrame(
        {
            "confidence": ["l", "n", "h", "h", "l"],
            "latitude": [40.0] * 5,
            "longitude": [-120.0] * 5,
        }
    )
    filtered = _filter_high_confidence(df, "VIIRS_SNPP_SP")
    # only 'h' kept -> 2 rows
    assert len(filtered) == 2
    assert (filtered["confidence"] == "h").all()


def test_day_range_validation():
    with pytest.raises(ValueError):
        fetch_area_csv("MODIS_NRT", USA_BBOX, day_range=11)
    with pytest.raises(ValueError):
        fetch_area_csv("MODIS_SP", USA_BBOX, day_range=0)
