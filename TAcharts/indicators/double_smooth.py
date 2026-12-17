#!/usr/bin/env python
# -*- coding: utf-8; py-indent-offset:4 -*-
from __future__ import absolute_import, annotations, division, print_function, unicode_literals

from TAcharts._typing import Array

from TAcharts.wrappers import series_in_series_out

from .ema import ema_values


@series_in_series_out
def double_smooth(src: Array, slow: int = 25, fast: int = 13) -> Array:
    """ Returns the smoothed value of two EMAs """

    first_smooth = ema_values(src, n=slow)
    _double_smooth = ema_values(first_smooth, n=fast)

    return _double_smooth  # type: ignore[return-value]
