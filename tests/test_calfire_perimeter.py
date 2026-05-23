"""Unit tests for calfire_perimeter_gate_l (offline; date parsing only)."""

from firms_wildfire_utility_xs.calfire_perimeter_gate_l import _parse_date_cur


def test_parse_yyyymmdd():
    assert _parse_date_cur("20181126") == "2018-11-26"


def test_parse_yyyymmddhh():
    # 10-digit format observed in NIFC: e.g. '2018110817' (YYYYMMDDHH)
    assert _parse_date_cur("2018110817") == "2018-11-08"


def test_parse_yyyymmddhhmm():
    assert _parse_date_cur("201811081530") == "2018-11-08"


def test_parse_none_safe():
    assert _parse_date_cur(None) is None
    assert _parse_date_cur("") is None


def test_parse_invalid_returns_none():
    assert _parse_date_cur("garbage") is None
    assert _parse_date_cur("2018-99-01") is None
