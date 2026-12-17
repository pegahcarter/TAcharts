# File to create a quick, easy DataFrame using BTC's hourly 2019 prices
from __future__ import annotations

from typing import Optional

import pandas as pd

from .ohlcv import load_ohlcv


def demo_df(url: Optional[str] = None) -> pd.DataFrame:
    """Return BTC's 1-hour OHLCV data from 2019, or the CSV at ``url``.

    Args:
        url: A path or URL of a CSV to read instead. ``None`` gives the bundled data,
            downloaded on first use (see ``load_ohlcv``).

    Returns:
        The candles as a DataFrame.
    """

    if url is None:
        return load_ohlcv("btc")
    return pd.read_csv(url)
