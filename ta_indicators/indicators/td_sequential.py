#!/usr/bin/env python
# -*- coding: utf-8; py-indent-offset:4 -*-
from __future__ import absolute_import, annotations, division, print_function, unicode_literals

from ta_indicators._typing import Array

from ta_indicators.wrappers import pd_series_to_np_array

import numpy as np


@pd_series_to_np_array
def td_sequential(src: Array, n: int = 2) -> Array:
    """A run-length count of how long each price has stayed above or below the price
    ``n`` periods later.

    Each price is compared with the one ``n`` periods after it. The count adds 1 for
    every period the comparison keeps the same result and restarts at 1 when it
    changes. It does not stop at 9 or include DeMark's countdown phase.

    Args:
        src: Prices, as a Series or an array.
        n: Periods between the two prices compared.

    Returns:
        The count, a Series on the index of ``src`` for Series input. The first ``n``
        values are 0. ``NaN`` in a Series is read as 0.

    Example:
        >>> import pandas as pd
        >>> from ta_indicators.indicators import td_sequential
        >>> s = pd.Series([1.0, 2.0, 4.0, 3.0, 5.0, 8.0])
        >>> td_sequential(s, n=2).tolist()
        [0, 0, 1, 2, 3, 4]
    """

    old_gt_new = src[:-n] > src[n:]
    diff_lst = np.diff(old_gt_new)
    diff_lst = np.insert(diff_lst, 0, False)

    _td_sequential = [0 for _ in range(n)]

    for diff in diff_lst:
        if not diff:
            _td_sequential.append(_td_sequential[-1] + 1)
        else:
            _td_sequential.append(1)

    return np.array(_td_sequential)  # type: ignore[return-value]
