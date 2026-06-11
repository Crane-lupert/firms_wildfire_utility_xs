# firms_wildfire_utility_xs (Y3)
> **Token efficiency** (meta-harness 2026-05-25 v2): `<internal>/meta-harness/templates/token-efficiency-policy.md` 의 전 §부 (§1-§9) 준수. 핵심: research·설계·결정 토의 컨텍스트는 collaboration-value 보존 (auto-verbose — risk/trade-off/대안 surface 의무) / 단순 lookup·status·code-only 만 caveman terse / Agent `model` 명시 의무 (research synthesis=opus, mechanical=sonnet 또는 haiku) / Bash anti-pattern (tail/head/grep/cat/ls/echo) 금지 / MEMORY index 1줄 권장 / Reference > restate / TodoWrite for plan / No-redup tool calls / shared_utils first. 도입 audit `audits/2026-05-24-token-efficiency-codification.md` (+ Amendment §7 2026-05-25 공동 연구자 lock).


NASA FIRMS (MODIS+VIIRS) confidence≥80% active-fire pixel × FERC HIFLD utility service territory (EIA-861 join) GIS overlay → "fire-ignition-pixel-count-in-IOU-territory" z-score → cross-section: 12 IOU (PCG/EIX/SRE/AEP/NEE/D/SO/XEL/AEE/DUK/DTE/PPL) post-detection equity drift T+1~T+90 PEAD-analogue L/S + XLU systemic utility hedge. **ZERO-LLM architecture** (A3+A4 critique direct response inheritance — vendor model deprecation / re-training drift / API retire fragility 회피). Pure structured geospatial (rasterio + geopandas + shapely). Pod: Climate Utility (NEW — 17번째 portfolio pod 1st instance + Climate/ESG pod 1st LOCKED 공석 fill 시도, epa_enforcement_llm frozen regulatory text + F2 REIT frozen + S1/S3 sloos sector-level 와 distinct). Bonferroni-12 (or 6 sample-thin relax). F6 escape 6/6 명시. F1-1 sample-thin acknowledged Day 1 (universe ~12 IOU, n_min relax 20→15). ADIA Lab climate RFP fit institutional incentive.

## 0. ZERO-LLM ARCHITECTURE (A3+A4 critique direct response inheritance)

A3+A4 critique 의 직접 응답 inheritance — vendor model deprecation (Gemma 2 → 3 → 4 / Llama 3.1 → 3.3 → 4 / DeepSeek V3 → V3.2 → V4) / re-training drift / API retire 등 LLM-as-feature 의 backtest 재현 fragility 회피. A4 (cds_equity_bondflow_iv) = portfolio first zero-LLM, Y3 = second zero-LLM 단 distinct domain (CDS-equity finance vs climate-utility geospatial). **NO LLM dependency on critical path**:
1. Primary signal = pure structured geospatial (NASA FIRMS pixel + FERC HIFLD shapefile + shapely overlay)
2. NO LLM-as-feature in alpha generation pipeline
3. Emergency LLM cap $1 only for rare NIFC fire-incident narrative text classification (≤ 1% events) — default spend $0
4. **P0-K10 trigger**: LLM-as-feature usage detected (other than emergency text classification) → immediate audit + restart

## 1. 강제 규칙 (QR Scout discovery, zero-LLM + geospatial)

1. **LLM cap=$1 emergency-only** — `shared_utils.openrouter_client(project="firms_wildfire_utility_xs" cap=$1)`. API key load 는 portfolio-coordination 중앙 config 가 처리. **Default $0 spend expected** (zero-LLM design).
2. **Zero-LLM architecture Lock** — Anthropic Claude / Gemma / Llama / DeepSeek / Qwen 등 **모든 LLM 의 critical-path 사용 금지**. emergency NIFC text classification (≤ 1% events) 만 허용, $1 cap covers.
3. **NASA FIRMS confidence≥80% primary filter Lock** — MODIS Active Fire MOD14/MYD14 + VIIRS Active Fire VNP14/VJ114 standard product, confidence rating ≥ 80% (high) 만 사용. False-positive ~10-20% 예상, CalFire/NIFC ground-truth cross-check 의무.
4. **FERC HIFLD utility service territory + EIA-861 join Lock** — annual update mature reference, 12 IOU coverage (PCG/EIX/SRE/AEP/NEE/D/SO/XEL/AEE/DUK/DTE/PPL). shapely polygon overlay deterministic.
5. **PG&E leave-one-out R2 mandatory Lock** — full sample IC vs PG&E-drop residual IC, residual / full ratio ≥ 0.5 PASS Phase 1.5 Gate K binding. residual IC < 0.30 absolute → P0-K3 CRITICAL over-fit ABANDON.
6. **CalFire perimeter Gate L shift sweep 1→7 days mandatory Lock** — FIRMS real-time pixel vs CalFire perimeter T+1~T+7 official disclosure lag exploitation framing. shift_7 / shift_1 Sharpe ratio ≥ 0.5 PASS, < 0.5 → P0-K4 CRITICAL OR P2-K3 frozen-two-layer.
7. **F1-1 minority-class n_min 15 (sample-thin acknowledged Day 1)** — universe ~12 IOU 의 사정으로 F1-1 standard n_min 20 relax to 15. per (IOU-tier × season-tier) cell n_with_event ≥ 15 events (live-safe floor relax). dedup-by-default per (firm_id, fire_date) unique tuple (F6 downgrade Lock A).
8. **B2 lesson Lock 5 — dedicated Phase 1.5 Gate K**: 3 sub-period sign reversal check (2015-2017 pre-PG&E / 2017-2018 PG&E catastrophic Tubbs+Camp Fire / 2019-2024 post-bankruptcy + 2025), separate from Phase 1 Layer A + Phase 2 Gate K. 2 sub-period if scope reduce (merge pre-PG&E + post-PG&E).
9. **B2 lesson Lock 6 — Phase 1 inflated n trap warning**: sub-period 1+ insignificant 시 frozen-two-layer warning (full-sample n inflated 때문에 t-stat 만 보면 PASS 가능).
10. **Universe lock — 12 US IOU**: PCG/EIX/SRE (CA-major) + AEP/NEE/D/SO/XEL/AEE/DUK/DTE/PPL (non-CA fire-exposed + non-CA low-fire). (IOU, day) tuple ~36K base, /12 cell ≈ 3K/cell average. Universe min 8 firms (P0-K5 trigger 미달 시 universe expand municipal+co-op with mutual exclusion verify).
11. **Forward horizons lock** — {1, 5, 21, 63, 90 trading day} post-pixel-detection equity drift window, PEAD-analogue framework. 5 horizons. Bonferroni-K = 4 IOU-tier (CA-major / CA-other / non-CA-fire-exposed / non-CA-low) × 3 high-fire-season-tier (peak / off / shoulder) = **12 cells**, critical t ≈ **2.81** 양측 α=0.05. **Bonferroni-6 cell-power relax**: 2 IOU-tier × 3 season-tier = **6 cells**, critical t ≈ **2.64**.
12. **F6 escape mechanism 6 명시** — event-study CAR spread (firm-level fire-detection-event-window IOU equity) ✓ / firm pre-strat (IOU-tier × season-tier) ✓ / minority n ≥ 15 relax (sample-thin acknowledged Day 1) ✓ / FIRMS pixel × FERC territory baseline-外 component ✓ / **NEW item 5: pure structured geospatial + zero-LLM architecture (A3+A4 critique direct response inheritance) — pod-defining novelty** ✓ / **NEW item 6: market-neutral L/S via XLU systemic hedge** (D8 architecture 답습, utility class variant) ✓.
13. **Cross-vehicle dedup-by-default rule (F6 downgrade Lock A)** — per (firm_id, fire_date) unique tuple dedup DEFAULT. Welch/t-test/Bonferroni-K 모두 dedup tuple 단위. row-iteration aggregation 사용 시 *explicit* `pre_dedup_raw_for_audit` key 분리 의무 + paper §methodology disclosure.
14. **Layer D 5-component baseline lock** — **FF5 + Mom + XLU utility ETF return + Brookings 2023 physical risk regional baseline + Smoke-stocks 2025 Fin Letters smoke-day return baseline**. Day 5 commit hash 안 박힘.
15. **F6 absorption gate Δ Sharpe ≥ 0.35** — T+5~T+63 holding aggressive, XLU-hedged net Sharpe binding (slightly lower than typical 0.40 given thin-event-study class).
16. **Layer A vs Layer D 분리 보고** — F1-6 inheritance. mechanism PASS / tradability FAIL 가 valid frozen-two-layer.
17. **Walk-forward 5-fold CV (3/5 PASS relax)** — 5-fold chronological split (2015-2017 / 2018 / 2019-2020 / 2021-2022 / 2023-2025), ≥ 3/5 fold positive net-cost Sharpe (thin-event-study class S3 Gate N v2 direct transfer).
18. **S3 Gate N v2 thin-event-study class waiver Lock** — total cells < 12 + per-cell n_min ≥ 15 시 forward OOS gate waived (S1/S3 thin-event-study class direct transfer).
19. **Gate M net-of-cost** — utility decile L/S XLU hedge. equity rebalance ~3bp + 30bp borrow ~ **6bp roundtrip cost** (utility low-cost class, lower than CDS-equity daily-horizon A4 ~12bp). gross_alpha / annual_cost ≥ 2 strict.
20. **Day 5 lookahead lock** — Phase 1 Day 5 EOD 안 fire-pixel-z-score-sign-direction + decile-cutoff 모두 `data/lookahead_lock.json` commit. git hash 안 박힘 (C1/C1.1/V1/D8/J11/A4 cross-repo invariant). post-hoc verifiable via `git log -p data/lookahead_lock.json`. 위반 시 P1-K5 immediate frozen-two-layer. **추가**: dedup-by-default Lock A/B + B2 Lock 5/6 + PG&E LOO Lock + Gate L Lock + zero-LLM architecture violation 도 P1-K5 trigger.
21. **F6 downgrade audit Lock C inheritance** — PUBLIC + LAYER A LOCKED status 변경 시 self-correction commit + paper §X new section + repo front page status flip + repo README status badge 정합 모두 의무.
22. **Phase 0 #8 Product-market trigger (Brattle 2025 monitor 표준)** — weekly Day 1 + Day 5 + Day 12 자동 search: "Brattle 2024-2026 wildfire utility academic systematic backtest" / "NASA FIRMS FERC utility service territory cross-section equity 2024-2026" / "PG&E PCG EIX equity cross-section wildfire 2024-2026" / "Smoke-stocks 2024-2026 wildfire ignition extension" / "satellite active fire pixel IOU equity drift 2024-2026" / "Brookings 2024-2026 wildfire utility cross-section equity" / "climate physical risk utility cross-section 2024-2026". 출현 시 즉시 freeze. Scoop risk LOW (cleanest verdict per Y track deep-search, Brattle 2025 practitioner whitepaper single MED not material).
23. **LT-1 declare** — Phase 1 full sample FIRMS pixel × FERC territory overlay (~36K tuple) protected long task. declared duration max 168h hard cap + heartbeat 3-hour interval (LT-2) + actual vs declared (LT-3) at Phase EOD + early termination audit (LT-4) + fake validator block (LT-5).
24. **Karpathy 4원칙** + drift-watchdog 매 phase + abandon-criteria 매 phase + karpathy-guidelines 신규 task + protected-long-task (Phase 1 full overlay + Layer A statistical batch) + repo-autonomy-overnight + tdd.
25. **Tests 의무** — 모듈마다 unit test, total ≥ 40 tests Day 14 까지. uv-pytest.
26. **Resume harness** — `shared_utils.checkpoint` atomic save 매 step. NASA FIRMS bulk fetch + GIS overlay manifest 누적.

## 2. 데이터 sources

- **NASA FIRMS (Tier-0, free public)**: MODIS Active Fire MOD14/MYD14 (2000-) + VIIRS Active Fire VNP14/VJ114 (2012-) standard product. Free MAP_KEY API + bulk historical download. confidence≥80% filter.
- **FERC HIFLD (Tier-0, free public)**: Electric Retail Service Territories shapefile, annual update mature reference. https://hifld-geoplatform.opendata.arcgis.com/
- **EIA-861 (Tier-0, free public)**: Annual Electric Power Industry Report — utility service territory + customer/revenue cross-check. https://www.eia.gov/electricity/data/eia861/
- **yfinance / Stooq (Tier-0, free public)**: 12 IOU equity (PCG/EIX/SRE/AEP/NEE/D/SO/XEL/AEE/DUK/DTE/PPL) + XLU utility ETF + FF5/Momentum (Ken French CSV) historical price
- **CalFire perimeter database (Tier-0, free public, reference only)**: Gate L lookahead validation reference, NOT primary signal. https://www.fire.ca.gov/incidents/
- **NIFC federal database (Tier-0, free public, reference only)**: P0-K2 false-positive validation reference. https://www.nifc.gov/
- **NO WRDS daemon** — pure free public data only (A4 와 distinct, A4 = WRDS Tier-2; Y3 = Tier-0 only)

## 3. Project type / Pod

- **Project type**: discovery-form alpha-research. Gate G v1.2 lock.
- **Pod**: **Climate Utility pod NEW first instance** (17번째 portfolio pod 1st instance + Climate/ESG pod 1st LOCKED 공석 fill 시도). epa_enforcement_llm frozen regulatory text + F2 REIT frozen + S1/S3 sloos sector-level 와 distinct.
- **Daemon-free**: ✓ (모든 data source Tier-0 free public)
- **Sample window**: 2015-2025 primary (~10 year), 3 sub-period split (B2 Lock 5)

## 4. Phase 0/1/2 plan (14d hard cap, ~68-168h overnight autopilot)

| Day | Task | Trigger / Gate |
|---|---|---|
| 1 | **Day 1 OBLIGATORY FIRST TASK (5 sub-tasks)**: (a) NASA FIRMS API free verify (MODIS+VIIRS historical + 3-hour-lag real-time, conf≥80%) + (b) FERC HIFLD + EIA-861 shapefile + GIS overlay dry-run PG&E + 1-day FIRMS intersect + (c) 12 IOU equity USAGE-PASS + (d) **CRITICAL** per-IOU FIRMS pixel n_min ≥ 20 territory projection + (e) pair sufficiency (IOU, day) ≥ 36K + high-fire-season events ≥ 50/yr/IOU + per-cell n_min ≥ 15 Bonferroni-12 + scoop re-check #1 | **P0-K1 CRITICAL, P0-K2, P0-K3, P0-K4, P0-K5, P0-#8** |
| 2 | Day 1 result audit + 2-IOU collapse OR sub-period scope reduce (conditional) + Phase 0 EOD | P0-K6 |
| 3-4 | Full sample FIRMS pixel × FERC territory overlay (2015-2025 historical, ~36K tuple) + IOU territory pixel z-score computation | (computation) |
| 5 | Cross-section CAR computation (T+1~T+90) + Cell construction + dedup audit + **Day 5 lookahead lock commit** + PG&E LOO pilot + scoop re-check #2 | P1-K5, P0-#8 |
| 6-7 | Bonferroni-12 (or 6 relax) cell t-test + F-test (5 horizons) | P1-K1, P1-K2 |
| 8 | **Phase 1.5 dedicated Gate K (B2 Lock 5)** 3 sub-period sign reversal + B2 Lock 6 inflated n trap + **PG&E LOO R2 mandatory** + Phase 1 EOD audit + outcome decision | P1-K6, (governance) |
| 9-11 | Long-short utility decile + XLU hedge + cost adjustment + Gate K Phase 2 + **Gate L CalFire perimeter shift sweep 1→7** + Gate M | P2-K1, P2-K2, P2-K3, P2-K4 |
| 12 | Walk-forward 5-fold CV + scoop re-check #3 | P2-K6, P0-#8 |
| 13 | Phase 2 EOD audit + LAYER A LOCKED OR frozen-two-layer 결정 | (governance) |
| 14 | paper_v1 draft (~300-400 lines) + reproducibility README + status file → **STOP, no gh push from firms_wildfire_utility_xs** (governance review at meta-harness) | hard cap |

## 5. Outcome class (QR Scout discovery)

Y3 안에서는 **status file + draft artifacts 까지만** 작성. **GitHub public push 본 repo 안 직접 수행 X** — Day 14 후 사용자 meta-harness 복귀, governance review 후 meta-harness 에서 gh public push 결정/실행. **F6 downgrade audit Lock C self-correction discipline 의무 적용**.

- **LAYER A LOCKED**: 13-gate strict + B2 Lock 5/6 + PG&E LOO + Gate L CalFire perimeter + zero-LLM invariance (≥ 3 Bonferroni-12 OR ≥ 2 Bonferroni-6 PASS + F-test ≥ 3/5 + Net Sharpe ≥ 0.35 binding XLU-hedged + Phase 1.5 Gate K + B2 Lock 6 + PG&E LOO IC ratio ≥ 0.5 + Phase 2 Gate K + Gate L CalFire 1→7 ratio ≥ 0.5 + Gate M + WF 3-of-5 + Day 5 lookahead + dedup-by-default Lock A/B/C + zero-LLM architecture + S3 Gate N v2 waiver) → `LAYER_A_LOCKED.md` + paper_v1 draft + reproducibility README → **STOP** → 사용자 meta-harness 복귀 → governance review → **Climate Utility pod first LOCKED instance + Climate/ESG pod 공석 fill** 결정 → meta-harness 에서 gh public push 실행
- **frozen-two-layer**: Layer A PASS + Layer D FAIL → `FROZEN_TWO_LAYER.md` + post-mortem-negative-result-template draft → **STOP** → meta-harness review. 9th frozen-two-layer instance candidate.
- **ABANDONED-pre-Phase0**: P0-K1 CRITICAL fire (per-IOU FIRMS pixel n < 20 + 2-IOU collapse fail + universe expand municipal+co-op fail) → `ABANDONED.md` → STOP → meta-harness review. Sample-thin universe collapse sub-mode candidate.
- **ABANDONED P0-K3 PG&E over-fit**: PG&E LOO residual IC < 0.30 → **single-firm dominance binding ABANDON** → `ABANDONED.md`. Single-firm-dominance sub-mode 신설 candidate.
- **ABANDONED P0-K4 CalFire lookahead**: Gate L 1→7 shift sweep ratio < 0.5 → **narrow novel "lag exploitation" residual disappear FROZEN-AS-IS**. Lag-exploitation-disappear sub-mode 신설 candidate.
- **Scoop trigger**: weekly monitor → 14d 안 freeze 가능 → STOP → meta-harness review (Brattle 2025 academic partnership follow-up 가능성 LOW-MED).

## 6. 비대상

- Live-trading deployment (Y3 = QR Scout discovery, NOT live-trading-research)
- S1 SLOOS sector-level cross-section (Y3 = firm-level IOU utility)
- B2 firm-level subsidiary credit spillover (Y3 = wildfire pixel ignition mechanism)
- D11 FRY-9C internal regulatory (Y3 = climate-utility geospatial)
- J11 bank-level CCAR (Y3 = utility-level, NOT bank)
- D8 institutional flow disagreement (Y3 = climate-utility geospatial, distinct mechanism)
- A4 CDS-equity IV (Y3 = climate-utility geospatial, distinct domain — 둘 다 zero-LLM 단 domain distinct)
- epa_enforcement_llm regulatory text (Y3 = climate-utility geospatial, distinct mechanism)
- F2 REIT (Y3 = utility, distinct sector)
- LLM-as-feature in alpha generation pipeline (zero-LLM architecture by design)
- Continuous fire-weather regression as primary (Y3 = pixel event-based only)
- Smoke-day cross-section (Y3 = ignition pixel, NOT smoke transport — distinct mechanism)
- Insurance reinsurer pricing model (Y3 = equity-side latency narrow novel gap)
- GitHub public push 본 repo 안 직접 수행 (governance review at meta-harness 후 결정)
- OpenRouter API key 본 repo `.env` 직접 명시 (portfolio-coordination 중앙 config 가 처리)
- GITHUB_TOKEN 본 repo `.env` 직접 명시 (governance gate at meta-harness)

## 7. 참고 audit

- launch design + Change Manifest §0: `<internal>/meta-harness/audits/2026-05-23-launch-Y3-design.md`
- reference validation: `<internal>/meta-harness/audits/2026-05-23-Y3-reference-validation.md`
- prior-art strict 5-stage applied: `<internal>/meta-harness/audits/2026-05-23-Y3-prior-art-strict-5-stage.md`
- settings.json template: `<internal>/meta-harness/audits/2026-05-23-Y3-settings.json.template.md`
- bootstrap instructions: `<internal>/meta-harness/audits/2026-05-23-Y3-cp-bootstrap-instructions.md`
- overnight start prompt: `<internal>/meta-harness/audits/2026-05-23-Y3-overnight-start-prompt.md`
- **D8 LAYER A LOCKED (sector-ETF hedge architecture 답습, XLU variant)**: `<internal>/<private-D8>/LAYER_A_LOCKED.md`
- **A4 ZERO-LLM precedent (A3 critique direct response, Y3 inheritance)**: `<internal>/meta-harness/audits/2026-05-22-A4-*.md`
- B2 launch (Lock 5/6 source): `<internal>/meta-harness/audits/2026-05-17-launch-B2-subsidiary-credit-spillover-llm.md`
- F6 downgrade audit (Lock A/B/C inheritance): `<internal>/meta-harness/audits/2026-05-17-F6-layer-a-downgrade-propagation.md`
- F1 lessons: `<internal>/meta-harness/audits/2026-04-27-fda-adcomm-frozen-postmortem.md`
- S1 / S3 thin-event-study Gate N v2 class precedent: `<internal>/meta-harness/audits/2026-05-05-S1-*` + `2026-05-06-S3-*`
- C1 Day 5 lookahead lock: `<internal>/meta-harness/audits/2026-05-05-C1-cot-producer-cross-section-frozen-two-layer-close.md`
- Gate K/L/M (informed_flow inheritance): `<internal>/meta-harness/audits/2026-05-04-informed-flow-crypto-perp-retraction.md`
- epa USAGE 5-step lesson (lift to NASA FIRMS API): `<internal>/meta-harness/audits/2026-05-11-epa-enforcement-llm-mechanical-kill-postmortem.md`
- A3 critique (zero-LLM origin): `<internal>/meta-harness/audits/2026-05-19-fresh-candidate-inventory-J1-J12.md` Track A append
- J11 launch design (sub-period split precedent): `<internal>/meta-harness/audits/2026-05-22-launch-J11-design.md`
- NASA FIRMS: https://firms.modaps.eosdis.nasa.gov/
- FERC HIFLD: https://hifld-geoplatform.opendata.arcgis.com/
- EIA-861: https://www.eia.gov/electricity/data/eia861/

## 8. Lock numbers (CLAUDE.md propagation registry — §0.5 cross-audit consumer)

| Lock | Value | Source audit |
|---|---|---|
| (IOU, day) tuple n_min | 36,000 | launch §0.5 |
| Per-IOU FIRMS pixel n_min (territory, conf≥80%) | 20 | launch §0.5 (P0-K1 CRITICAL) |
| High-fire-season event n_min per IOU per year | 50 | launch §0.5 (P0-K1 CRITICAL) |
| Per-cell n_min (F1-1 sample-thin relax) | 15 | launch §0.5 (F1-1 relax from 20) |
| Effective cells minimum | 6 | launch §0.5 |
| **NASA FIRMS confidence threshold primary** | 80 | launch §0.5 (P0-K2 trigger) |
| NASA FIRMS confidence threshold relax | 90 | launch §0.5 (P0-K2 escalation) |
| **PG&E leave-one-out residual / full IC ratio min** | 0.50 | launch §0.5 (P1-K6, Phase 1.5 Gate K binding) |
| **PG&E leave-one-out residual IC absolute min** | 0.30 | launch §0.5 (P0-K3 CRITICAL ABANDON) |
| **Gate L shift sweep range (CalFire perimeter)** | 1→7 days | launch §0.5 (P0-K4 CRITICAL + P2-K3) |
| Gate L decay threshold | 0.50 | launch §0.5 (P0-K4 + P2-K3) |
| **ZERO-LLM architecture** | ON | launch §0.5 (A3+A4 critique direct response inheritance) |
| Emergency LLM cap (rare text classification only) | $1 | launch §0.5 |
| Utility universe (IOU primary) | 12 firms | launch §0.5 |
| Utility universe min (P0-K5) | 8 firms | launch §0.5 |
| Sample period | 2015-2025 | launch §0.5 |
| Bonferroni cells primary | 12 | launch §0.5 |
| Bonferroni cells relax (cell-power reduce) | 6 | launch §0.5 |
| Bonferroni-12 critical t | ±2.81 | launch §0.5 |
| Bonferroni-6 critical t | ±2.64 | launch §0.5 |
| Bonferroni-12 PASS min | 3 | launch §0.5 |
| Bonferroni-6 PASS min | 2 | launch §0.5 |
| Net Sharpe binding (XLU-hedged) | 0.35 | launch §0.5 |
| Net Sharpe kill | 0.20 | launch §0.5 |
| Gate M ratio min | 2.0 | launch §0.5 |
| WF fold PASS min (thin-event-study relax) | 3 of 5 | launch §0.5 |
| Sub-period split #1 | 2017-09-30 | launch §0.5 (B2 Lock 5, Tubbs Fire onset) |
| Sub-period split #2 | 2018-12-31 | launch §0.5 (B2 Lock 5, Camp Fire + bankruptcy) |
| LLM cost target | $0 | launch §0.5 (zero-LLM default) |
| LLM cost overflow | $1 | launch §0.5 (emergency-only cap) |
| LT-1 max | 168h | launch §0.5 |
| Heartbeat | 3h | launch §0.5 |
| F6 Lock A dedup-by-default | ON | F6 downgrade audit §9 |
| F6 Lock B unique count cross-check | ON | F6 downgrade audit §9 |
| F6 Lock C self-correction discipline | ON | F6 downgrade audit §9 |
| B2 Lock 5 dedicated Phase 1.5 Gate K | ON | B2 launch §0.5 |
| B2 Lock 6 Phase 1 inflated n trap warning | ON | B2 launch §0.5 |
| S3 Gate N v2 thin-event-study class waiver | ON | S3 launch §0.5 (Y3 direct transfer) |
| F1-1 sample-thin acknowledged Day 1 | n_min 15 | launch §0.5 (universe ~12 IOU relax) |
| Market-neutral L/S via XLU hedge | ON | launch §0.5 (D8 architecture 답습) |

## 9. Governance 비대상 / fence

- OpenRouter API key 본 repo `.env` 명시 금지 (portfolio-coordination 중앙 처리)
- GitHub public push 본 repo 안 직접 수행 금지 (meta-harness governance review 후)
- portfolio-coordination Read-only (Edit/Write 금지, shared_utils import 만)
- meta-harness Read-only (audit / docs / templates 참조만)
- D11 FRY-9C internal regulatory scope creep 금지 (Y3 = climate-utility geospatial)
- S1 SLOOS sector-level scope creep 금지 (Y3 = IOU firm-level)
- B2 parent-subsidiary credit spillover scope creep 금지 (Y3 = wildfire ignition mechanism)
- J11 bank-level CCAR scope creep 금지 (Y3 = utility-level)
- A4 CDS-equity IV scope creep 금지 (Y3 = climate-utility geospatial, distinct domain)
- epa_enforcement_llm regulatory text scope creep 금지 (Y3 = pixel event-based geospatial)
- F2 REIT scope creep 금지 (Y3 = utility sector)
- LLM-as-feature in alpha generation creep 금지 (zero-LLM architecture by design — A3+A4 critique direct response inheritance)
- Smoke-day cross-section creep 금지 (Y3 = ignition pixel, NOT smoke transport)
- Insurance reinsurer pricing model creep 금지 (Y3 = equity-side latency)
- **Anthropic API endpoint access 금지** (WebFetch deny: api.anthropic.com / claude.ai / console.anthropic.com — zero-LLM infrastructure enforcement, A4 precedent direct inheritance)