#!/usr/bin/env python
# -*- coding: utf-8; py-indent-offset:4 -*-
from __future__ import absolute_import, annotations, division, print_function, unicode_literals

from ta_indicators.wrappers import args_to_dtype, series_in_series_out

from .rolling import rolling

import pandas as pd


@series_in_series_out
@args_to_dtype(pd.DataFrame)
def cmf(df: pd.DataFrame, n: int = 2) -> pd.Series:
    """Chaikin Money Flow: money flow volume over ``n`` candles as a share of volume.

    Each candle's money flow volume is ``(2 * close - high - low) / (high - low +
    1e-9) * volume``, where the constant keeps a candle with no range from dividing by
    zero. The result is its sum over ``n`` candles divided by the sum of volume over
    the same candles.

    Args:
        df: OHLCV candles with ``high``, ``low``, ``close`` and ``volume`` columns.
        n: Number of candles summed.

    Returns:
        A Series on the index of ``df``. The first ``n - 1`` values are 0.

    Raises:
        LookupError: ``df`` lacks one of the four columns.

    Example:
        >>> import pandas as pd
        >>> from ta_indicators.indicators import cmf
        >>> df = pd.DataFrame({
        ...     "high": [2.0, 3.0, 5.0, 4.0], "low": [0.0, 1.0, 3.0, 2.0],
        ...     "close": [1.8, 2.2, 4.8, 2.0], "volume": [1.0, 2.0, 3.0, 4.0]})
        >>> cmf(df, n=2).round(4).tolist()
        [0.0, 0.4, 0.56, -0.2286]
    """

    # Ensure we have all columns
    for col in ["high", "low", "close", "volume"]:
        if col not in df.columns:
            raise LookupError("Missing columns.  Make sure you have a 'high', 'low', 'close', and 'volume' column in your DataFrame.")

    high = df["high"].to_numpy()
    low = df["low"].to_numpy()
    close = df["close"].to_numpy()
    volume = df["volume"].to_numpy()

    avg = (2 * close - high - low) / (high - low + 0.000000001) * volume

    avg_roll = rolling(avg, fn="sum", n=n)
    vol_roll = rolling(volume, fn="sum", n=n)

    _chaikin_money_flow = avg_roll / vol_roll
    _chaikin_money_flow[: n - 1] = 0

    return _chaikin_money_flow
