"""Day 1 Step 0.6 driver: CalFire / NIFC Gate L pilot (informational).

5 major historical CA fires. For each: NIFC perimeter pub date vs FIRMS first
high-confidence detection inside the perimeter. The lag distribution is the
empirical foundation of CLAUDE.md s1.6 lag-exploitation framing.
"""

from __future__ import annotations

import json
import time
from pathlib import Path

from firms_wildfire_utility_xs.calfire_perimeter_gate_l import pilot_5_events


def main() -> int:
    start_ts = time.time()
    print("[Day 1 Step 0.6] running 5-event NIFC perimeter / FIRMS detection lag pilot")
    pilot = pilot_5_events()
    for e in pilot:
        print(json.dumps(e, default=str))
    lags = [e.get("lag_days_perimeter_minus_firms") for e in pilot if e.get("lag_days_perimeter_minus_firms") is not None]
    summary = {
        "pilot_n": len(pilot),
        "lags_days": lags,
        "lag_median": sorted(lags)[len(lags) // 2] if lags else None,
        "lag_max": max(lags) if lags else None,
        "lag_min": min(lags) if lags else None,
        "informational_only": True,
        "p0_k4_full_test_at": "Phase 2 P2-K3",
        "started_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(start_ts)),
        "elapsed_sec": round(time.time() - start_ts, 1),
        "events": pilot,
    }
    print()
    print(f"[Day 1 Step 0.6] lag summary: min={summary['lag_min']}, median={summary['lag_median']}, max={summary['lag_max']}")
    Path("data/cache").mkdir(parents=True, exist_ok=True)
    Path("data/cache/calfire_gate_l_pilot.json").write_text(json.dumps(summary, indent=2, default=str))
    print("[Day 1 Step 0.6] saved data/cache/calfire_gate_l_pilot.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
