# Y3 Phase 2 EOD — frozen-close audit (2026-05-23)

**Outcome**: FROZEN_TWO_LAYER (P2-K1 kill + lag-exploitation-disappear + B2 Lock 5/6 + PG&E LOO Lock binding)
**Repo state**: `FROZEN_TWO_LAYER.md` committed at repo root.
**Compute time**: Day 1 ~6h + overlay ~3h + Phase 1 ~30s + Phase 2 ~5min = ~12.5h total wall-clock.
**LT-1 final**: 12.5h / 168h (7.4% of declared max).
**Zero-LLM cumulative spend**: $0.00 (A3+A4 design held).

## 1. Outcome trajectory

| Phase | Step | Decision |
|---|---|---|
| 0 Day 1 | All 5 sub-tasks complete + Gate L pilot (PASS informational) | PROCEED |
| 0 Day 2 EOD | All 13 P0 triggers PASS or DEFERRED | PROCEED |
| 1 Step 1.1 | Full overlay 330K pixels / 20K tuples | PROCEED |
| 1 Step 1.2 | Z-score computed | PROCEED |
| 1 Step 1.3 | **PG&E LOO P0-K3 ABANDON** — max abs residual IC 0.013 < 0.30 floor | 🔥 FIRE |
| 1 Step 1.5-1.6 | Layer A — 3 cells pass Bonferroni-12 but **with sign inconsistency** | mixed |
| 1 Step 1.7 | **Phase 1.5 Gate K** — B2 Lock 5 sign-reversal + B2 Lock 6 inflated-n trap + PG&E LOO sub-period fail | 🔥 FROZEN |
| 2 Step 2.1-2.3 | **Layer D P2-K1 hard kill** — all 5 horizons net Sharpe < 0.20 | 🔥 FIRE |
| 2 Step 2.5 | **Gate L P2-K3** — shift_7/shift_1 ratio -22.6 | 🔥 FIRE |
| 2 Step 2.6 | Gate M P2-K4 — gross/cost < 2.0 | 🔥 FIRE |
| 2 Step 2.7 | Walk-forward 2/5 < 3/5 floor | 🔥 FIRE |
| 2 EOD | Composite: FROZEN_TWO_LAYER | STOP |

7 trigger fires fired. 0 require user wake (mechanism failure, not infrastructure failure). Zero-LLM architecture intact.

## 2. What worked (mechanism evidence)

- ✅ **CA-major × peak season × h={63, 90}** cells pass Bonferroni-12 in pre-registered direction (+LS, t=3.5-3.9)
  - This narrow finding is consistent with the hypothesis: at long horizons (63-90 trading days) in peak fire season (Jul-Oct), high-pixel-z-score CA-major IOU experience NEGATIVE equity drift (SHORT side wins)
- ✅ **F-test across IOU-tiers significant** at h={5, 63, 90} (p < 0.001 to 1e-7) — cross-sectional structure exists
- ✅ **2018 PG&E catastrophic period** walk-forward fold = +1.85 Sharpe (one-year, strong)
- ✅ **FIRMS detection precedes NIFC perimeter publication** by ~18 days (Gate L pilot)

## 3. What didn't work (failure modes)

### 3.1 P0-K3 single-firm dominance
PG&E LOO absolute residual IC max = 0.013 vs floor 0.30. The pooled IC is essentially zero regardless of PG&E inclusion. The Bonferroni cell tests pass on large-n significance, not on magnitude.

### 3.2 B2 Lock 5 sign-reversal
Three sub-periods produce mixed signs at h={21, 63, 90}:
- h=21: pre_pge=-, pge_cata=+, post_bank=+ (mixed)
- h=63: pre_pge=+, pge_cata=-, post_bank=+ (REVERSES in middle period)
- h=90: pre_pge=+, pge_cata=-, post_bank=+ (REVERSES in middle period)

### 3.3 B2 Lock 6 inflated-n trap
At h={5, 21}: pooled LS t-stat looks significant only because of large pooled n. When we split into sub-periods, individual sub-period t-stats are insignificant.

### 3.4 Gate L lag-exploitation-disappear (P2-K3)
shift_1 net Sharpe = +0.0215 (near zero)
shift_7 net Sharpe = -0.486 (strongly negative)
ratio = -22.6 (signal INVERTS)
The "real-time vs official-disclosure lag exploitation" framing is FALSIFIED on the equity side. The signal is news-day-only (or sub-day intraday); by t+7 the equity has already overreacted and is mean-reverting.

### 3.5 Walk-forward regime-dependence
- 2018 (PG&E catastrophic): +1.85 ← signal lives here
- 2019-2020: +0.38 ← weak
- 2015-2017: -0.79
- 2021-2022: -0.61
- 2023-2025: -0.73 ← post-2020 signal reverses

The signal is **regime-dependent**, alive primarily during the single "PG&E catastrophic" year.

### 3.6 P2-K1 hard kill
All 5 horizons net Sharpe < 0.20 floor:
- h=1: -0.40 (cost crushes, 1512bp/yr at daily rebal)
- h=5: +0.021
- h=21: -0.84
- h=63: -3.08 (CA-major off cells drag heavily)
- h=90: -3.59

### 3.7 Gate M cost regime
gross_alpha/cost ratio best = 1.11 at h=5 vs floor 2.0. The utility-low-cost class (6bp roundtrip) is not low enough to make this tradable given the weak gross alpha.

## 4. Sub-modes identified (meta-harness ledger candidates)

- **Single-firm-dominance** (P0-K3 ABANDON pattern): one IOU drives the cross-section signal; LOO test reveals weakness when that firm is excluded.
- **Lag-exploitation-disappear** (Gate L ratio < 0): satellite-vs-official-disclosure lag is real but does NOT translate to equity-side return predictability at the published-shift window.
- **Regime-dependent-narrow-window** (walk-forward fails despite single positive fold): the mechanism is alive only in a specific historical regime (here: 2018 PG&E catastrophic year), not generalizable.

## 5. Lock invariance final verification

```bash
$ git log --oneline data/lookahead_lock.json
5de2224 P1-K5 invariant: Day 5 lookahead lock + layer_a + phase15_gate_k modules
```

Commit 5de2224 (lookahead lock) precedes ALL result commits (Phase 1 / Phase 2 / EOD audits). P1-K5 invariant PRESERVED. The frozen-two-layer outcome is an honest pre-registered negative result.

## 6. Architectural achievements preserved

Despite frozen-two-layer outcome on the alpha hypothesis, several **architectural** components VALIDATED:

1. **Zero-LLM full pipeline** (A3+A4): $0 cumulative spend through entire Phase 0/1/2. WebFetch deny enforcement intact. No LLM-as-feature usage. The architecture is fully self-contained on structured-geospatial data (FIRMS + FERC + yfinance + NIFC), with zero vendor-model dependency.

2. **Resumable chunked overlay**: handled an OOM mid-run gracefully (commit 57e4a85: broaden exception handler, write empty marker on failure for skip-on-resume).

3. **Pre-registration discipline**: lookahead lock committed BEFORE any L/S CAR computation; verifiable via `git log -p data/lookahead_lock.json`.

4. **62/62 unit tests** PASS across 7 test files. Covers FIRMS API confidence filter (MODIS numeric / VIIRS categorical), 12-IOU tier mapping, dedup-by-default Lock A, Bonferroni mode decision, projection multiplier, Gate L PASS/FAIL/no-signal logic, walk-forward fold boundaries, sub-period sign-reversal detection, IC + horizon alignment, Layer D cost annualization.

5. **B2 Lock 5/6 + F6 Lock A/B/C + Day 5 lookahead lock** — all enforced AND triggered when they should (sign-reversal detected; inflated-n trap detected; lock invariance verified).

## 7. Lessons for future Climate-domain attempts

1. **FIRMS pixel × FERC territory cross-section** is NOT a generalizable alpha at T+1 to T+90 holding horizons. The signal is news-day-only or single-regime-only.
2. **Single-firm-dominance is the modal risk** in concentrated sector universes (12 IOU is small). PG&E LOO MUST be binding from Phase 1.
3. **Sub-period sign-stability MUST be checked** (B2 Lock 5 caught a real issue here). Cross-section signals that LOOK significant pooled can be regime-dependent in disguise.
4. **Gate L SHOULD be the first tradability check** in any news-lag-exploitation framing. If shift_n/shift_1 ratio is non-positive, the framing is falsified.
5. **News-day-only signals are not tradable** at NYSE close-to-close horizons with 6bp roundtrip cost. Would need INTRADAY rebalancing (sub-day FIRMS NRT 3hr-lag vs NYSE close) — out of scope for Y3.

## 8. Frozen-two-layer ledger update (meta-harness)

Y3 = **9th portfolio frozen-two-layer instance**. Tracking ledger updated at meta-harness side (separate audit).

Approximate ordered list (frozen-two-layer instances, chronological):
1-8. (prior portfolio instances)
9. **firms_wildfire_utility_xs (Y3, Climate Utility pod 1st, 2026-05-23)** ← this audit

## 9. STOP

Per launch design §5 Outcome B + CLAUDE.md §9 governance fence:
- NO gh push from this repo
- Meta-harness governance review required
- Minimal post-mortem extraction (markdown only, NO paper rewrite per feedback_frozen_two_layer_minimal_extraction)
- Repo status badge / README updated to "FROZEN_TWO_LAYER (2026-05-23)" — see [README.md](../README.md) section header

## 10. Final commit chain (16 commits)

```
4537ecc Initial commit (launch)
ce19193 Bootstrap verification + .gitignore P1-K5 invariance fix
e8492f6 Phase 0 Day 1 manifest_phase_status.json
295e2af Phase 0 Day 1 OBLIGATORY FIRST TASK (5 sub-tasks + Gate L pilot + 36/36 tests)
06a597b Phase 0 EOD + Phase 1 entry: full_overlay + pixel_zscore + pge_leave_one_out
5de2224 P1-K5 invariant: Day 5 lookahead lock + layer_a + phase15_gate_k modules  ← PRE-REGISTRATION
dc46b9f Phase 2 modules: Layer D + Gate L shift sweep + walk-forward CV + 62/62 tests
f33e1ec Paper v1 draft skeleton
f009ea3 Add overlay diagnostic + early findings on partial data
175c838 Add LAYER_A_LOCKED.md.template + FROZEN_TWO_LAYER.md.template
57e4a85 full_overlay: broaden exception handler (resume safety after OOM)
[results commits — Phase 1, Phase 2, frozen-close audit]
```

All commits cryptographically chained. Reproducibility via uv sync + scripts/.
