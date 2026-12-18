#!/usr/bin/env python
# -*- coding: utf-8; py-indent-offset:4 -*-
from __future__ import absolute_import, annotations, division, print_function, unicode_literals

from ta_indicators._typing import Array

from ta_indicators.wrappers import pd_series_to_np_array

import numpy as np


@pd_series_to_np_array
def roc(src: Array, n: int = 2) -> Array:
    """Rate of change: the change over ``n`` periods as a fraction of the earlier price.

    Args:
        src: Prices, as a Series or an array.
        n: Number of periods.

    Returns:
        ``(price - price n periods ago) / price n periods ago``, as a fraction and not
        a percentage, in a Series on the index of ``src`` for Series input. The first
        ``n`` values are 0. ``NaN`` in a Series is read as 0.

    Example:
        >>> import pandas as pd
        >>> from ta_indicators.indicators import roc
        >>> s = pd.Series([1.0, 2.0, 4.0, 3.0, 5.0, 8.0])
        >>> roc(s, n=2).round(4).tolist()
        [0.0, 0.0, 3.0, 0.5, 0.25, 1.6667]
    """

    _roc = np.empty(len(src))
    _roc[:n] = 0
    np.subtract(src[n:], src[:-n], out=_roc[n:])
    np.divide(_roc[n:], src[:-n], out=_roc[n:])

    return _roc  # type: ignore[return-value]
