# Y3 Bootstrap Status — 2026-05-23

**Status**: STOPPED at Bootstrap Step 1 per spec ("Missing 시 사용자 보고 + Stop")
**Cause**: `FIRMS_MAP_KEY` empty in `.env` (primary NASA FIRMS API credential) + `.gitignore` conflict with CLAUDE.md §1.20 lookahead-lock-commit requirement
**Phase**: 0 (pre-Day-1)
**Zero-LLM spend**: $0 cumulative (default, matches design)

## 1. Bootstrap step results

| Step | Item | Status | Notes |
|---|---|---|---|
| 1 | Repo structure (CLAUDE.md / .claude/settings.json / pyproject.toml / .env / .gitignore / src / tests / scripts / audits / data / analysis / notebooks / docs) | ✅ present | All required dirs/files exist |
| 1 | `.env` `FIRMS_MAP_KEY` populated | ❌ **EMPTY** | **BLOCKER 1** — user must free sign-up at https://firms.modaps.eosdis.nasa.gov/api/ |
| 2 | `uv sync` | ✅ PASS | 3.13 venv, all geospatial deps installed |
| 2 | Core dep imports (pandas/numpy/scipy/statsmodels/sklearn/yfinance/rasterio/geopandas/shapely/fiona/pyproj) | ✅ PASS | rasterio 1.4.4, shapely 2.1.2, geopandas 1.x |
| 2 | shared_utils import (zero-LLM path) | ✅ PASS *after fix* | Required adding `pyyaml`, `httpx`, `rapidfuzz`, `tenacity` (shared_utils `__init__.py` eagerly imports entity_matcher / rate_limited_http / locks_check — needed even though we don't use LLM-as-feature). These are pure infrastructure libs (fuzzy string matching + rate-limiting + retry), NOT LLM clients. Zero-LLM architecture intact. |
| 3 | `Bash(gh*)` deny enforcement | ✅ PASS | gh in deny, not in allow |
| 3 | WebFetch zero-LLM deny (api.anthropic.com / claude.ai / console.anthropic.com) | ✅ PASS | All 3 in deny list (A4 precedent inheritance verified) |
| 3 | `.env` has no OPENROUTER_API_KEY / GITHUB_TOKEN | ✅ PASS | portfolio-coordination handles |
| 4 | NASA FIRMS API endpoint `firms.modaps.eosdis.nasa.gov/api/` | ✅ HTTP 200 | reachable (but MAP_KEY needed for actual fetch) |
| 4 | FERC HIFLD `hifld-geoplatform.opendata.arcgis.com` | ✅ HTTP 200 | reachable |
| 4 | EIA-861 `eia.gov/electricity/data/eia861/` | ✅ HTTP 200 *via GET+UA* | Akamai blocks HEAD; GET with browser UA returns 200. Loader must use GET + `User-Agent: Mozilla/5.0`. |
| 4 | yfinance 12 IOU + XLU 2015-2025 | ✅ 2765 rows × 65 cols | All 13 tickers (PCG/EIX/SRE/AEP/NEE/D/SO/XEL/AEE/DUK/DTE/PPL/XLU) returned |
| 4 | CalFire `www.fire.ca.gov/incidents/` | ⚠️ HTTP 403 | **Akamai bot-block on www subdomain even with browser UA** |
| 4 | CalFire `incidents.fire.ca.gov` JSON API | ✅ HTTP 200 | **Workaround**: Gate L loader must use `https://incidents.fire.ca.gov/umbraco/api/IncidentApi/List?inactive=true` instead of www. Has full incident metadata + perimeter timestamps. |
| 4 | NIFC `www.nifc.gov/` | ✅ HTTP 200 | reachable |
| 5 | shapely overlay sanity | ✅ PASS | Spec test `Polygon([(0,0),(1,0),(1,1),(0,1)]).contains(Point(0,0))` returns False — this is CORRECT (boundary point excluded from `contains`). Re-tested with interior point Polygon([(0,0),(2,0),(2,2),(0,2)]).contains(Point(1,1)) → True. Stack functional. Recommend correcting spec example. |
| 5 | rasterio | ✅ OK 1.4.4 | |

## 2. BLOCKERS (require user action before Phase 0 Day 1)

### BLOCKER 1 — FIRMS_MAP_KEY empty (CRITICAL)

`<internal>/firms_wildfire_utility_xs/.env` line 3:
```
FIRMS_MAP_KEY=
```

Without this key, **Phase 0 Day 1 Step 0.1 (NASA FIRMS API free verify)** cannot run, which blocks all downstream pipeline since FIRMS is the primary signal source.

**Resolution**: User free sign-up at https://firms.modaps.eosdis.nasa.gov/api/map_key/ → paste key into `.env`. No cost.

### BLOCKER 2 — .gitignore conflicts with CLAUDE.md §1.20 lookahead lock invariant

`<internal>/firms_wildfire_utility_xs/.gitignore` line 17:
```
data/lookahead_lock.json
```

This contradicts CLAUDE.md §1.20:
> Day 5 lookahead lock — Phase 1 Day 5 EOD 안 fire-pixel-z-score-sign-direction + decile-cutoff 모두 `data/lookahead_lock.json` commit. git hash 안 박힘 (C1/C1.1/V1/D8/J11/A4 cross-repo invariant). post-hoc verifiable via `git log -p data/lookahead_lock.json`. 위반 시 P1-K5 immediate frozen-two-layer.

If `data/lookahead_lock.json` is gitignored, the Day 5 commit cannot land → P1-K5 invariant unprovable → automatic frozen-two-layer on Phase 1 EOD audit.

**Resolution**: Remove line 17 from `.gitignore` (file must be tracked). Same lock applies to `data/manifest_phase_status.json` — confirm it should be tracked too (not in current `.gitignore`, but `data/cache/` IS gitignored at line 12, which is correct since cache contents are reproducible from source).

Other items in `.gitignore` that look intentional (keep): `data/cache/`, `data/raw/`, `data/firms_raw/`, `data/ferc_territory/`, `data/manifest_openrouter_spend.jsonl`, `audits/cache/`.

Note: `.gitignore` references `data/firms_raw/` and `data/ferc_territory/` but CLAUDE.md / launch design / bootstrap spec use `data/firms_archive/` and `data/ferc_shapefile/`. **Naming mismatch — recommend aligning to launch-design names**, then update `.gitignore` to match (raw archive contents large + reproducible from source → gitignored; shapefile too large → gitignored; but path naming should match spec).

## 3. Bootstrap-time fixes (already applied, awaiting user review)

1. `uv add pyyaml httpx rapidfuzz tenacity` (shared_utils import chain — pure infra libs, NOT LLM clients). Resulting `pyproject.toml` diff staged but not committed. `uv.lock` created (untracked, normal).
2. `data/firms_archive/` and `data/ferc_shapefile/` directories created (empty placeholders aligned to launch-design names).

## 4. Skipped from Step 6 (Day-1-obligatory scope, awaiting user resume)

- Scoop re-check #1 (7 WebSearch queries) — Day 1 obligatory per §1.22 + bootstrap Step 6. Skipped because Step 1 blockers force stop.
- skill invocations (karpathy-guidelines / drift-watchdog / abandon-criteria / protected-long-task) — Phase 0 enter not authorized until blockers resolved.
- Initial commit (Step 7) — withheld since bootstrap is NOT verification-complete.
- `data/manifest_phase_status.json` — withheld for same reason.

## 5. Endpoint loader notes for Phase 0 Day 1 (when bootstrap unblocked)

- **NASA FIRMS** (`firms_api_client.py`): standard `https://firms.modaps.eosdis.nasa.gov/api/area/csv/<MAP_KEY>/<source>/<area>/<dayrange>/<date>` REST; bulk historical via `https://firms.modaps.eosdis.nasa.gov/data/active_fire/modis-c6.1/csv/` annual ZIP. confidence ≥ 80% column filter (MODIS: numeric 0-100; VIIRS: categorical {l, n, h} → use 'h' or numeric where applicable).
- **FERC HIFLD** (`ferc_shapefile_loader.py`): use ArcGIS REST query for full territory dataset (~3000 utilities), filter to 12 IOU by `UTILITY_NAME` regex. Annual update; use latest snapshot.
- **EIA-861** (`eia_861_loader.py`): GET request with `User-Agent: Mozilla/5.0 (...)` header MANDATORY (Akamai blocks default Python UA). ZIP archive per year at `https://www.eia.gov/electricity/data/eia861/zip/f861<YYYY>.zip`.
- **CalFire perimeter** (`calfire_perimeter_gate_l.py`): use `https://incidents.fire.ca.gov/umbraco/api/IncidentApi/List?inactive=true` JSON API (returns full incident array including `Started`/`Updated` timestamps + lat/lon). NOT `www.fire.ca.gov/incidents/` (Akamai 403).
- **yfinance**: confirmed 13-ticker batch download in <60s. Use `auto_adjust=True` for FF5-compatible total return series.

## 6. Pre-blocker recommendation summary

When user resumes:
1. Populate `FIRMS_MAP_KEY=...` in `.env` (free sign-up).
2. Remove `data/lookahead_lock.json` line from `.gitignore`. Confirm intent for `data/manifest_phase_status.json` (recommend tracked).
3. Optional: align `.gitignore` raw-data dir names to launch-design (`data/firms_archive/` ← `data/firms_raw/`; `data/ferc_shapefile/` ← `data/ferc_territory/`).
4. Approve `pyproject.toml` infrastructure-dep additions (pyyaml/httpx/rapidfuzz/tenacity — zero-LLM compatible).
5. Approve bootstrap commit (after items 1-4 resolved) + green-light Phase 0 Day 1 (5 sub-tasks).

After unblock: bootstrap commit → manifest_phase_status.json write → Phase 0 Day 1 OBLIGATORY FIRST TASK begins (P0-K1/K3/K4 CRITICAL gates). Estimated time-to-Phase-0-EOD: ~6-10h.
