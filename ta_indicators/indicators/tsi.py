#!/usr/bin/env python
# -*- coding: utf-8; py-indent-offset:4 -*-
from __future__ import absolute_import, annotations, division, print_function, unicode_literals

from ta_indicators._typing import Array

from ta_indicators.wrappers import args_to_dtype, series_in_series_out

from .roc import roc
from .double_smooth import double_smooth

import pandas as pd


@series_in_series_out
@args_to_dtype(pd.Series)
def tsi(src: Array, slow: int = 25, fast: int = 13) -> Array:
    """True strength index: double-smoothed momentum over double-smoothed absolute
    momentum, times 100.

    Momentum is the one-period rate of change. Each of the two series is smoothed
    with an EMA of ``slow`` periods and then of ``fast`` periods.

    Args:
        src: Prices, as a Series or an array.
        slow: Periods of the first EMA.
        fast: Periods of the second EMA.

    Returns:
        The index from -100 to 100, a Series on the index of ``src`` for Series
        input. The first value is ``NaN``, because both smoothed series start at 0.

    Example:
        >>> import pandas as pd
        >>> from ta_indicators.indicators import tsi
        >>> s = pd.Series([1.0, 2.0, 4.0, 3.0, 5.0, 8.0])
        >>> tsi(s, slow=3, fast=2).round(2).tolist()
        [nan, 100.0, 100.0, 68.97, 75.54, 84.93]
    """

    _roc = roc(src, n=1)

    roc_double_smooth = double_smooth(_roc, slow=slow, fast=fast)
    roc_double_smooth_abs = double_smooth(abs(_roc), slow=slow, fast=fast)

    _tsi = (roc_double_smooth / roc_double_smooth_abs) * 100

    return _tsi
