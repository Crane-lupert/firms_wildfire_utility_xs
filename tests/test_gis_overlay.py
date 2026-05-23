"""Unit tests for gis_overlay (uses real Camp Fire polygon proxy)."""

import geopandas as gpd
import pandas as pd
from shapely.geometry import Polygon

from firms_wildfire_utility_xs.gis_overlay import (
    per_iou_pixel_count,
    per_iou_per_day,
    tag_pixels_with_territory,
)


def _toy_territory_gdf() -> gpd.GeoDataFrame:
    """Two non-overlapping square territories for PCG (CA-ish) and EIX."""
    pcg_poly = Polygon([(-122, 39), (-121, 39), (-121, 40), (-122, 40)])  # CA Butte county area
    eix_poly = Polygon([(-119, 34), (-118, 34), (-118, 35), (-119, 35)])  # SoCal
    return gpd.GeoDataFrame(
        {
            "NAME": ["PACIFIC GAS & ELECTRIC CO.", "SOUTHERN CALIFORNIA EDISON CO"],
            "STATE": ["CA", "CA"],
            "ticker": ["PCG", "EIX"],
            "geometry": [pcg_poly, eix_poly],
        },
        geometry="geometry",
        crs="EPSG:4326",
    )


def test_tag_pixels_basic_within():
    pixels = pd.DataFrame(
        {
            "latitude": [39.5, 34.5, 50.0],  # PCG, EIX, outside
            "longitude": [-121.5, -118.5, -100.0],
            "acq_date": ["2018-11-08", "2018-11-09", "2018-11-09"],
            "confidence": [95, 90, 95],
        }
    )
    tagged = tag_pixels_with_territory(pixels, _toy_territory_gdf())
    # 2 pixels in territory (PCG + EIX), outside one dropped
    assert len(tagged) == 2
    assert set(tagged["ticker"]) == {"PCG", "EIX"}


def test_tag_pixels_no_drop_keeps_unmatched():
    pixels = pd.DataFrame(
        {
            "latitude": [39.5, 50.0],
            "longitude": [-121.5, -100.0],
            "acq_date": ["2018-11-08", "2018-11-09"],
        }
    )
    tagged = tag_pixels_with_territory(pixels, _toy_territory_gdf(), drop_unmatched=False)
    assert len(tagged) == 2
    assert tagged["ticker"].isna().sum() == 1


def test_per_iou_pixel_count_aggregation():
    pixels = pd.DataFrame(
        {
            "latitude": [39.5, 39.6, 39.7, 34.5],
            "longitude": [-121.5, -121.4, -121.3, -118.5],
            "acq_date": ["2018-11-08"] * 4,
        }
    )
    tagged = tag_pixels_with_territory(pixels, _toy_territory_gdf())
    counts = per_iou_pixel_count(tagged)
    by_ticker = dict(zip(counts["ticker"], counts["n_pixels_hc80"]))
    assert by_ticker["PCG"] == 3
    assert by_ticker["EIX"] == 1


def test_per_iou_per_day_partitions_by_date():
    pixels = pd.DataFrame(
        {
            "latitude": [39.5, 39.6, 39.5],
            "longitude": [-121.5, -121.4, -121.5],
            "acq_date": ["2018-11-08", "2018-11-08", "2018-11-10"],
        }
    )
    tagged = tag_pixels_with_territory(pixels, _toy_territory_gdf())
    daily = per_iou_per_day(tagged)
    assert len(daily) == 2  # two distinct (PCG, date) tuples
    counts = {(r["ticker"], r["acq_date"]): r["n_pixels_hc80"] for _, r in daily.iterrows()}
    assert counts[("PCG", "2018-11-08")] == 2
    assert counts[("PCG", "2018-11-10")] == 1
