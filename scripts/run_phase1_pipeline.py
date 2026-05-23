"""Phase 1 Steps 1.2 -> 1.7 driver (after Step 1.1 full overlay completes).

Loads the tagged panel from data/firms_archive, joins to equity returns,
computes z-score, PG&E LOO, Layer A cell tests, Phase 1.5 Gate K. Writes
all artefacts under data/cache/phase1/ and an EOD audit summary.
"""

from __future__ import annotations

import json
import time
from pathlib import Path

import pandas as pd

from firms_wildfire_utility_xs.full_overlay import (
    aggregate_per_iou_per_day,
    load_full_tagged_panel,
)
from firms_wildfire_utility_xs.layer_a import (
    cell_level_long_short,
    cross_section_car_table,
    f_test_across_horizons,
    layer_a_summary,
)
from firms_wildfire_utility_xs.pge_leave_one_out import (
    FORWARD_HORIZONS_TRADING_DAYS,
    _build_forward_returns,
    information_coefficient,
    merge_signal_forward,
    pge_leave_one_out,
)
from firms_wildfire_utility_xs.phase15_gate_k import phase15_gate_k_decision
from firms_wildfire_utility_xs.pixel_zscore_computation import compute_per_iou_zscore


def main() -> int:
    out_dir = Path("data/cache/phase1")
    out_dir.mkdir(parents=True, exist_ok=True)
    start = time.time()

    # Load full overlay
    print("[phase1] loading tagged panel ...")
    panel = load_full_tagged_panel(Path("data/firms_archive"))
    print(f"[phase1] tagged panel rows: {len(panel):,}")
    iou_day = aggregate_per_iou_per_day(panel)
    iou_day.to_parquet(out_dir / "per_iou_per_day.parquet", index=False)
    print(f"[phase1] per (IOU, day) tuples: {len(iou_day):,}")

    # Step 1.2 z-score
    print("[phase1] computing pixel z-score ...")
    z = compute_per_iou_zscore(iou_day)
    z.to_parquet(out_dir / "pixel_zscore.parquet", index=False)
    print(f"[phase1] z-score rows: {len(z):,}")

    # Load equity panel
    eq = pd.read_parquet("data/cache/iou_equity.parquet")
    fwd = _build_forward_returns(eq, FORWARD_HORIZONS_TRADING_DAYS)

    # Merge signal x forward
    merged = merge_signal_forward(z, fwd)
    merged.to_parquet(out_dir / "signal_forward_merged.parquet", index=False)
    print(f"[phase1] merged signal+forward rows: {len(merged):,}")

    # Step 1.3 PG&E LOO
    print("[phase1] PG&E leave-one-out ...")
    pge = pge_leave_one_out(z, eq)
    pge["full_ic_by_horizon"].to_parquet(out_dir / "full_ic_by_horizon.parquet", index=False)
    pge["residual_ic_by_horizon"].to_parquet(out_dir / "residual_ic_by_horizon.parquet", index=False)
    pge["ratio_by_horizon"].to_parquet(out_dir / "pge_loo_ratio_by_horizon.parquet", index=False)
    print(f"[phase1] PG&E LOO decision: {pge['decision']}")
    print("[phase1] ratio_by_horizon:")
    print(pge["ratio_by_horizon"].to_string(index=False))

    # Step 1.5 Cross-section CAR
    print("[phase1] cross-section CAR table ...")
    car_table = cross_section_car_table(merged)
    car_table.to_parquet(out_dir / "cross_section_car.parquet", index=False)
    print(f"[phase1] CAR table rows: {len(car_table)}")

    # Step 1.6 Cell-level long-short + F-test
    print("[phase1] cell-level long-short ...")
    cell_table = cell_level_long_short(merged)
    cell_table.to_parquet(out_dir / "cell_level_ls.parquet", index=False)
    print(f"[phase1] cell-level rows: {len(cell_table)}")
    if not cell_table.empty:
        print(cell_table.to_string(index=False))

    print("[phase1] F-test across IOU-tiers per horizon ...")
    f_table = f_test_across_horizons(merged)
    f_table.to_parquet(out_dir / "f_test.parquet", index=False)
    print(f"[phase1] F-test rows: {len(f_table)}")
    if not f_table.empty:
        print(f_table.to_string(index=False))

    # Decide Bonferroni mode: count effective cells (n_long+n_short large enough)
    # Use BONF_12 if >= 6 distinct (tier, season) cells with any horizon n_long>=15
    if not cell_table.empty:
        effective = (
            cell_table.groupby(["iou_tier", "season_tier"])["n_long"].max().ge(15).sum()
        )
        bonf_mode = "BONF_12" if effective >= 6 else "BONF_6"
        print(f"[phase1] effective cells={int(effective)} -> {bonf_mode}")
        layer_a = layer_a_summary(cell_table, bonferroni_mode=bonf_mode)
    else:
        layer_a = layer_a_summary(cell_table, bonferroni_mode="BONF_12")
    print(f"[phase1] Layer A summary: {layer_a}")

    # Compute pooled t per horizon for Phase 1.5 Gate K trap detection
    pooled_t_by_horizon: dict[int, float] = {}
    if not car_table.empty:
        ls_rows = car_table.loc[car_table["decile"] == -1]
        for _, r in ls_rows.iterrows():
            if pd.notna(r.get("ls_t_stat")):
                pooled_t_by_horizon[int(r["horizon"])] = float(r["ls_t_stat"])

    # Step 1.7 Phase 1.5 Gate K
    print("[phase1] Phase 1.5 dedicated Gate K (B2 Lock 5/6 + PG&E LOO sub-period) ...")
    gate_k = phase15_gate_k_decision(merged, pooled_t_by_horizon)
    if not gate_k["sub_period_table"].empty:
        gate_k["sub_period_table"].to_parquet(out_dir / "phase15_subperiod.parquet", index=False)
    if not gate_k["pge_loo_subperiod"].empty:
        gate_k["pge_loo_subperiod"].to_parquet(out_dir / "phase15_pge_loo_subperiod.parquet", index=False)
    print(f"[phase1] Phase 1.5 Gate K decision: {gate_k['decision']}")
    print(f"[phase1] fail_reasons: {gate_k['fail_reasons']}")

    # Summary
    elapsed = time.time() - start
    summary = {
        "tagged_panel_rows": int(len(panel)),
        "iou_day_tuples": int(len(iou_day)),
        "merged_rows": int(len(merged)),
        "pge_loo_decision": pge["decision"],
        "pge_loo_p0_k3_pass": pge["p0_k3_pass"],
        "pge_loo_p1_k6_pass": pge["p1_k6_pass"],
        "layer_a_bonferroni_mode": layer_a["bonferroni_mode"],
        "layer_a_n_passing_cells": layer_a["n_cells_with_at_least_one_pass"],
        "layer_a_p1_k1_pass": layer_a["p1_k1_pass"],
        "phase15_gate_k_decision": gate_k["decision"],
        "phase15_fail_reasons": gate_k["fail_reasons"],
        "elapsed_sec": round(elapsed, 1),
    }
    (out_dir / "phase1_summary.json").write_text(json.dumps(summary, indent=2, default=str))
    print()
    print(f"[phase1] complete in {elapsed/60:.1f} min")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
