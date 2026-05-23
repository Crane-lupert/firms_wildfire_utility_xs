"""Quick diagnostic on the tagged FIRMS panel state.

Reports:
  - Per-source / per-ticker pixel counts (no z-score, no statistical inference)
  - Per (IOU, day) tuple count
  - Per-cell (iou_tier x season_tier) tuple count (post dedup F6 Lock A)
  - PPL P0-K1 re-confirmation (full sample n vs floor=20)

This is safe to run on partial data (e.g., before full overlay completes).
It DOES NOT compute z-scores, t-stats, IC, Sharpe, or any quantity that would
require the lookahead lock invariance. Pure descriptive panel statistics.
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from firms_wildfire_utility_xs.cell_construction import (
    PER_CELL_N_MIN,
    dedup_unique_tuples,
    per_cell_event_counts,
)
from firms_wildfire_utility_xs.full_overlay import (
    aggregate_per_iou_per_day,
    load_full_tagged_panel,
)


def main() -> int:
    print("[diagnostic] loading tagged panel ...")
    panel = load_full_tagged_panel(Path("data/firms_archive"))
    print(f"[diagnostic] panel rows: {len(panel):,}")
    if panel.empty:
        return 0

    print()
    print("[diagnostic] per-source pixel counts:")
    # source isn't a column in tagged parquet (we removed it). Reconstruct from filename
    # via simple grouping by satellite+instrument:
    if "satellite" in panel.columns:
        sat_inst = panel.groupby(["satellite", "instrument"]).size().reset_index(name="n")
        print(sat_inst.to_string(index=False))

    print()
    print("[diagnostic] per-ticker pixel counts:")
    per_ticker = (
        panel.dropna(subset=["ticker"])
        .groupby("ticker")
        .size()
        .reset_index(name="n_pixels_hc80")
        .sort_values("n_pixels_hc80", ascending=False)
    )
    print(per_ticker.to_string(index=False))
    # P0-K1 floor check
    below_floor = per_ticker.loc[per_ticker["n_pixels_hc80"] < 20]
    print()
    print(f"[diagnostic] tickers below P0-K1 floor=20: {below_floor['ticker'].tolist()}")

    print()
    print("[diagnostic] per (IOU, day) tuple count ...")
    iou_day = aggregate_per_iou_per_day(panel)
    print(f"[diagnostic] (IOU, day) tuples: {len(iou_day):,}")
    print(f"[diagnostic] tuple n per ticker:")
    tuples_per_ticker = iou_day.groupby("ticker")["acq_date"].nunique().reset_index(
        name="n_days_with_pixels"
    )
    print(tuples_per_ticker.to_string(index=False))

    print()
    print("[diagnostic] dedup-by-default per-cell counts (F6 Lock A) ...")
    dedup = dedup_unique_tuples(panel.dropna(subset=["ticker"]))
    per_cell = per_cell_event_counts(dedup)
    if not per_cell.empty:
        print(per_cell.to_string(index=False))
        n_pass = int(per_cell["n_min_pass"].sum())
        print(f"[diagnostic] cells passing per_cell_n_min={PER_CELL_N_MIN}: {n_pass}")

    summary = {
        "panel_rows": int(len(panel)),
        "iou_day_tuples": int(len(iou_day)),
        "per_ticker_pixel_counts": per_ticker.set_index("ticker")["n_pixels_hc80"].to_dict(),
        "tickers_below_p0_k1_floor": below_floor["ticker"].tolist(),
        "tuples_per_ticker": tuples_per_ticker.set_index("ticker")["n_days_with_pixels"].to_dict(),
        "n_cells_passing": int(per_cell["n_min_pass"].sum()) if not per_cell.empty else 0,
        "per_cell_table": per_cell.to_dict(orient="records") if not per_cell.empty else [],
    }
    Path("data/cache/overlay_diagnostic.json").write_text(json.dumps(summary, indent=2, default=str))
    print()
    print("[diagnostic] saved data/cache/overlay_diagnostic.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
