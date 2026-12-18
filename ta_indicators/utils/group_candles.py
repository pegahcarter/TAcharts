#!/usr/bin/env python
# -*- coding: utf-8; py-indent-offset:4 -*-
from __future__ import absolute_import, annotations, division, print_function, unicode_literals

from ta_indicators.wrappers import args_to_dtype

import pandas as pd


def group_candles(df: pd.DataFrame, n: int = 4) -> pd.DataFrame:
    """Combine every ``n`` candles into one, so one dataset serves several time frames.

    For example, 15-minute candles give 1-hour candles with ``n=4``. Each group is
    ``n`` consecutive candles, and trailing candles that do not fill a group are dropped.

    Args:
        df: Candles with ``date``, ``open``, ``high``, ``low``, ``close`` and
            ``volume`` columns.
        n: Candles per group.

    Returns:
        A DataFrame with one row per group: the first candle's date and open, the
        highest high, the lowest low, the last candle's close and the summed volume.

    Raises:
        KeyError: ``df`` lacks one of the six columns.

    Example:
        >>> import pandas as pd
        >>> from ta_indicators.utils import group_candles
        >>> df = pd.DataFrame({
        ...     "date": ["a", "b", "c", "d"], "open": [1, 2, 3, 4], "high": [2, 3, 4, 5],
        ...     "low": [0, 1, 2, 3], "close": [2, 3, 4, 5], "volume": [1, 1, 1, 1]})
        >>> group_candles(df, n=2)["close"].tolist()
        [3, 5]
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
