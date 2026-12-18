#!/usr/bin/env python
# -*- coding: utf-8; py-indent-offset:4 -*-
from __future__ import absolute_import, annotations, division, print_function, unicode_literals

from ta_indicators._typing import Array

from ta_indicators.wrappers import series_in_series_out

from ._ewm import _ewm, _in_range

import numpy as np


@series_in_series_out
def rsi(src: Array, n: int = 2) -> Array:
    """Relative strength index with Wilder smoothing, from 0 to 100.

    The average gain and average loss start as the sums of the gains and of the
    losses over the first ``n + 1`` price changes, each divided by ``n``, and are then
    smoothed with ``alpha = 1 / n``.

    Args:
        src: Prices, as a Series or an array.
        n: Number of periods, at least 1.

    Returns:
        The RSI, a Series on the index of ``src`` for Series input. The first ``n``
        values all equal the RSI of the seed window.

    Raises:
        ValueError: ``n`` is less than 1.

    Example:
        >>> import pandas as pd
        >>> from ta_indicators.indicators import rsi
        >>> s = pd.Series([1.0, 2.0, 4.0, 3.0, 5.0, 8.0])
        >>> rsi(s, n=2).round(2).tolist()
        [75.0, 75.0, 87.5, 58.33, 82.14, 93.42]
    """

    if n < 1:
        raise ValueError("`n` must be at least 1")
    src = np.asarray(src, dtype=float)  # type: ignore[assignment]

    deltas = np.diff(src)
    seed = deltas[: n + 1]
    up = seed[seed > 0].sum() / n
    down = -seed[seed < 0].sum() / n

    _rsi = np.empty(len(src))
    _rsi[:n] = 100.0 - 100.0 / (1.0 + up / down)

    if len(src) > n:
        # Wilder smoothing from the seed: index i >= n steps with deltas[i - 1].
        # A NaN delta is a gain of 0 and a loss of NaN, as `delta > 0` made it.
        steps = deltas[n - 1 :]
        gains = np.fmax(steps, 0.0)
        if _in_range(steps):
            losses = np.subtract(gains, steps, out=steps)
        else:
            losses = np.where(steps > 0, 0.0, -steps)
        ups = _ewm(gains, 1 / n, up)
        downs = _ewm(losses, 1 / n, down)
        # 100 - 100 / (1 + ups / downs), in the array _ewm returned for ups
        ratio = np.divide(ups, downs, out=ups)
        ratio += 1.0
        np.divide(100.0, ratio, out=ratio)
        np.subtract(100.0, ratio, out=_rsi[n:])

    return _rsi  # type: ignore[return-value]
