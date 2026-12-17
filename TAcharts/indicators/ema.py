#!/usr/bin/env python
# -*- coding: utf-8; py-indent-offset:4 -*-
from __future__ import absolute_import, division, print_function, unicode_literals

from TAcharts.wrappers import series_in_series_out

from ._ewm import _in_range, _scan

import numpy as np
import pandas as pd


@series_in_series_out
def ema(src, n=2):
    """ Returns the "exponential moving average" for a list """

    if n < 1:
        raise ValueError("`n` must be at least 1")
    if isinstance(src, pd.Series):
        src = src.to_numpy(dtype=float)
    else:
        src = np.asarray(src, dtype=float)
    if len(src) == 0:
        return np.empty(0)
    # pandas skips NaN when it weights the average, which the recurrence does not;
    # inf and very large values go to pandas too
    if not _in_range(src):
        return pd.Series(src).ewm(span=n, min_periods=1, adjust=False).mean().to_numpy()

    alpha = 2 / (n + 1)
    _ema = _scan(src, alpha, 1 - alpha, src[0])
    _ema[0] = src[0]

    return _ema
