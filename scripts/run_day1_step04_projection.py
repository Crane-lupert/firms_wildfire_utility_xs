"""Day 1 Step 0.4 driver: P0-K1 CRITICAL per-IOU FIRMS pixel projection.

Fetches the 2018+2017 high-fire-season sample, tags pixels against IOU
territory polygons, and writes the projection + decision to
data/cache/per_iou_pixel_projection.json.

Runtime: ~5-10 min (29 sample dates * 2 sources = 58 API calls @ ~3s each).
"""

from __future__ import annotations

import json
import time
from pathlib import Path

import geopandas as gpd

from firms_wildfire_utility_xs.gis_overlay import tag_pixels_with_territory
from firms_wildfire_utility_xs.pair_sufficiency_check import (
    DEFAULT_SAMPLE_DATES,
    DEFAULT_SOURCES,
    PROJECTION_MULTIPLIER_11YR,
    evaluate_p0_k1,
    fetch_sample_window,
)


def main() -> int:
    start_ts = time.time()
    print(f"[Day 1 Step 0.4] starting: {len(DEFAULT_SAMPLE_DATES)} dates x {len(DEFAULT_SOURCES)} sources")
    print(f"  sources: {DEFAULT_SOURCES}")
    print(f"  sample dates (first 5): {DEFAULT_SAMPLE_DATES[:5]}")

    sampled = fetch_sample_window()
    print(f"[Day 1 Step 0.4] fetched {len(sampled):,} HC80 pixels across sample window")

    gdf = gpd.read_parquet("data/ferc_shapefile/iou_universe_polygons.parquet")
    print(f"[Day 1 Step 0.4] IOU polygons loaded: {len(gdf)} subsidiary polygons across 12 tickers")

    tagged = tag_pixels_with_territory(sampled, gdf)
    print(f"[Day 1 Step 0.4] pixels in IOU territory: {len(tagged):,}")

    result = evaluate_p0_k1(tagged)
    proj = result["per_iou_projection"]
    print()
    print("[Day 1 Step 0.4] per-IOU projection (sample -> 11-year):")
    print(proj.to_string(index=False))
    print()
    print(f"[Day 1 Step 0.4] decision: {result['decision']}")
    print(f"[Day 1 Step 0.4] failing IOU (proj < 20): {result['failing_iou']}")
    print(f"[Day 1 Step 0.4] plan: {result['recovery_plan']}")

    out = {
        "started_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(start_ts)),
        "elapsed_sec": round(time.time() - start_ts, 1),
        "sources": list(DEFAULT_SOURCES),
        "sample_dates": list(DEFAULT_SAMPLE_DATES),
        "sample_window_count_days": len(DEFAULT_SAMPLE_DATES) * 5,
        "projection_multiplier_11yr": PROJECTION_MULTIPLIER_11YR,
        "n_pixels_sampled_hc80": int(len(sampled)),
        "n_pixels_in_iou_territory": int(len(tagged)),
        "p0_k1_decision": result["decision"],
        "p0_k1_failing_iou": result["failing_iou"],
        "p0_k1_recovery_plan": result["recovery_plan"],
        "per_iou_projection": proj.to_dict(orient="records"),
    }
    cache = Path("data/cache")
    cache.mkdir(parents=True, exist_ok=True)
    cache_path = cache / "per_iou_pixel_projection.json"
    cache_path.write_text(json.dumps(out, indent=2))
    print(f"[Day 1 Step 0.4] saved {cache_path}")

    return 0 if result["decision"] in ("PASS", "PASS_PARTIAL") else 1


if __name__ == "__main__":
    raise SystemExit(main())
