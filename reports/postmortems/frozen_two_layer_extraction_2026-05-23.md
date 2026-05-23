# Postmortem extraction — firms_wildfire_utility_xs (Y3) frozen-two-layer

**Date**: 2026-05-23
**Repo**: firms_wildfire_utility_xs
**Pod**: Climate Utility (NEW 17th portfolio pod, 1st instance) — frozen NOT locked
**Outcome**: FROZEN_TWO_LAYER

Per feedback_frozen_two_layer_minimal_extraction: markdown-only postmortem; NO paper rewrite.

## Headline numbers

| Metric | Value | Floor | Pass |
|---|---|---|---|
| Layer A cells pass Bonferroni-12 | 3 / 9 | ≥ 3 | ✅ (but sign-inconsistent) |
| F-test cross-tier (h=63) | F=14.5, p=5e-7 | p<0.05 at ≥ 1 horizon | ✅ |
| PG&E LOO max abs residual IC | 0.0128 | ≥ 0.30 | ❌ P0-K3 ABANDON |
| Phase 1.5 Gate K sign-reversal | h={21,63,90} | none | ❌ B2 Lock 5 |
| Phase 1.5 Gate K inflated-n trap | h={5,21} | none | ❌ B2 Lock 6 |
| Layer D best net Sharpe | +0.0215 (h=5) | ≥ 0.35 | ❌ P2-K1 kill |
| Gate L shift_7/shift_1 ratio | -22.6 | ≥ 0.50 | ❌ P2-K3 |
| Gate M gross/cost ratio | 1.11 (best, h=5) | ≥ 2.0 | ❌ P2-K4 |
| Walk-forward 5-fold positive | 2 / 5 | ≥ 3 | ❌ P2-K6 |
| Zero-LLM architecture intact | $0 cumulative | $0 default | ✅ A3+A4 |
| Lookahead lock invariance | commit 5de2224 pre-results | git_log_verify | ✅ P1-K5 |

## Mechanism evidence (narrow, regime-specific)

The cross-section L–S of "low pixel-zscore long / high pixel-zscore short" produces positive realized LS-CAR ONLY at:
- CA-major tier (3 CA IOU)
- Peak fire season (Jul-Oct)
- Long horizons (h=63, h=90 trading days)
- 2018 PG&E catastrophic year (Camp + Carr + Mendocino Complex + Woolsey)

Outside this narrow regime, the signal is either zero or REVERSED.

## Why it failed broadly

1. **Single-firm-dominance**: PG&E (PCG) accounts for 21% of total pixel observations. The pooled IC with PG&E excluded is essentially zero (max |residual_ic| = 0.013).
2. **Sub-period sign-reversal**: at h={63, 90}, the LS-CAR sign FLIPS between the PG&E catastrophic year (-) and the pre-PG&E and post-bankruptcy periods (+).
3. **Lag-exploitation falsified**: at shift_7, the net Sharpe is -0.486 (vs +0.021 at shift_1). The signal does NOT extend over a tradable window; it's news-day-only.
4. **Cost-prohibitive at high turnover**: 6bp roundtrip × 252 rebalances/year = 1512bp annual cost at h=1; gross alpha doesn't overcome it.
5. **Regime-dependent**: walk-forward 2/5 positive folds; the only meaningfully positive period is 2018.

## Sub-mode taxonomy candidates (3 new sub-modes)

1. **Single-firm-dominance** (P0-K3-style ABANDON pattern). Detected by PG&E LOO absolute IC floor. Applicable to any concentrated-universe alpha (small N firms, one dominant).
2. **Lag-exploitation-disappear** (Gate L ratio < 0.5 OR < 0). Detected by shift_n/shift_1 Sharpe ratio sweep. Applicable to any "real-time vs official-disclosure lag" framing.
3. **Regime-dependent-narrow-window** (walk-forward 1-2 fold positive only). Detected by ≥ 3/5 floor with regime-specific isolation. Applicable to any historical-regime backtest.

## Cross-repo lessons

- **A3+A4 zero-LLM architecture**: WORKED as designed. $0 cumulative spend, vendor-independent reproducibility. Architecture-only outcome is a meta-success even when alpha is frozen.
- **D8 sector-ETF hedge (XLU 1×β)**: engineered correctly, attribution clean.
- **B2 Lock 5/6**: CRITICAL invariants — both fired and detected real issues. Without these locks, the pooled Bonferroni-12 pass at 3 cells could have been misread as LAYER A success. Sub-period analysis revealed the regime-dependence.
- **F6 Lock A/B/C**: dedup-by-default enforced; self-correction discipline applied here.
- **Day 5 lookahead lock (P1-K5)**: committed BEFORE results at 5de2224. Honest pre-registered negative result.

## Reproducibility

```bash
# environment
uv sync
echo "FIRMS_MAP_KEY=<free key>" > .env

# rerun (re-derives all artifacts from source, ~6-10h)
uv run python scripts/run_phase1_step11_overlay.py --start-year 2015 --end-year 2025
uv run python scripts/run_phase1_pipeline.py
uv run python scripts/run_phase2_tradability.py

# verify lookahead lock pre-registration
git log -p data/lookahead_lock.json

# verify tests
uv run pytest tests/
```

## Cost summary

- Wall-clock: ~12.5h (Day 1 bootstrap + Phase 0 + overlay + Phase 1 + Phase 2 + audits)
- Compute: laptop CPU only (no GPU; pure pandas/scipy/shapely)
- LLM cumulative spend: $0.00 (zero-LLM design)
- Storage: ~30MB tagged parquet (gitignored) + ~150KB git-tracked code/audits/lock/tests

## No-go for external publication

- LAYER A LOCKED NOT achieved → NO SSRN submission
- ADIA Lab Climate RFP NOT applicable
- Frozen-two-layer artifacts STAY PRIVATE
- gh push to public visibility NOT permitted from this repo (per CLAUDE.md §9)

## Final state

- `FROZEN_TWO_LAYER.md` at repo root
- `audits/2026-05-23-Y3-phase2-eod-frozen-close.md` — full Phase 2 EOD audit
- `reports/postmortems/frozen_two_layer_extraction_2026-05-23.md` (this file)
- Repo READY for meta-harness governance review

STOP.
