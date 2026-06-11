# firms_wildfire_utility_xs

QR Scout alpha-research repo — **Climate Utility pod 신설 17번째 portfolio pod 1st instance + Climate/ESG pod 1st LOCKED 공석 fill 시도** (Y3, ZERO-LLM A3+A4 inheritance, ADIA Lab Climate RFP 2025 직접 fit).

**Hypothesis**: NASA FIRMS (Fire Information for Resource Management System) MODIS + VIIRS free real-time active-fire detection (3-hour lag, confidence≥80% filter) + FERC utility service territory shapefile (HIFLD + EIA-861) free GIS overlay → "fire-ignition-pixel-count-in-IOU-territory" z-score → 8-12 IOU (PCG/EIX/SRE/AEP/NEE/D/SO/XEL/AEE/DUK/DTE/PPL) post-detection cross-section equity drift T+1~T+90 PEAD analogue L/S + XLU systemic utility hedge.

**Status**: **FROZEN_TWO_LAYER (2026-05-23)** — Climate Utility pod 1st instance frozen NOT locked. 9th portfolio frozen-two-layer instance. 8 mechanical kill fires (P0-K3 + Phase 1.5 Gate K composite + P2-K1 + P2-K3 + P2-K4 + P2-K6). Mechanism PARTIAL pass (3/9 cells Bonferroni-12), tradability comprehensive FAIL. Zero-LLM design held ($0 cumulative). Lookahead lock invariance preserved (commit 5de2224 PRE-results). See [FROZEN_TWO_LAYER.md](FROZEN_TWO_LAYER.md) + [audits/2026-05-23-Y3-phase2-eod-frozen-close.md](audits/2026-05-23-Y3-phase2-eod-frozen-close.md) + meta-harness audit `2026-05-23-Y3-frozen-two-layer-close-processing.md`.

**Pod**: Climate Utility (NEW, 17번째 portfolio pod 1st instance) — distinct from epa_enforcement_llm frozen (regulatory text) + F2 REIT frozen + S1/S3 sloos sector-level. **Climate/ESG pod 1st LOCKED 공석 fill 시도** (epa_enforcement frozen 후 empty).

**ZERO-LLM architecture (A3+A4 inheritance)**: portfolio 2nd zero-LLM instance (A4 cds_equity_bondflow_iv 가 1st, killed 2026-05-23 단 architecture lesson 계승). Vendor model deprecation 회피. WebFetch deny `api.anthropic.com` + `claude.ai` + `console.anthropic.com` 인프라 enforcement.

**CRITICAL Day 1-2 stop triggers**:
- **P0-K1 (Day 1)**: confidence≥80% pixels in IOU territory n < 20 per IOU 2015-2025 → 2-IOU collapse (CA dominant + non-CA) OR ABANDON
- **P0-K2 (Day 1)**: FIRMS false-positive rate (산업/agri burn) > 50% → confidence threshold raise to 90%
- **P0-K3 (Day 1)**: **PG&E leave-one-out R² test** — PG&E drop, residual signal IC < 0.30 → over-fit to single firm ABANDON
- **P0-K4 (Day 2)**: **Gate L CalFire perimeter T+1~T+7 official lag shift sweep 1→7 days** — signal decay > 50% → narrow novel residual disappear, sub-class framing "real-time vs official disclosure lag exploitation" core mechanism

**Bayesian prior** (launch-time):
- LAYER A LOCKED ✅: 30-40% HIGHEST (cleanest LOW scoop + ADIA Lab Climate RFP fit + zero-LLM + free data + Climate/ESG pod 공석 fill incentive)
- frozen-two-layer: 30-40% ← **realized outcome (matches middle prediction)**
- ABANDONED-pre-Phase0: 10-15%

**Realized outcome explanation**: Layer A mechanism narrow PASS (3/9 Bonferroni-12 cells in pre-registered direction at CA-major peak h={63,90}) but co-resident with OPPOSITE-direction cells (CA-major off h={63,90} with t=-5.8 to -6.0). Phase 1.5 Gate K B2 Lock 5 sign-reversal at h={21,63,90} + B2 Lock 6 inflated-n trap at h={5,21}. Layer D P2-K1 hard kill (best net Sharpe +0.022 vs floor 0.35). Gate L shift_7/shift_1 ratio = -22.6 (signal news-day-only, lag-exploitation narrow novel FALSIFIED). Walk-forward 2/5 folds positive (signal lives only in 2018 PG&E catastrophic year). 3 sub-modes registered: single-firm-dominance + lag-exploitation-disappear + regime-dependent-narrow-window.

**Sample**: 8-12 IOU × ~3000 daily ≈ 36k panel obs; high-fire-season events ~50/yr per IOU. F1-1 acknowledged-relax n_min ≥ 15 (universe inherent thin).

**Day 1 OBLIGATORY FIRST TASK** (5 sub-tasks): NASA FIRMS API ToS verify + FERC service territory GIS download + PG&E territory pilot overlay + per-IOU n_min projection + pair sufficiency.

**3-lesson 통합**:
- **A3+A4 inheritance**: ZERO-LLM architecture (vendor fragility 회피 + instrument-dependence risk 회피)
- D8 LAYER A LOCKED architecture: structured primary + market-neutral L/S
- B1 Lock D-H 변형 + B2 Lock 5-6 (Phase 1.5 dedicated Gate K 3 sub-period pre-PG&E / Tubbs+Camp / post-bankruptcy+2025)
- S3 Gate N v2 thin-event-study class waiver direct transfer
- **Gate L mandatory** (CalFire perimeter 1→7 day shift sweep)
- F1-1 acknowledged-relax n_min 20 → 15
- F2 settings.json json-fence + F6 §9 Lock A/B/C + Day 5 lookahead lock

Governance (§4.7):
- `.env` OPENROUTER_API_KEY 명시 금지
- `.claude/settings.json` Bash(gh*) + git push* + WebFetch(anthropic|claude.ai|console.anthropic.com) deny
- public push 시 사용자 meta-harness 복귀 + governance review

**Citation correction**: 사용자 brief 의 Wagner-Liu 2024 인용 uncorroborated (sub-agent #1 못 찾음). DROP. Replace with Brookings 2023 physical risk regional + Brattle 2025 Wildfire Financial Risks for Utilities (whitepaper) + Smoke-stocks 2025 Fin Letters (smoke ≠ ignition, complementary).

Reference: <internal>/meta-harness/audits/2026-05-23-Y3-*
See CLAUDE.md.
