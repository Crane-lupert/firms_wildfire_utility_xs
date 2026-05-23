"""Phase 1 Step 1.1 — full FIRMS x FERC territory overlay driver.

Usage:
    # Single-year validation
    uv run python scripts/run_phase1_step11_overlay.py --start-year 2018 --end-year 2018
    # Full 11-year (LT-1 protected long task)
    uv run python scripts/run_phase1_step11_overlay.py --start-year 2015 --end-year 2025
"""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import geopandas as gpd

from firms_wildfire_utility_xs.full_overlay import (
    DEFAULT_SOURCES_ALL_YEARS,
    aggregate_per_iou_per_day,
    load_full_tagged_panel,
    plan_chunks,
    run_full_overlay,
)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--start-year", type=int, default=2015)
    parser.add_argument("--end-year", type=int, default=2025)
    parser.add_argument(
        "--territory-parquet",
        default="data/ferc_shapefile/iou_universe_polygons.parquet",
    )
    parser.add_argument("--archive-dir", default="data/firms_archive")
    parser.add_argument("--heartbeat", default="data/cache/overlay_heartbeat.json")
    parser.add_argument("--no-aggregate", action="store_true", help="skip final aggregation")
    args = parser.parse_args()

    territory_gdf = gpd.read_parquet(args.territory_parquet)
    print(f"[overlay] territory polygons: {len(territory_gdf)} across {territory_gdf['ticker'].nunique()} tickers")

    chunks = plan_chunks(args.start_year, args.end_year, DEFAULT_SOURCES_ALL_YEARS)
    print(f"[overlay] plan: {len(chunks)} chunks {args.start_year}-{args.end_year} x {len(DEFAULT_SOURCES_ALL_YEARS)} sources")

    started = time.time()
    progress = run_full_overlay(
        territory_gdf=territory_gdf,
        archive_dir=Path(args.archive_dir),
        start_year=args.start_year,
        end_year=args.end_year,
        sources=DEFAULT_SOURCES_ALL_YEARS,
        heartbeat_path=Path(args.heartbeat),
    )
    elapsed = time.time() - started
    print(f"[overlay] done in {elapsed/60:.1f} min")
    print(f"[overlay] progress: {progress.to_dict()}")

    if not args.no_aggregate:
        panel = load_full_tagged_panel(Path(args.archive_dir))
        if panel.empty:
            print("[overlay] tagged panel is EMPTY")
        else:
            print(f"[overlay] tagged panel: {len(panel):,} rows across {panel['ticker'].nunique()} tickers")
            iou_day = aggregate_per_iou_per_day(panel)
            out = Path("data/cache/per_iou_per_day.parquet")
            out.parent.mkdir(parents=True, exist_ok=True)
            iou_day.to_parquet(out, index=False)
            print(f"[overlay] (IOU, day) panel saved: {out} ({len(iou_day):,} unique tuples)")
            summary = {
                "tagged_panel_rows": int(len(panel)),
                "iou_day_tuples": int(len(iou_day)),
                "tickers": sorted(panel["ticker"].dropna().unique().tolist()),
                "ticker_pixel_counts": panel.groupby("ticker").size().sort_values(ascending=False).to_dict(),
                "elapsed_sec": round(elapsed, 1),
            }
            Path("data/cache/overlay_summary.json").write_text(json.dumps(summary, indent=2, default=str))
            print("[overlay] summary saved: data/cache/overlay_summary.json")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
