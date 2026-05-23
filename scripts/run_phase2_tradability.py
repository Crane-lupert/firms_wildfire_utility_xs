"""Phase 2 Steps 2.1 -> 2.7 driver (after Phase 1 pipeline completes).

Layer D net Sharpe at 5 horizons (P2-K1), Gate L 1->7 shift sweep (P2-K3),
Gate M cost regime (P2-K4), walk-forward 5-fold CV (P2-K6).
"""

from __future__ import annotations

import json
import time
from pathlib import Path

import pandas as pd

from firms_wildfire_utility_xs.gate_l_shift_sweep import gate_l_decision, gate_l_sweep
from firms_wildfire_utility_xs.layer_d import evaluate_layer_d
from firms_wildfire_utility_xs.walk_forward_cv import walk_forward_decision, walk_forward_evaluate


def main() -> int:
    cache = Path("data/cache/phase1")
    out_dir = Path("data/cache/phase2")
    out_dir.mkdir(parents=True, exist_ok=True)
    start = time.time()

    merged = pd.read_parquet(cache / "signal_forward_merged.parquet")
    xlu = pd.read_parquet("data/cache/xlu_hedge.parquet")
    z = pd.read_parquet(cache / "pixel_zscore.parquet")
    eq = pd.read_parquet("data/cache/iou_equity.parquet")
    print(f"[phase2] merged rows: {len(merged):,}; xlu rows: {len(xlu):,}")

    # Step 2.1-2.3 Layer D net Sharpe
    print("[phase2] Layer D net Sharpe at 5 horizons ...")
    layer_d_table = evaluate_layer_d(merged, xlu)
    layer_d_table.to_parquet(out_dir / "layer_d_net_sharpe.parquet", index=False)
    print(layer_d_table.to_string(index=False))

    # Step 2.5 Gate L shift sweep
    print()
    print("[phase2] Gate L shift sweep 1..7 ...")
    sweep = gate_l_sweep(z, eq, xlu)
    sweep.to_parquet(out_dir / "gate_l_sweep.parquet", index=False)
    gate_l = gate_l_decision(sweep)
    print(f"[phase2] Gate L decision: {gate_l}")

    # Step 2.7 Walk-forward 5-fold CV at horizon=5d
    print()
    print("[phase2] Walk-forward 5-fold CV (horizon=5d) ...")
    wf = walk_forward_evaluate(merged, xlu, horizon_days=5)
    wf.to_parquet(out_dir / "walk_forward_5fold.parquet", index=False)
    print(wf.to_string(index=False))
    wf_dec = walk_forward_decision(wf)
    print(f"[phase2] WF decision: {wf_dec}")

    # Final decision logic
    any_p2_k1_kill = bool(layer_d_table["p2_k1_kill"].any())
    p2_k1_binding_at_best = bool(layer_d_table["p2_k1_pass_binding"].any())
    p2_k4_pass_at_best = bool(layer_d_table["p2_k4_pass"].any())
    gate_l_pass = gate_l["decision"] == "PASS"
    wf_pass = wf_dec["decision"] == "PASS"
    layer_d_kill = any_p2_k1_kill

    if layer_d_kill:
        final = "FROZEN_TWO_LAYER (P2-K1 kill)"
    elif not p2_k1_binding_at_best:
        final = "FROZEN_TWO_LAYER (no horizon net Sharpe >= 0.35 binding)"
    elif not gate_l_pass:
        final = f"FROZEN_TWO_LAYER (Gate L: {gate_l.get('decision')})"
    elif not p2_k4_pass_at_best:
        final = "FROZEN_TWO_LAYER (Gate M cost ratio < 2.0)"
    elif not wf_pass:
        final = "FROZEN_TWO_LAYER (walk-forward < 3/5 folds pass)"
    else:
        final = "LAYER_A_LOCKED_CANDIDATE"

    summary = {
        "layer_d_p2_k1_kill": any_p2_k1_kill,
        "layer_d_p2_k1_binding_pass": p2_k1_binding_at_best,
        "layer_d_p2_k4_gate_m_pass": p2_k4_pass_at_best,
        "gate_l_decision": gate_l,
        "wf_decision": wf_dec,
        "final_decision": final,
        "elapsed_sec": round(time.time() - start, 1),
    }
    (out_dir / "phase2_summary.json").write_text(json.dumps(summary, indent=2, default=str))
    print()
    print(json.dumps(summary, indent=2, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
