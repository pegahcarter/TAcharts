#!/usr/bin/env python
# -*- coding: utf-8; py-indent-offset:4 -*-
from __future__ import absolute_import, annotations, division, print_function, unicode_literals

from TAcharts._typing import Array

from TAcharts.wrappers import series_in_series_out

from .ema import ema_values


@series_in_series_out
def macd(src: Array, slow: int = 25, fast: int = 13) -> Array:
    """ Returns the "moving average convergence/divergence" (MACD) """

    # ema_values gives arrays, so the result is wrapped once
    ema_fast = ema_values(src, n=fast)
    ema_slow = ema_values(src, n=slow)
    _macd = ema_fast - ema_slow

    return _macd
