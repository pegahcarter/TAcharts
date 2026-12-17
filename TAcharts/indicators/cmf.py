#!/usr/bin/env python
# -*- coding: utf-8; py-indent-offset:4 -*-
from __future__ import absolute_import, annotations, division, print_function, unicode_literals

from TAcharts.wrappers import args_to_dtype, series_in_series_out

from .rolling import rolling

import pandas as pd


@series_in_series_out
@args_to_dtype(pd.DataFrame)
def cmf(df: pd.DataFrame, n: int = 2) -> pd.Series:
    """ Returns the Chaikin Money Flow of a OHLCV dataframe"""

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
