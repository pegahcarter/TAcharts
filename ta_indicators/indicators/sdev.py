#!/usr/bin/env python
# -*- coding: utf-8; py-indent-offset:4 -*-
from __future__ import absolute_import, annotations, division, print_function, unicode_literals

from ta_indicators._typing import Array

from ta_indicators.wrappers import args_to_dtype, series_in_series_out

import pandas as pd


@series_in_series_out
@args_to_dtype(pd.Series)
def sdev(src: Array, n: int = 2) -> Array:
    """Rolling sample standard deviation (``ddof=1``) over ``n`` periods.

    Args:
        src: Prices, as a Series or an array.
        n: Window length.

    Returns:
        The standard deviation, a Series on the index of ``src`` for Series input.
        The first ``n - 1`` values are ``NaN``.

    Example:
        >>> import pandas as pd
        >>> from ta_indicators.indicators import sdev
        >>> s = pd.Series([1.0, 2.0, 4.0, 3.0, 5.0, 8.0])
        >>> sdev(s, n=3).round(4).tolist()
        [nan, nan, 1.5275, 1.0, 1.0, 2.5166]
    """

    _sdev = src.rolling(n).std()  # type: ignore[attr-defined]
    return _sdev
