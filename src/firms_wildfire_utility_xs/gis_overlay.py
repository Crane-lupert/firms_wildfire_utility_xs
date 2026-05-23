"""FIRMS pixel x FERC utility territory spatial overlay.

shapely/geopandas-based: tag each FIRMS active-fire pixel with the IOU ticker
whose service-territory polygon contains it. Pixels outside any of the 12 IOU
territories are dropped (this is intentional - the alpha hypothesis only
prices ignition events on IOU equity).

Conventions:
  FIRMS pixel: WGS-84 lat/lon (columns `latitude`, `longitude`)
  Territory polygon: WGS-84 (EPSG:4326), from `ferc_shapefile_loader`
  Predicate: 'within' (pixel inside polygon)
"""

from __future__ import annotations

import geopandas as gpd
import pandas as pd
from shapely.geometry import Point


def tag_pixels_with_territory(
    firms_df: pd.DataFrame,
    territory_gdf: gpd.GeoDataFrame,
    drop_unmatched: bool = True,
) -> pd.DataFrame:
    """Spatially join FIRMS pixels to IOU territories.

    Parameters
    ----------
    firms_df: DataFrame with `latitude`, `longitude` columns (FIRMS CSV schema).
    territory_gdf: GeoDataFrame from `fetch_iou_universe_polygons` (has `ticker`
        and `NAME` and `geometry` columns).
    drop_unmatched: if True, only return pixels inside at least one IOU
        territory (default; matches alpha hypothesis scope).

    Returns
    -------
    DataFrame with original FIRMS columns plus `ticker`, `subsidiary_name`.
    Pixels lying in multiple overlapping IOU territories appear once per
    territory (this is rare in practice - IOU service areas are largely
    non-overlapping).
    """
    if firms_df.empty:
        out = firms_df.copy()
        out["ticker"] = pd.Series(dtype="object")
        out["subsidiary_name"] = pd.Series(dtype="object")
        return out

    pts = gpd.GeoDataFrame(
        firms_df.copy(),
        geometry=[Point(lon, lat) for lon, lat in zip(firms_df["longitude"], firms_df["latitude"])],
        crs="EPSG:4326",
    )
    territory_slim = territory_gdf[["NAME", "ticker", "geometry"]].rename(
        columns={"NAME": "subsidiary_name"}
    )
    joined = gpd.sjoin(pts, territory_slim, how="left", predicate="within")
    # sjoin adds an index_right column; drop it. Also drop the temporary point
    # geometry from the output (we keep raw lat/lon).
    joined = joined.drop(columns=["geometry", "index_right"], errors="ignore")
    if drop_unmatched:
        joined = joined.dropna(subset=["ticker"]).reset_index(drop=True)
    return pd.DataFrame(joined)


def per_iou_pixel_count(
    tagged: pd.DataFrame,
    group_cols: tuple[str, ...] = ("ticker",),
) -> pd.DataFrame:
    """Aggregate pixel counts by IOU ticker (and optionally other dimensions).

    Common usages:
      per_iou_pixel_count(tagged)                          -> per-ticker total
      per_iou_pixel_count(tagged, ('ticker', 'acq_date'))  -> per (IOU, day)
    """
    if tagged.empty:
        return pd.DataFrame(columns=[*group_cols, "n_pixels_hc80"])
    counts = (
        tagged.groupby(list(group_cols), dropna=False)
        .size()
        .reset_index(name="n_pixels_hc80")
        .sort_values("n_pixels_hc80", ascending=False)
        .reset_index(drop=True)
    )
    return counts


def per_iou_per_day(tagged: pd.DataFrame) -> pd.DataFrame:
    """(IOU, day) FIRMS pixel count - core unit for cross-section construction.

    The output schema matches the (IOU, day) tuple referenced in
    CLAUDE.md s1.10 (n_min ~36K target across full 2015-2025 sample).
    """
    if tagged.empty:
        return pd.DataFrame(columns=["ticker", "acq_date", "n_pixels_hc80"])
    return per_iou_pixel_count(tagged, ("ticker", "acq_date"))
