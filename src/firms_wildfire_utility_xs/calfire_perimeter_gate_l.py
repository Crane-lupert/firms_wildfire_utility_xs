"""CalFire / NIFC fire perimeter loader for Gate L lookahead-exploitation test.

CLAUDE.md s1.6 lock: Gate L shift sweep 1->7 days; shift_7 / shift_1 Sharpe
ratio >= 0.5 PASS. Day 1 is INFORMATIONAL only (full Gate L binding at P2-K3
in Phase 2). The Day 1 pilot's purpose is to measure the empirical lag between
FIRMS first-detection and CalFire/NIFC perimeter publication for 5 major
historical fires - a non-zero lag is the precondition for "real-time vs
official disclosure lag exploitation" narrow novel framing.

Primary data source: NIFC InterAgency Fire Perimeter History (ArcGIS REST).
  https://services3.arcgis.com/T4QMspbfLg3qTGWY/arcgis/rest/services/
    InterAgencyFirePerimeterHistory_All_Years_View/FeatureServer/0

CalFire's own incidents.fire.ca.gov endpoint returns only the current year
(verified 2026-05-23 - 109 incidents Jan-May 2026 only). NIFC's history
service is the de-facto historical archive (CDF agency rows are the CalFire
official perimeters).
"""

from __future__ import annotations

import datetime as dt
import time
from dataclasses import dataclass
from urllib.parse import quote

import geopandas as gpd
import pandas as pd
import requests
from shapely.geometry import shape

from .firms_api_client import FirmsSource, fetch_area_csv

NIFC_PERIMETER_URL = (
    "https://services3.arcgis.com/T4QMspbfLg3qTGWY/arcgis/rest/services/"
    "InterAgencyFirePerimeterHistory_All_Years_View/FeatureServer/0"
)
WGS84_WKID = 4326

_USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
)


@dataclass(frozen=True)
class PerimeterRecord:
    incident_name: str
    fire_year: int
    date_perimeter_published: str  # ISO YYYY-MM-DD (best effort)
    acres: float
    agency: str
    geometry: object  # shapely Polygon/MultiPolygon


def _parse_date_cur(raw: str | None) -> str | None:
    """NIFC DATE_CUR is YYYYMMDD or YYYYMMDDHHMM (variable). Return ISO date."""
    if not raw:
        return None
    s = str(raw).strip()
    if len(s) >= 8 and s[:8].isdigit():
        y, m, d = s[0:4], s[4:6], s[6:8]
        try:
            return dt.date(int(y), int(m), int(d)).isoformat()
        except ValueError:
            return None
    return None


def fetch_perimeter(incident_name: str, fire_year: int) -> PerimeterRecord | None:
    """Fetch the single largest perimeter matching name + year (case-insensitive).

    Returns None if no matching perimeter found.
    """
    safe_name = incident_name.upper().replace("'", "''")
    where = f"UPPER(INCIDENT) LIKE '%{safe_name}%' AND FIRE_YEAR_INT={int(fire_year)}"
    base = f"{NIFC_PERIMETER_URL}/query"
    params = (
        f"where={quote(where)}"
        f"&outFields=INCIDENT,FIRE_YEAR_INT,DATE_CUR,GIS_ACRES,AGENCY,SOURCE"
        f"&outSR={WGS84_WKID}"
        f"&returnGeometry=true"
        f"&resultRecordCount=10"
        f"&f=geojson"
    )
    resp = requests.get(f"{base}?{params}", headers={"User-Agent": _USER_AGENT}, timeout=60)
    resp.raise_for_status()
    data = resp.json()
    feats = data.get("features", [])
    if not feats:
        return None
    # Take the largest acreage (typically the official primary perimeter)
    best = max(feats, key=lambda f: float((f["properties"] or {}).get("GIS_ACRES") or 0.0))
    props = best.get("properties") or {}
    geom = best.get("geometry")
    if geom is None:
        return None
    return PerimeterRecord(
        incident_name=str(props.get("INCIDENT") or "").strip(),
        fire_year=int(props.get("FIRE_YEAR_INT") or fire_year),
        date_perimeter_published=_parse_date_cur(props.get("DATE_CUR")) or "",
        acres=float(props.get("GIS_ACRES") or 0.0),
        agency=str(props.get("AGENCY") or ""),
        geometry=shape(geom),
    )


def first_firms_detection_in_perimeter(
    perimeter: PerimeterRecord,
    sources: tuple[FirmsSource, ...] = ("MODIS_SP", "VIIRS_SNPP_SP"),
    pre_window_days: int = 30,
    post_window_days: int = 5,
) -> dict:
    """Find the earliest HC>=80 FIRMS pixel inside the perimeter polygon.

    Searches a window starting `pre_window_days` before the perimeter date and
    ending `post_window_days` after. Returns the earliest acq_date string and
    pixel count per source.
    """
    if not perimeter.date_perimeter_published:
        return {"earliest_acq_date": None, "reason": "no perimeter date"}

    pub = dt.date.fromisoformat(perimeter.date_perimeter_published)
    minx, miny, maxx, maxy = perimeter.geometry.bounds
    bbox = (minx, miny, maxx, maxy)

    earliest: dt.date | None = None
    counts: dict[str, int] = {}
    for src in sources:
        rows_inside = 0
        # Walk the window in 5-day chunks (FIRMS API cap)
        cur = pub - dt.timedelta(days=pre_window_days)
        end = pub + dt.timedelta(days=post_window_days)
        while cur <= end:
            chunk = min(5, (end - cur).days + 1)
            try:
                result = fetch_area_csv(src, bbox=bbox, day_range=chunk, start_date=cur.isoformat())
            except Exception:
                cur += dt.timedelta(days=chunk)
                continue
            if not result.df.empty:
                # filter to those geometrically inside the perimeter
                from shapely.geometry import Point
                inside_mask = result.df.apply(
                    lambda r: perimeter.geometry.contains(Point(r["longitude"], r["latitude"])),
                    axis=1,
                )
                inside = result.df.loc[inside_mask]
                if not inside.empty:
                    rows_inside += len(inside)
                    first_inside = pd.to_datetime(inside["acq_date"]).min().date()
                    if earliest is None or first_inside < earliest:
                        earliest = first_inside
            cur += dt.timedelta(days=chunk)
            time.sleep(0.3)
        counts[src] = rows_inside

    return {
        "earliest_acq_date": earliest.isoformat() if earliest else None,
        "rows_inside_by_source": counts,
        "perimeter_pub_date": perimeter.date_perimeter_published,
        "lag_days_perimeter_minus_firms": (
            (pub - earliest).days if earliest else None
        ),
    }


def pilot_5_events() -> list[dict]:
    """Day 1 Gate L pilot: 5 major historical CA wildfires.

    Returns one dict per event with perimeter metadata + FIRMS first-detection
    timing + lag (days, perimeter pub - FIRMS first detection).
    """
    sample = [
        ("CAMP", 2018),  # Camp Fire / Paradise
        ("CARR", 2018),  # Carr Fire / Redding
        ("THOMAS", 2017),  # Thomas Fire / Ventura
        ("WOOLSEY", 2018),  # Woolsey Fire / Malibu
        ("DIXIE", 2021),  # Dixie Fire / Lassen
    ]
    out: list[dict] = []
    for name, year in sample:
        perim = fetch_perimeter(name, year)
        if perim is None:
            out.append({"name": name, "year": year, "status": "perimeter_not_found"})
            continue
        det = first_firms_detection_in_perimeter(perim)
        out.append(
            {
                "name": name,
                "year": year,
                "perimeter_acres": perim.acres,
                "perimeter_agency": perim.agency,
                "perimeter_pub_date": perim.date_perimeter_published,
                "firms_earliest_acq_date": det["earliest_acq_date"],
                "lag_days_perimeter_minus_firms": det["lag_days_perimeter_minus_firms"],
                "firms_rows_inside_by_source": det.get("rows_inside_by_source"),
            }
        )
    return out
