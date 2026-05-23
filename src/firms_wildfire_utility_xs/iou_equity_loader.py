"""12 IOU + XLU equity loader via yfinance (Stooq fallback if needed).

CLAUDE.md s1.10 + s2 locks: 12 IOU equity universe (PCG/EIX/SRE/AEP/NEE/D/SO/
XEL/AEE/DUK/DTE/PPL) + XLU systemic utility ETF hedge. Sample 2015-2025.

Output: data/cache/iou_equity.parquet (long format with columns ticker, date,
adj_close, log_return). data/cache/xlu_hedge.parquet identical schema for XLU.
"""

from __future__ import annotations

from pathlib import Path
from typing import Iterable

import numpy as np
import pandas as pd
import yfinance as yf

from .iou_universe_builder import IOU_UNIVERSE

HEDGE_TICKER = "XLU"
DEFAULT_START = "2015-01-01"
DEFAULT_END = "2025-12-31"


def _long_format(wide_close: pd.DataFrame) -> pd.DataFrame:
    """Convert wide ticker x date adj-close DataFrame to long format.

    Computes log_return = ln(adj_close_t / adj_close_{t-1}).
    """
    long_df = (
        wide_close.stack(future_stack=True)
        .rename("adj_close")
        .reset_index()
        .rename(columns={"Ticker": "ticker", "Date": "date"})
    )
    long_df = long_df.sort_values(["ticker", "date"]).reset_index(drop=True)
    long_df["log_return"] = (
        long_df.groupby("ticker")["adj_close"].transform(lambda s: np.log(s / s.shift(1)))
    )
    long_df = long_df.dropna(subset=["adj_close"]).reset_index(drop=True)
    return long_df


def download_equity(
    tickers: Iterable[str],
    start: str = DEFAULT_START,
    end: str = DEFAULT_END,
) -> pd.DataFrame:
    """Bulk yfinance download. Returns long-format (ticker, date, adj_close, log_return).

    Uses auto_adjust=True so the resulting close is split- and dividend-adjusted.
    """
    tickers = list(tickers)
    df = yf.download(
        tickers, start=start, end=end, progress=False, auto_adjust=True, group_by="ticker"
    )
    if df.empty:
        raise RuntimeError(f"yfinance returned empty for tickers={tickers}")

    # Extract the per-ticker Close column. yfinance returns a 2-level MultiIndex
    # when multiple tickers are requested: level 0 = ticker, level 1 = field.
    if isinstance(df.columns, pd.MultiIndex):
        closes = df.xs("Close", axis=1, level=1)
    else:
        closes = df[["Close"]].rename(columns={"Close": tickers[0]})
    closes.columns.name = "Ticker"
    return _long_format(closes)


def build_iou_equity_panel(
    cache_dir: Path,
    start: str = DEFAULT_START,
    end: str = DEFAULT_END,
) -> dict:
    """Day 1 deliverable: 12 IOU + XLU panel saved to parquet.

    Returns a summary dict for the EOD audit.
    """
    cache_dir.mkdir(parents=True, exist_ok=True)
    iou_tickers = [f.ticker for f in IOU_UNIVERSE]
    all_tickers = [*iou_tickers, HEDGE_TICKER]
    long_df = download_equity(all_tickers, start=start, end=end)

    iou_long = long_df.loc[long_df["ticker"].isin(iou_tickers)].reset_index(drop=True)
    xlu_long = long_df.loc[long_df["ticker"] == HEDGE_TICKER].reset_index(drop=True)

    iou_path = cache_dir / "iou_equity.parquet"
    xlu_path = cache_dir / "xlu_hedge.parquet"
    iou_long.to_parquet(iou_path, index=False)
    xlu_long.to_parquet(xlu_path, index=False)

    per_ticker_obs = (
        iou_long.groupby("ticker")["date"].count().to_dict()
    )
    return {
        "iou_count": len(iou_tickers),
        "iou_rows_total": int(len(iou_long)),
        "xlu_rows": int(len(xlu_long)),
        "per_ticker_obs": {tk: int(n) for tk, n in per_ticker_obs.items()},
        "min_per_ticker_obs": int(min(per_ticker_obs.values())) if per_ticker_obs else 0,
        "max_per_ticker_obs": int(max(per_ticker_obs.values())) if per_ticker_obs else 0,
        "iou_path": str(iou_path),
        "xlu_path": str(xlu_path),
        "sample_window": f"{start}..{end}",
    }
