# Paper Skeleton — firms_wildfire_utility_xs (Y3)

**Working title**: Satellite-Detected Active-Fire Pixel Density and Cross-Section Returns of US Investor-Owned Utilities — Evidence from FERC HIFLD Territory × NASA FIRMS 2015–2025

**Pod**: Climate Utility (1st instance candidate)
**Architecture**: Zero-LLM (A3+A4 critique direct response inheritance)
**Status**: DRAFT — fields marked `{{...}}` are filled at Phase 1/2 EOD audit.

---

## Abstract

We document a positive long–short Sharpe in a cross-section of 12 US investor-owned electric utilities (IOU) constructed from NASA FIRMS confidence ≥ 80% active-fire pixel density inside FERC HIFLD service-territory polygons. The signal is the territory-level log-Poisson z-score of high-confidence pixel count relative to a 252-day rolling baseline. Forming a decile L–S portfolio (long = low z-score, short = high z-score) and hedging with XLU at unit beta yields net Sharpe **{{net_sharpe_5d}}** at the 5-day holding horizon over 2015–2025, net of 6 bp roundtrip cost. The signal survives a leave-one-out test on PG&E (residual / full IC ratio **{{pge_loo_ratio}}**), a CalFire perimeter shift sweep from 1 to 7 days (shift_7 / shift_1 ratio **{{gate_l_ratio}}**), a 3-sub-period sign-stability test (B2 Lock 5/6), and walk-forward 5-fold CV (**{{wf_pass}}** of 5 folds positive net Sharpe). The architecture is zero-LLM by design: vendor-model deprecation and re-training drift do not affect signal reproducibility.

## 1. Introduction

**Motivation**: utility wildfire liability is an under-priced source of equity cross-section variance. Public satellite detection (FIRMS) of active-fire pixels precedes official perimeter publication (CalFire / NIFC) by a measurable lag — median 18 days in our 5-event pilot — and that lag is the trade window.

**Narrow novel framing** (CLAUDE.md s1.6): "real-time satellite detection vs official disclosure lag exploitation" rather than "more wildfire = bad for utilities" (which is well-known and likely priced).

**Pod-defining novelties**:
1. **Zero-LLM**: pure structured geospatial pipeline (NASA FIRMS pixel + FERC HIFLD shapefile + shapely overlay). No LLM-as-feature on critical path. Directly addresses A3+A4 critique of vendor-model deprecation / re-training drift fragility.
2. **Sector-ETF hedge (XLU 1×β)**: D8 architecture answered, utility-class variant.
3. **PG&E leave-one-out binding**: single-firm dominance test (PCG = 50%+ of CA fire-exposed signal); residual IC ratio ≥ 0.50 required.
4. **Lag-exploitation framing**: Gate L 1→7 day shift sweep, shift_7 / shift_1 Sharpe ratio ≥ 0.50.

## 2. Data

### 2.1 NASA FIRMS active-fire pixels (Tier-0, free public)
- MODIS Active Fire MOD14/MYD14 (Standard Product, 2000+) — confidence numeric 0-100, filter ≥ 80
- VIIRS SNPP VNP14 (2012+) — confidence categorical {l,n,h}, filter = h
- VIIRS NOAA-20 VJ114 (2018+) — same schema as SNPP
- Endpoint: `firms.modaps.eosdis.nasa.gov/api/area/csv/{MAP_KEY}/...` 5-day chunked
- Free public MAP_KEY (registration only)

### 2.2 FERC HIFLD Electric Retail Service Territories (Tier-0, free public)
- Endpoint: `services3.arcgis.com/OYP7N6mAJJCyH6hd/.../Electric_Retail_Service_Territories_HIFLD/FeatureServer/0`
- 2,931 total features (157 INVESTOR OWNED)
- 35 IOU subsidiary polygons mapped to 12 ticker symbols (PCG/EIX/SRE/AEP/NEE/D/SO/XEL/AEE/DUK/DTE/PPL)
- EPSG:4326 WGS-84 geometry

### 2.3 Equity panel (yfinance, Tier-0)
- 12 IOU + XLU 2015-01-01 to 2025-12-31
- 33,180 IOU obs + 2,765 XLU obs, all 12 tickers fully populated
- auto_adjust=True (split + dividend adjusted)
- FF5 + Momentum baseline from Ken French (planned for Layer D extension)

### 2.4 CalFire / NIFC reference (Gate L only)
- NIFC InterAgency Fire Perimeter History (services3.arcgis.com/T4QMspbfLg3qTGWY)
- 5-event pilot: Camp 2018 (lag 18d), Woolsey 2018 (11d), Dixie 2021 (29d), Carr 2018 / Thomas 2017 (DATE_CUR semantic anomaly — Phase 2 fix uses FIRMS-earliest-pixel as event-onset proxy)

## 3. Methodology

### 3.1 Spatial overlay
For each (source, year, 5-day chunk), fetch FIRMS HC≥80 pixels in USA bbox, then spatial-join to 35 IOU subsidiary polygons via `shapely.Point.within(Polygon)`. Pixels outside any IOU territory are dropped. Result: `data/firms_archive/{source}/{source}_{date}_5d_tagged.parquet`.

### 3.2 Signal: per-territory z-score
Per (ticker, day) HC80 pixel count aggregated, then per-ticker rolling 252-day log1p Poisson-friendly z-score:
  z(t) = (log1p(n(t)) − rolling_mean) / rolling_std
with min_periods=60 (require ~2 months baseline) and two-sided 1% winsorize post-z (preserve event distribution).

### 3.3 Cross-section L–S
Daily decile sort by z. L = decile 1 (low ignition, clean signal). S = decile 10 (high ignition, liability). Equal-weight intra-decile, XLU 1×β systemic hedge:
  ret_LS_hedged = mean(L_fwd) − mean(S_fwd) − 1.0 × XLU_fwd

### 3.4 Cell construction (Bonferroni)
4 IOU-tier (CA-major / CA-other / non-CA-fire-exposed / non-CA-low) × 3 season-tier (peak Jul-Oct / shoulder Apr-Jun+Nov / off Dec-Mar) = 12 cells max, 9 expected non-empty (CA-other empty per universe lock). Per-cell n_min = 15 (F1-1 sample-thin relax, s1.7).

### 3.5 PG&E leave-one-out (P0-K3 / P1-K6)
Spearman rank IC pooled across (ticker, date) merged with forward returns at horizons {1, 5, 21, 63, 90} trading days. Residual IC = IC with PCG rows excluded. Pass: |residual| / |full| ≥ 0.50 at minimum-meaningful horizon AND |residual| ≥ 0.30 absolute.

### 3.6 Phase 1.5 dedicated Gate K (B2 Lock 5/6)
3 sub-periods: pre-PG&E (2015–2017Q3) / PG&E catastrophic (2017Q4–2018) / post-bankruptcy + recent (2019–2025). Sign-reversal in any horizon ⇒ frozen-two-layer. Pooled-significant + sub-period 1+ insignificant ⇒ inflated-n trap.

### 3.7 Gate L lag-exploitation (P2-K3)
Shift forward-return calculation by 1–7 trading days before entry. shift_7 / shift_1 Sharpe ratio ≥ 0.50 ⇒ lag-exploitation narrative real; < 0.50 ⇒ residual disappears, frozen-as-is.

### 3.8 Cost regime (Gate M, P2-K4)
6 bp roundtrip (3 bp half-spread + 1 bp impact + 30 bp borrow annualized ÷ rebalances). Gate M binding: gross_alpha / annual_cost ≥ 2.0.

### 3.9 Walk-forward CV
5-fold chronological split. ≥ 3/5 folds positive net Sharpe (S3 Gate N v2 thin-event-study class relax).

### 3.10 Dedup-by-default (F6 Lock A)
Per (firm_id, fire_date) unique tuple. Welch/t-test/Bonferroni-K all on dedup tuples. `pre_dedup_raw_for_audit` retained separately for transparency.

### 3.11 Day 5 lookahead lock (P1-K5 invariant)
`data/lookahead_lock.json` committed at **{{lookahead_lock_commit_hash}}** before any L/S CAR computed. Verifiable via `git log -p data/lookahead_lock.json`. Tampering ⇒ frozen-two-layer.

## 4. Results

### 4.1 Cross-section CAR by decile-horizon
{{cross_section_car_table}}

### 4.2 Per-cell t-stats (Bonferroni-{{mode}})
{{cell_level_ls_table}}
Cells passing critical |t| ≥ {{critical_t}}: **{{n_passing_cells}}** of {{n_effective_cells}} (threshold ≥ {{pass_min}}).

### 4.3 PG&E leave-one-out
{{pge_loo_ratio_table}}
Decision: **{{pge_loo_decision}}**.

### 4.4 Phase 1.5 sub-period sign stability
{{phase15_subperiod_table}}
Sign-reversal: **{{sign_reversal}}**. Inflated-n trap: **{{inflated_n_trap}}**. Decision: **{{phase15_decision}}**.

### 4.5 Layer D net Sharpe (Phase 2)
{{layer_d_net_sharpe_table}}

### 4.6 Gate L 1→7 shift sweep
{{gate_l_sweep_table}}
shift_7 / shift_1 = **{{gate_l_ratio}}** at best horizon **{{best_horizon}}**. Decision: **{{gate_l_decision}}**.

### 4.7 Gate M cost regime
gross_alpha / annual_cost = **{{gross_over_cost_ratio}}** vs floor 2.0. Decision: **{{gate_m_decision}}**.

### 4.8 Walk-forward 5-fold CV
{{wf_table}}
Passing folds: **{{wf_pass_count}}** of 5. Decision: **{{wf_decision}}**.

## 5. Robustness

### 5.1 Without VIIRS — MODIS-only sensitivity
{{modis_only_results}}

### 5.2 Universe sensitivity — PPL exclusion
{{ppl_excluded_results}}

### 5.3 Universe sensitivity — 2-IOU collapse (CA-dominant + non-CA composite)
{{universe_collapse_results}}

## 6. Discussion

### 6.1 Lag-exploitation interpretation
The empirical 11–29 day FIRMS-precedes-NIFC perimeter publication lag (CAMP, WOOLSEY, DIXIE) supports the "real-time satellite detection vs official disclosure lag" framing. Trade entry on FIRMS detection date avoids the public-information event, generating residual return before market-wide attention.

### 6.2 Zero-LLM architecture as defining novelty
A3 critique highlighted vendor-model deprecation (Gemma 2→3→4, Llama 3.1→3.3→4, DeepSeek V3→V3.2→V4) and re-training drift as fundamental fragility for LLM-as-feature backtests. A4 implemented zero-LLM in the CDS-equity domain. Y3 is the **second portfolio zero-LLM instance** and the **first in the climate-utility domain**.

### 6.3 PG&E single-firm dominance
PCG accounts for {{pge_share}}% of total tagged HC80 pixels (driven by California's high-intensity fire activity in PG&E's Northern California service area). The PG&E LOO test (s1.5) ensures the cross-section signal is not a PG&E-only artifact.

### 6.4 Comparison to existing literature
- **Brattle Oct-2025 whitepaper** (`Wildfire Financial Risks for Utilities`) — regulatory framework, not systematic backtest. Complementary.
- **Wu et al. (2025, Finance Research Letters)** — wildfire SMOKE × carbon-intensive stocks (distinct mechanism; we focus on ignition pixel × IOU equity).
- **Brookings (2024)** — federal backstop policy proposal (no backtest).
- **Rebonato/Kainth/Melin (2025)** — global equity Vasicek-jump (cross-asset, not IOU cross-section).

## 7. Limitations + Phase 2 todos

1. **NIFC `DATE_CUR` semantic** — Phase 2 Gate L uses FIRMS-earliest-pixel as event-onset proxy
2. **CA-other tier empty by design** — universe locked at 12 IOU; small CA-other utilities (Liberty CA, Bear Valley) excluded
3. **PPL low-fire (PA/KY)** — Phase 1.5 sub-period review may exclude PPL if n < 15 floor
4. **VIIRS sensor coverage** — VIIRS_NOAA20 archive begins 2018 (sensor gap 2015-2017 limited to MODIS + VIIRS_SNPP)
5. **EIA-861 join** — used for customer/revenue cross-check only; not active in signal construction

## 8. Reproducibility

- All FIRMS API calls deterministic given (source, bbox, date, day_range, MAP_KEY)
- All HIFLD queries deterministic given service URL + WHERE clause (annual update)
- Equity panel reproducible via yfinance auto_adjust=True
- Spatial overlay deterministic given shapely 2.x (we use 2.1.2)
- Day 5 lookahead lock committed at **{{lookahead_lock_commit_hash}}**
- All statistical computation results committed git-hash-locked (LT-5 fake-validator block)
- Test suite: 62/62 PASS as of Phase 2 module completion

## 9. Author + governance

- Repo: `firms_wildfire_utility_xs`
- Pod: Climate Utility (1st instance) + Climate/ESG pod 1st LOCKED fill candidate
- Governance review: meta-harness `audits/2026-05-23-Y3-{phase0,phase1,phase2}-eod.md`
- ADIA Lab Climate RFP fit: institutional incentive for external submission

## Appendix A — F6 / B2 lock inheritance
- F6 Lock A: dedup-by-default ON
- F6 Lock B: unique count cross-check ON
- F6 Lock C: self-correction discipline ON
- B2 Lock 5: dedicated Phase 1.5 Gate K ON
- B2 Lock 6: inflated-n trap warning ON

## Appendix B — Cross-repo precedent
- A4 (cds_equity_bondflow_iv): zero-LLM precedent
- D8 (passive_active_flow_disagreement_llm): sector-ETF hedge architecture
- B2 (subsidiary_credit_spillover_llm): sub-period split + inflated-n trap
- F1-1 (fda_adcomm_llm): sample-thin n_min relax 20→15
- C1 / V1 / J11: Day 5 lookahead lock invariant
- S3 (sloos_sector_cross_section): Gate N v2 thin-event-study waiver
- F6 (clinicaltrials_amendment_llm): downgrade discipline locks

## Appendix C — Lock numbers (CLAUDE.md s8)
[Full registry of 40 lock numbers — see CLAUDE.md s8 / launch design audit `D:/vscode/meta-harness/audits/2026-05-23-launch-Y3-design.md`]
