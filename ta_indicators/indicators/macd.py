#!/usr/bin/env python
# -*- coding: utf-8; py-indent-offset:4 -*-
from __future__ import absolute_import, annotations, division, print_function, unicode_literals

from ta_indicators._typing import Array

from ta_indicators.wrappers import series_in_series_out

from .ema import ema_values


@series_in_series_out
def macd(src: Array, slow: int = 25, fast: int = 13) -> Array:
    """Moving average convergence/divergence: the fast EMA minus the slow EMA.

    Args:
        src: Prices, as a Series or an array.
        slow: Periods of the slow EMA.
        fast: Periods of the fast EMA. The defaults are 25 and 13, not the 26 and 12
            that are common elsewhere.

    Returns:
        The MACD line, a Series on the index of ``src`` for Series input.

    Example:
        >>> import pandas as pd
        >>> from ta_indicators.indicators import macd
        >>> s = pd.Series([1.0, 2.0, 4.0, 3.0, 5.0, 8.0])
        >>> macd(s, slow=4, fast=2).round(4).tolist()
        [0.0, 0.2667, 0.7822, 0.4101, 0.7596, 1.427]
    """

    # ema_values gives arrays, so the result is wrapped once
    ema_fast = ema_values(src, n=fast)
    ema_slow = ema_values(src, n=slow)
    _macd = ema_fast - ema_slow

    return _macd
