#!/usr/bin/env python
# -*- coding: utf-8; py-indent-offset:4 -*-
from __future__ import absolute_import, annotations, division, print_function, unicode_literals

from TAcharts.wrappers import args_to_dtype

import pandas as pd


def group_candles(df: pd.DataFrame, n: int = 4) -> pd.DataFrame:
    """ Combine candles so instead of needing one dataset for each time interval,
        you can form time intervals using more precise data.

    Example: You have 15-min candlestick data but want to test a strategy based
        on 1-hour candlestick data  (n=4).

    Each group is n consecutive candles. Trailing candles that do not fill a group are dropped.
    """

    columns = ["date", "open", "high", "low", "close", "volume"]

    try:
        candles = df[columns].values
        results = []
        for i in range(0, len(df) - n + 1, n):
            results.append(
                [
                    candles[i, 0],  # date
                    candles[i, 1],  # open
                    candles[i : i + n, 2].max(),  # high
                    candles[i : i + n, 3].min(),  # low
                    candles[i + n - 1, 4],  # close
                    candles[i : i + n, 5].sum(),  # volume
                ]
            )
        return pd.DataFrame(results, columns=columns)

    # File does not contain all columns needed to group candles
    except KeyError as e:
        raise KeyError(
            f'Column headers not compatable.  You need to have at least \
                        a "date", "open", "high", "low", "close", and "volume" column'
        )
