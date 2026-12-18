#!/usr/bin/env python
# -*- coding: utf-8; py-indent-offset:4 -*-
from __future__ import absolute_import, annotations, division, print_function, unicode_literals

from ta_indicators._typing import Array

from ta_indicators.wrappers import series_in_series_out

from .ema import ema_values


@series_in_series_out
def double_smooth(src: Array, slow: int = 25, fast: int = 13) -> Array:
    """An EMA of ``slow`` periods, smoothed again by an EMA of ``fast`` periods.

    Args:
        src: Prices, as a Series or an array.
        slow: Periods of the first EMA.
        fast: Periods of the second EMA.

    Returns:
        The double-smoothed values, a Series on the index of ``src`` for Series
        input. See ``ema`` for how ``NaN`` is handled.

    Example:
        >>> import pandas as pd
        >>> from ta_indicators.indicators import double_smooth
        >>> s = pd.Series([1.0, 2.0, 4.0, 3.0, 5.0, 8.0])
        >>> double_smooth(s, slow=3, fast=2).round(4).tolist()
        [1.0, 1.3333, 2.2778, 2.6759, 3.517, 5.1515]
    """

    first_smooth = ema_values(src, n=slow)
    _double_smooth = ema_values(first_smooth, n=fast)

    return _double_smooth  # type: ignore[return-value]
