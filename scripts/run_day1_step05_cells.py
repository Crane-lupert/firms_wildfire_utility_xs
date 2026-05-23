"""Day 1 Step 0.5 driver: pair sufficiency + Bonferroni cell construction.

Reads the Step 0.4 sampled-tagged data path (via re-fetch from sample window for
reproducibility) and computes per-cell event counts plus the Bonferroni mode
decision.
"""

from __future__ import annotations

import json
import time
from pathlib import Path

import geopandas as gpd

from firms_wildfire_utility_xs.cell_construction import (
    EFFECTIVE_CELLS_MIN,
    PER_CELL_N_MIN,
    cell_decision,
    project_cell_counts_from_sample,
)
from firms_wildfire_utility_xs.gis_overlay import tag_pixels_with_territory
from firms_wildfire_utility_xs.pair_sufficiency_check import (
    PROJECTION_MULTIPLIER_11YR,
    fetch_sample_window,
)


def main() -> int:
    start_ts = time.time()
    print("[Day 1 Step 0.5] re-fetching sample window for cell construction")
    sampled = fetch_sample_window()
    print(f"[Day 1 Step 0.5] HC80 pixels sampled: {len(sampled):,}")

    gdf = gpd.read_parquet("data/ferc_shapefile/iou_universe_polygons.parquet")
    tagged = tag_pixels_with_territory(sampled, gdf)
    print(f"[Day 1 Step 0.5] HC80 pixels in IOU territory: {len(tagged):,}")

    per_cell = project_cell_counts_from_sample(tagged, multiplier=PROJECTION_MULTIPLIER_11YR)
    print()
    print("[Day 1 Step 0.5] per-cell projection (sample dedup -> 11-year):")
    print(per_cell.to_string(index=False))
    print()
    print(f"[Day 1 Step 0.5] PER_CELL_N_MIN floor: {PER_CELL_N_MIN}")
    print(f"[Day 1 Step 0.5] EFFECTIVE_CELLS_MIN floor: {EFFECTIVE_CELLS_MIN}")

    # cell_decision works on a DataFrame with `n_events` column. Adapt by
    # providing the projected counts as the operative count.
    dec_input = per_cell.rename(columns={"projected_11y_n": "n_events"})[
        ["iou_tier", "season_tier", "n_events", "n_min_pass"]
    ]
    decision = cell_decision(dec_input)
    print(f"[Day 1 Step 0.5] cell decision: {decision}")

    out = {
        "started_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(start_ts)),
        "elapsed_sec": round(time.time() - start_ts, 1),
        "per_cell_n_min": PER_CELL_N_MIN,
        "effective_cells_min": EFFECTIVE_CELLS_MIN,
        "n_pixels_in_iou_territory_sampled": int(len(tagged)),
        "n_unique_tuples_post_dedup_sample": int(
            tagged.drop_duplicates(["ticker", "acq_date"]).shape[0]
        ),
        "projection_multiplier_11yr": PROJECTION_MULTIPLIER_11YR,
        "per_cell_projection": per_cell.to_dict(orient="records"),
        "decision": decision,
    }
    Path("data/cache").mkdir(parents=True, exist_ok=True)
    Path("data/cache/pair_sufficiency_day1.json").write_text(json.dumps(out, indent=2))
    print("[Day 1 Step 0.5] saved data/cache/pair_sufficiency_day1.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
