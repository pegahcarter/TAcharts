#!/usr/bin/env python
# -*- coding: utf-8; py-indent-offset:4 -*-
from __future__ import absolute_import, annotations, division, print_function, unicode_literals

from typing import Callable

from ta_indicators._typing import Array

from ta_indicators.wrappers import series_in_series_out

from ._ewm import _in_range, _scan

import numpy as np
import pandas as pd


@series_in_series_out
def ema(src: Array, n: int = 2) -> Array:
    """Exponential moving average with ``alpha = 2 / (n + 1)``.

    The first value equals the first price, and each later value is
    ``alpha * price + (1 - alpha) * previous value``.

    Args:
        src: Prices, as a Series or an array.
        n: Number of periods, at least 1.

    Returns:
        The EMA, a Series on the index of ``src`` for Series input. A ``NaN`` in
        ``src`` is skipped when the average is weighted, as pandas' ``ewm`` does.

    Raises:
        ValueError: ``n`` is less than 1.

    Example:
        >>> import pandas as pd
        >>> from ta_indicators.indicators import ema
        >>> s = pd.Series([1.0, 2.0, 4.0, 3.0, 5.0, 8.0])
        >>> ema(s, n=3).round(4).tolist()
        [1.0, 1.5, 2.75, 2.875, 3.9375, 5.9688]
    """

    if n < 1:
        raise ValueError("`n` must be at least 1")
    if isinstance(src, pd.Series):
        src = src.to_numpy(dtype=float)  # type: ignore[assignment]
    else:
        src = np.asarray(src, dtype=float)  # type: ignore[assignment]
    if len(src) == 0:
        return np.empty(0)  # type: ignore[return-value]
    # pandas skips NaN when it weights the average, which the recurrence does not;
    # inf and very large values go to pandas too
    if not _in_range(src):
        return pd.Series(src).ewm(span=n, min_periods=1, adjust=False).mean().to_numpy()  # type: ignore[return-value]

    alpha = 2 / (n + 1)
    _ema = _scan(src, alpha, 1 - alpha, src[0])
    _ema[0] = src[0]

    return _ema  # type: ignore[return-value]


# The undecorated ema, for functions that wrap their own result
ema_values: Callable[..., np.ndarray] = ema.__wrapped__  # type: ignore[attr-defined]
