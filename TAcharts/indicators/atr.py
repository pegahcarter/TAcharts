#!/usr/bin/env python
# -*- coding: utf-8; py-indent-offset:4 -*-
from __future__ import absolute_import, annotations, division, print_function, unicode_literals

from TAcharts._typing import Array

from TAcharts.wrappers import pd_series_to_np_array

from .sma import sma

import numpy as np


@pd_series_to_np_array
def atr(high: Array, low: Array, close: Array, n: int = 14) -> Array:
    """ Returns the average true range from candlestick data """

    # The first candle has no previous close; using its own close makes its
    # true range high - low
    prev_close = np.insert(close[:-1], 0, close[0])
    # True range is largest of the following:
    #   a. Current high - current low
    #   b. Absolute value of current high - previous close
    #   c. Absolute value of current low - previous close
    true_range = np.maximum.reduce(
        [high - low, np.abs(high - prev_close), np.abs(low - prev_close)]
    )

    _atr = sma(true_range, n)

    return _atr
