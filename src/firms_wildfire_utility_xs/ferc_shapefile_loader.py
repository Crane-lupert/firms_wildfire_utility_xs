"""FERC HIFLD Electric Retail Service Territories loader (ArcGIS REST).

Endpoint discovered 2026-05-23:
  https://services3.arcgis.com/OYP7N6mAJJCyH6hd/arcgis/rest/services/
    Electric_Retail_Service_Territories_HIFLD/FeatureServer/0

Total features: 2931 (157 INVESTOR OWNED). maxRecordCount = 2000 per query.
Source: FERC 714, EIA 860. SOURCEDATE = epoch ms (last refresh).

This loader queries by exact NAME match (from `iou_universe_builder`), fetches
geometry in EPSG:4326 (WGS-84) for compatibility with FIRMS pixel lat/lon,
and persists each IOU's combined territory as a GeoDataFrame parquet.
"""

from __future__ import annotations

import time
from pathlib import Path
from urllib.parse import quote

import geopandas as gpd
import pandas as pd
import requests
from shapely.geometry import shape

from .iou_universe_builder import all_subsidiary_names

HIFLD_FEATURE_URL = (
    "https://services3.arcgis.com/OYP7N6mAJJCyH6hd/arcgis/rest/services/"
    "Electric_Retail_Service_Territories_HIFLD/FeatureServer/0"
)
HIFLD_QUERY_FIELDS = ("NAME", "STATE", "TYPE", "NAICS_CODE", "SOURCEDATE")
WGS84_WKID = 4326

_USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
)


class HifldError(RuntimeError):
    pass


def _http_get_json(url: str, timeout: int = 60) -> dict:
    resp = requests.get(url, headers={"User-Agent": _USER_AGENT}, timeout=timeout)
    if resp.status_code != 200:
        raise HifldError(f"HIFLD HTTP {resp.status_code}: {resp.text[:200]}")
    return resp.json()


def _query_url(where: str, with_geometry: bool, record_offset: int = 0) -> str:
    fields = ",".join(HIFLD_QUERY_FIELDS)
    base = f"{HIFLD_FEATURE_URL}/query"
    params = (
        f"where={quote(where)}"
        f"&outFields={quote(fields)}"
        f"&outSR={WGS84_WKID}"
        f"&returnGeometry={'true' if with_geometry else 'false'}"
        f"&resultRecordCount=2000"
        f"&resultOffset={record_offset}"
        f"&f=geojson"
    )
    return f"{base}?{params}"


def _features_to_gdf(features: list[dict]) -> gpd.GeoDataFrame:
    rows = []
    geoms = []
    for f in features:
        props = f.get("properties") or {}
        geom_dict = f.get("geometry")
        if geom_dict is None:
            continue
        rows.append(props)
        geoms.append(shape(geom_dict))
    if not rows:
        return gpd.GeoDataFrame(
            columns=[*HIFLD_QUERY_FIELDS, "geometry"],
            geometry="geometry",
            crs=f"EPSG:{WGS84_WKID}",
        )
    df = pd.DataFrame(rows)
    return gpd.GeoDataFrame(df, geometry=geoms, crs=f"EPSG:{WGS84_WKID}")


def fetch_total_count() -> int:
    url = f"{HIFLD_FEATURE_URL}/query?where=1%3D1&returnCountOnly=true&f=json"
    data = _http_get_json(url)
    return int(data.get("count", 0))


def fetch_subsidiary_polygons(names: list[str], sleep: float = 0.3) -> gpd.GeoDataFrame:
    """Fetch polygons for each subsidiary NAME (exact match) and concatenate.

    Uses individual queries (not a bulk WHERE-IN) because the HIFLD endpoint
    refuses long URI ESRI WHERE clauses for our 35-name list. Each call
    returns 1-2 features and is cheap.
    """
    frames: list[gpd.GeoDataFrame] = []
    for name in names:
        safe_name = name.replace("'", "''")
        where = f"NAME='{safe_name}'"
        url = _query_url(where, with_geometry=True)
        data = _http_get_json(url)
        gdf = _features_to_gdf(data.get("features", []))
        if gdf.empty:
            # log + continue (a missing subsidiary should not abort the run)
            continue
        frames.append(gdf)
        time.sleep(sleep)
    if not frames:
        return gpd.GeoDataFrame(
            columns=[*HIFLD_QUERY_FIELDS, "geometry"],
            geometry="geometry",
            crs=f"EPSG:{WGS84_WKID}",
        )
    out = pd.concat(frames, ignore_index=True)
    return gpd.GeoDataFrame(out, geometry="geometry", crs=f"EPSG:{WGS84_WKID}")


def fetch_iou_universe_polygons(sleep: float = 0.3) -> gpd.GeoDataFrame:
    """Fetch all 12 IOU subsidiaries (35 polygons) into one GeoDataFrame.

    Adds a `ticker` column resolved via iou_universe_builder.
    """
    from .iou_universe_builder import ticker_for_subsidiary

    names = all_subsidiary_names()
    gdf = fetch_subsidiary_polygons(names, sleep=sleep)
    if gdf.empty:
        return gdf
    gdf["ticker"] = gdf["NAME"].map(ticker_for_subsidiary)
    return gdf


def save_iou_polygons(gdf: gpd.GeoDataFrame, out_dir: Path) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / "iou_universe_polygons.parquet"
    gdf.to_parquet(path)
    return path
