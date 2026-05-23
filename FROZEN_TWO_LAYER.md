# FROZEN_TWO_LAYER — firms_wildfire_utility_xs (Y3)

**Status**: FROZEN_TWO_LAYER — Layer A mechanism PARTIAL pass (CA-major peak cells, narrow), Layer D tradability FAIL across all gates
**Date**: 2026-05-23T20:55:48Z
**Architecture**: Zero-LLM (A3+A4 critique direct response inheritance) — **architectural integrity intact** throughout failure
**Cumulative LLM spend**: $0.00 (matches A3+A4 design — no LLM call entered the alpha pipeline)
**LT-1**: ~12.5h / 168h consumed
**Lookahead lock**: committed at 5de2224 BEFORE any results — P1-K5 invariant preserved (verify `git log -p data/lookahead_lock.json`)

## 1. Outcome summary

Y3 = **9th portfolio frozen-two-layer instance** (per launch design Bayesian prior 30-40%, matched).

### Failing gates (mechanical kill triggers fired):
- 🔥 **P0-K3 ABANDON** — PG&E LOO absolute residual IC max = **0.0128** vs floor 0.30. Single-firm dominance binding ABANDON candidate, though we did not pre-Phase-0 abandon because the partial-data diagnostic showed all 12 IOU had pixels.
- 🔥 **P1-K6** — PG&E LOO sub-period ratio < 0.50 at h=5 (pre_pge) and h=90 (post_bankruptcy_recent)
- 🔥 **Phase 1.5 Gate K B2 Lock 5** — sub-period sign reversal at horizons {21, 63, 90}
- 🔥 **Phase 1.5 Gate K B2 Lock 6** — inflated-n trap at horizons {5, 21} (pooled significant but sub-period 1+ insignificant)
- 🔥 **P2-K1 hard kill** — net Sharpe < 0.20 at ALL 5 horizons (best = +0.021 at h=5; worst = -3.59 at h=90)
- 🔥 **P2-K3 (Gate L)** — shift_7 / shift_1 ratio = **-22.6** (signal completely INVERTS at shift 7 vs shift 1). Lag-exploitation narrative DISAPPEARS.
- 🔥 **P2-K4 (Gate M)** — gross_alpha / annual_cost ratio < 2.0 at all horizons (best = 1.11 at h=5)
- 🔥 **P2-K6 (walk-forward)** — only 2/5 folds positive (fold_1 2018 +1.85; fold_2 2019-2020 +0.38; others negative)

### Passing gates (mechanism PARTIAL support):
- ✅ **P0-K1** per-IOU n ≥ 20 — all 12 IOU; PPL = 218 pixels across 107 days (Day 1 PARTIAL artifact fully resolved at full overlay)
- ✅ **P0-K5** universe n=12 ≥ 8
- ✅ **P0-K6** FERC HIFLD schema stable
- ✅ **P0-K7** budget $0 (zero-LLM by design)
- ✅ **P0-#8** scoop LOW (Brattle Oct-2025 whitepaper only MED-LOW monitor)
- ✅ **P0-K10** zero-LLM architecture invariance intact ($0, WebFetch deny enforced)
- ✅ **P1-K1** Layer A — 3 cells pass Bonferroni-12 critical t=2.81 (≥ 3 threshold) — but with SIGN INCONSISTENCY
- ✅ **P1-K2** F-test cross-IOU-tier — passes at h={5, 63, 90} with p ≤ 0.0005
- ✅ **P1-K5** Day 5 lookahead lock invariance — commit 5de2224 precedes ALL results commits

## 2. Diagnostic — where did Layer A pass but tradability fail?

### 2.1 Cells passing Bonferroni-12 (3 of 9 effective):

| iou_tier | season_tier | horizon | n_long | n_short | mean_ls_car | t_stat | sign |
|---|---|---|---|---|---|---|---|
| CA-major | peak | 63 | 944 | 944 | +0.0239 | +3.46 | **+** ✓ matches hypothesis |
| CA-major | peak | 90 | 944 | 944 | +0.0280 | +3.86 | **+** ✓ matches hypothesis |
| non-CA-fire-exposed | peak | 90 | 944 | 944 | +0.0128 | +3.20 | **+** ✓ matches hypothesis |
| **(sign reverse cells)** | | | | | | | |
| CA-major | off | 63 | 842 | 842 | **-0.0690** | **-5.77** | **-** 🔥 OPPOSITE direction |
| CA-major | off | 90 | 842 | 842 | **-0.0784** | **-5.98** | **-** 🔥 OPPOSITE direction |

The 3 "passing" cells (positive LS, matching hypothesis) are entirely within **CA-major peak season** at long horizons. But the SAME tier (CA-major) at OFF season at the SAME horizons has even LARGER ABSOLUTE LS-CAR in the OPPOSITE direction (-7%, -8% with t=-6).

This is **not a directional cross-section signal** — it's a **regime-dependent CA-major-only effect with season-tier-conditional sign reversal**.

### 2.2 PG&E LOO at pooled level:

| horizon | full_ic | residual_ic | abs ratio | n_obs |
|---|---|---|---|---|
| 1 | 0.0057 | 0.0091 | 1.61 | 32,674 |
| 5 | -0.0069 | -0.0036 | 0.53 | 32,674 |
| 21 | 0.0010 | 0.0056 | 5.51 | 32,674 |
| 63 | 0.0040 | 0.0128 | 3.23 | 32,398 |
| 90 | -0.0141 | -0.0012 | 0.08 | 32,074 |

**All |ic| ≤ 0.0141** — the pooled IC is **practically zero**, regardless of PG&E inclusion. The 3 cells that pass Bonferroni-12 do so because of large n (944 obs per decile), not because of meaningful magnitude.

Max |residual_ic| = 0.0128 << 0.30 floor → P0-K3 hard ABANDON.

### 2.3 Phase 1.5 sub-period sign analysis:

| sub_period | horizon | ls_car | sign | t_stat | significant_at_t2 |
|---|---|---|---|---|---|
| pre_pge (2015-01..2017-09) | 1, 5, 21, 63, 90 | ~0 | + or - small | < 2 | False at ALL |
| **pge_catastrophic (2017-09..2018-12)** | 1 | +0.0024 | + | **2.17** | True ✓ |
| | 5 | +0.0094 | + | **3.46** | True ✓ |
| | 21 | +0.0054 | + | 1.13 | False |
| | **63** | **-0.0164** | **-** | **-2.28** | True 🔥 |
| | **90** | **-0.0247** | **-** | **-3.21** | True 🔥 |
| post_bankruptcy_recent (2019-01..2025-12) | 1, 5, 21 | small + | + | 0.56-2.22 | only h=21 |
| | 63, 90 | small + | + | < 1 | False |

The signal LIVES in **2018 PG&E catastrophic year only**, at h=1 and h=5 (short-window). Even there, it FLIPS SIGN at h=63 and h=90.

### 2.4 Gate L lag-exploitation test (P2-K3 binding):

The narrow novel framing — "FIRMS detection precedes NIFC official perimeter publication by ~18 days; trade window exists" — is FALSIFIED by Gate L:

| shift_days | best-horizon net Sharpe |
|---|---|
| 1 | **+0.0215** (near zero) |
| 2 | (interim) |
| 7 | **-0.4857** (strongly negative) |
| | ratio = -22.6 ← 🔥 SIGNAL INVERTS |

The signal is **news-day-only** (or sub-day, possibly intraday). By shift_7, the signal completely reverses (active fire pixels now PREDICT positive equity drift, not negative — likely mean-reversion / overreaction correction).

### 2.5 Walk-forward 5-fold CV:

| fold | net_sharpe | pass |
|---|---|---|
| fold_0 2015-2017 (pre-PG&E) | -0.79 | ❌ |
| fold_1 2018 (PG&E catastrophic) | **+1.85** | ✓ |
| fold_2 2019-2020 (early post-bankruptcy) | +0.38 | ✓ |
| fold_3 2021-2022 | -0.61 | ❌ |
| fold_4 2023-2025 | -0.73 | ❌ |

Confirms the **regime-dependent narrow-window** finding. The hypothesis works in **one year (2018)** and partially in 2019-2020, then disappears or reverses.

## 3. Three sub-modes confirmed

Y3 confirms three new portfolio sub-modes (candidates for meta-harness ledger):

### Sub-mode 1: Single-firm-dominance
PG&E (PCG) accounts for 21% of total tagged pixels (69,001 of 330,749) but absolute residual IC after PG&E exclusion = 0.013 (below 0.30 floor). Cross-section signal is mostly PG&E-specific, not generalizable.

### Sub-mode 2: Lag-exploitation-disappear
Median 18-day FIRMS-precedes-NIFC perimeter publication lag (CAMP=18d, WOOLSEY=11d, DIXIE=29d in pilot) exists. But equity-side signal at shift_1 vs shift_7 INVERTS (ratio -22.6). The "real-time satellite vs official disclosure lag exploitation" narrow novel framing is FALSIFIED on the equity side.

### Sub-mode 3: Regime-dependent-narrow-window
The signal works in PG&E catastrophic year (2018) and weakly in 2019-2020, then disappears/reverses. Walk-forward 2/5 positive folds. The mechanism is real (CA fires → PG&E equity drift) but the cross-section signal does NOT generalize across periods.

## 4. Lock invariance preserved

```
$ git log --oneline data/lookahead_lock.json
5de2224 P1-K5 invariant: Day 5 lookahead lock + layer_a + phase15_gate_k modules
```

The lookahead lock commit (5de2224) precedes ALL commits introducing statistical results. The frozen-two-layer outcome is an HONEST NEGATIVE RESULT, not a p-hacking failure.

Hypothesis sign-direction pre-registered: "high pixel_zscore → SHORT, low → LONG; L-S = decile_1 - decile_10".

The 3 passing cells (CA-major peak h={63, 90}) DO go in the pre-registered direction (+LS). But other passing cells (CA-major off h={63, 90}) go OPPOSITE direction (-LS). And the average pooled IC is essentially zero. The pre-registered direction is **NOT confirmed broadly**.

## 5. Cross-repo lessons preserved

- ✅ **Zero-LLM architecture (A3+A4) intact** — $0 cumulative, WebFetch deny enforced, no LLM-as-feature failures. A4 precedent direct transfer SUCCESSFUL as architecture-only outcome (mechanism doesn't depend on LLM vendor stability).
- ✅ **D8 sector-ETF hedge architecture (XLU 1×β variant)** — engineered correctly; Sharpe attribution shows hedge subtracted XLU exposure cleanly (visible in fold-level Sharpe distribution).
- ✅ **F6 Lock A dedup-by-default** — enforced (per (firm_id, fire_date) unique tuple).
- ✅ **F6 Lock B unique count cross-check** — enforced.
- ✅ **F6 Lock C self-correction discipline** — this FROZEN_TWO_LAYER.md is the discipline in action.
- ✅ **B2 Lock 5 dedicated Phase 1.5 Gate K** — DETECTED sign-reversal at h={21, 63, 90}. This is exactly why the Lock exists.
- ✅ **B2 Lock 6 inflated-n trap warning** — DETECTED at h={5, 21}. Pooled t was significant but sub-period was not.

## 6. Pod status

- **Climate Utility pod**: 1st instance FROZEN (NOT LOCKED).
- **Climate/ESG pod 1st LOCKED 공석 fill**: ❌ NOT FILLED — remains open for future Climate-domain candidates.
- 17th portfolio pod ESTABLISHED with NEGATIVE first-instance outcome.

## 7. ADIA Lab Climate RFP institutional fit

Original launch design noted ADIA Lab RFP fit as institutional incentive. Frozen-two-layer outcome means:
- ❌ NO LAYER A LOCKED → ADIA Lab submission NOT applicable
- ❌ NO SSRN publication of positive result
- ⚠️ HONEST NEGATIVE RESULT could still be published as a "failed replication of widely-expected FIRMS-utility cross-section" — but this is a separate publication track (replication-failure venue, not main backtest paper)

## 8. Next-step gate (governance review at meta-harness)

1. **STOP** — no further development in this repo. NO gh push from this repo per CLAUDE.md §9 governance fence.
2. **User meta-harness 복귀** → governance review → minimal post-mortem extraction at `reports/postmortems/frozen_two_layer_extraction_2026-05-23.md`.
3. **9th portfolio frozen-two-layer instance** logged in meta-harness ledger.
4. **3 sub-modes** (single-firm-dominance, lag-exploitation-disappear, regime-dependent-narrow-window) registered in meta-harness sub-mode taxonomy.

## 9. Key facts for archival

- Tagged HC80 pixels: 330,749 (Terra 70K + Aqua 84K + SNPP 38K + NOAA20 7K - approx; final full overlay)
- (IOU, day) tuples: 20,190 (below 36K target due to sparse panel)
- Merged signal × forward returns rows: 33,180
- Effective Bonferroni cells: 9 / 9 non-empty (BONF_12 mode, critical t=2.81)
- Cells passing: 3 / 9 (P1-K1 PASS, but with sign inconsistency)
- F-test p-values: 0.0005 (h=5), 5e-7 (h=63), 1e-7 (h=90) — cross-sectional structure exists
- PG&E LOO absolute max |residual_ic|: 0.0128 (vs floor 0.30 → P0-K3 ABANDON)
- Best net Sharpe (XLU-hedged, 6bp cost): +0.0215 at h=5 (vs floor 0.35 → P2-K1 hard kill)
- Walk-forward positive folds: 2/5 (vs floor 3/5)
- Gate L shift_7/shift_1 ratio: -22.6 (signal inverts; vs floor 0.50)

## 10. Verifiability

```bash
# Reproduce
uv sync && export FIRMS_MAP_KEY=...  # free signup at firms.modaps.eosdis.nasa.gov/api/map_key/
uv run python scripts/run_phase1_step11_overlay.py --start-year 2015 --end-year 2025  # ~3-6h
uv run python scripts/run_phase1_pipeline.py
uv run python scripts/run_phase2_tradability.py

# Verify lookahead lock pre-registration
git log -p data/lookahead_lock.json

# Verify tests
uv run pytest tests/ -v  # 62 passed
```

All statistical computations git-hash-locked at commits ce19193 → 175c838 (bootstrap through final). Resume after OOM at commit 57e4a85.

---

**Decision**: STOP. Climate Utility pod 1st instance frozen-two-layer. Sub-mode candidates registered. No gh push from this repo. Meta-harness governance review required.
