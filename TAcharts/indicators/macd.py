#!/usr/bin/env python
# -*- coding: utf-8; py-indent-offset:4 -*-
from __future__ import absolute_import, division, print_function, unicode_literals

from .ema import ema


def macd(src, slow=25, fast=13):
    """ Returns the "moving average convergence/divergence" (MACD) """

    ema_fast = ema(src, n=fast)
    ema_slow = ema(src, n=slow)
    _macd = ema_fast - ema_slow

    return _macd
