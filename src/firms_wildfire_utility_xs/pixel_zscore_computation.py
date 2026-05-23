"""Phase 1 Step 1.2 — per (IOU, day) FIRMS pixel z-score.

CLAUDE.md s4 task 1.2:
  per (IOU, day) FIRMS pixel count z-score (rolling 252-day baseline)
  Outlier handling (top-1% winsorize)

Design choices:
- For each ticker independently, compute a rolling 252-day baseline of pixel
  counts. NYSE has ~252 trading days/year - the FIRMS panel has 365 calendar
  days/year, so 252 calendar days is roughly 8 months of context.
- Pixel counts are heavily right-skewed (most days 0; fire-event days 10-1000+).
  We use Poisson-friendly standardization: z = (log1p(n) - mean_log1p) / std_log1p
  over the rolling window. This is what's standard in cross-section fire-event
  studies (smoke-stocks 2025 FRL approach inheritance).
- Winsorize top 1% AFTER z-score (not before), to preserve event distribution
  but clip extreme outliers.
- Days where the IOU has NO observation (no panel coverage) get z=NaN, not 0.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

ROLLING_WINDOW_DAYS = 252  # ~8 months calendar
WINSORIZE_TOP_PERCENT = 0.01
MIN_PERIODS_FOR_ZSCORE = 60  # require ~2 months of baseline before producing z


def _per_ticker_zscore(group: pd.DataFrame) -> pd.DataFrame:
    """Compute rolling log-Poisson z for one ticker's daily series.

    Assumes `group` is sorted by acq_date ascending, with columns ticker,
    acq_date, n_pixels_hc80.
    """
    g = group.copy()
    g["acq_date"] = pd.to_datetime(g["acq_date"])
    log1p_n = np.log1p(g["n_pixels_hc80"].astype(float))
    rolling = log1p_n.rolling(window=ROLLING_WINDOW_DAYS, min_periods=MIN_PERIODS_FOR_ZSCORE)
    mu = rolling.mean()
    sigma = rolling.std(ddof=0)
    # avoid div-by-zero (constant series in baseline window)
    sigma_safe = sigma.where(sigma > 1e-12)
    g["pixel_zscore_raw"] = (log1p_n - mu) / sigma_safe
    return g


def compute_per_iou_zscore(
    iou_day_panel: pd.DataFrame,
    full_date_index: pd.DatetimeIndex | None = None,
) -> pd.DataFrame:
    """Compute per (ticker, acq_date) rolling z-score.

    Parameters
    ----------
    iou_day_panel: long-format DataFrame from `full_overlay.aggregate_per_iou_per_day`
        (columns: ticker, acq_date, n_pixels_hc80). Days where an IOU has 0
        pixels are NOT represented; we infer them by reindexing.
    full_date_index: optional explicit date index covering the full sample
        window. If None, derived from the panel's [min, max] daily range.

    Returns
    -------
    DataFrame with columns: ticker, acq_date, n_pixels_hc80, pixel_zscore,
    where pixel_zscore is winsorized at WINSORIZE_TOP_PERCENT (two-sided).
    """
    if iou_day_panel.empty:
        return pd.DataFrame(columns=["ticker", "acq_date", "n_pixels_hc80", "pixel_zscore"])

    df = iou_day_panel.copy()
    df["acq_date"] = pd.to_datetime(df["acq_date"])

    if full_date_index is None:
        start = df["acq_date"].min()
        end = df["acq_date"].max()
        full_date_index = pd.date_range(start=start, end=end, freq="D")

    # Reindex per-ticker so zero-pixel days are represented as 0.
    parts = []
    for ticker, sub in df.groupby("ticker"):
        sub_daily = (
            sub.set_index("acq_date")["n_pixels_hc80"]
            .reindex(full_date_index, fill_value=0)
            .rename_axis("acq_date")
            .reset_index()
        )
        sub_daily["ticker"] = ticker
        sub_daily = _per_ticker_zscore(sub_daily.rename(columns={"n_pixels_hc80": "n_pixels_hc80"}))
        parts.append(sub_daily)

    out = pd.concat(parts, ignore_index=True)

    # Two-sided winsorize on the raw z-score
    z = out["pixel_zscore_raw"]
    valid = z.dropna()
    if not valid.empty:
        lo = valid.quantile(WINSORIZE_TOP_PERCENT)
        hi = valid.quantile(1 - WINSORIZE_TOP_PERCENT)
        out["pixel_zscore"] = z.clip(lower=lo, upper=hi)
    else:
        out["pixel_zscore"] = np.nan

    out = out.sort_values(["ticker", "acq_date"]).reset_index(drop=True)
    return out[["ticker", "acq_date", "n_pixels_hc80", "pixel_zscore_raw", "pixel_zscore"]]


def cross_section_decile(
    zscore_panel: pd.DataFrame,
    n_deciles: int = 10,
) -> pd.DataFrame:
    """Cross-section decile sort by pixel_zscore per day.

    Top decile (10 = highest pixel_zscore, more fire) -> short candidate.
    Bottom decile (1) -> long candidate.
    """
    if zscore_panel.empty:
        return zscore_panel.copy()
    df = zscore_panel.dropna(subset=["pixel_zscore"]).copy()
    df["decile"] = df.groupby("acq_date")["pixel_zscore"].transform(
        lambda s: pd.qcut(s.rank(method="first"), q=min(n_deciles, len(s)), labels=False, duplicates="drop") + 1
    )
    return df
