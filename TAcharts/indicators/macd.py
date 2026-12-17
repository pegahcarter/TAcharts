#!/usr/bin/env python
# -*- coding: utf-8; py-indent-offset:4 -*-
from __future__ import absolute_import, division, print_function, unicode_literals

from TAcharts.wrappers import series_in_series_out

from .ema import ema


@series_in_series_out
def macd(src, slow=25, fast=13):
    """ Returns the "moving average convergence/divergence" (MACD) """

    # The undecorated ema gives arrays, so the result is wrapped once
    ema_fast = ema.__wrapped__(src, n=fast)
    ema_slow = ema.__wrapped__(src, n=slow)
    _macd = ema_fast - ema_slow

    return _macd
