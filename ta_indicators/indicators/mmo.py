#!/usr/bin/env python
# -*- coding: utf-8; py-indent-offset:4 -*-
from __future__ import absolute_import, annotations, division, print_function, unicode_literals

from ta_indicators._typing import Array

from ta_indicators.wrappers import pd_series_to_np_array

from .rolling import rolling


@pd_series_to_np_array
def mmo(src: Array, n: int = 2) -> Array:
    """Murrey Math oscillator: where the price sits within its ``n``-period range.

    The value is ``(price - midline) / (highest - lowest)``, with the highest and
    lowest price over ``n`` periods and the midline halfway between them. It lies
    between -0.5 (at the lowest) and 0.5 (at the highest).

    Args:
        src: Prices, as a Series or an array.
        n: Number of periods.

    Returns:
        The oscillator, a Series on the index of ``src`` for Series input. The first
        ``n - 1`` values are 0. ``NaN`` in a Series is read as 0.

    Example:
        >>> import pandas as pd
        >>> from ta_indicators.indicators import mmo
        >>> s = pd.Series([1.0, 2.0, 4.0, 3.0, 5.0, 8.0])
        >>> mmo(s, n=3).round(3).tolist()
        [0.0, 0.0, 0.5, 0.0, 0.5, 0.5]
    """

    # Donchian channel
    highest = rolling(src, fn="max", n=n)
    lowest = rolling(src, fn="min", n=n)

    rng = highest - lowest

    # Oscillator
    rng_multiplier = rng * 0.125
    midline = lowest + rng_multiplier * 4

    _mmo = (src - midline) / rng
    _mmo[: n - 1] = 0

    return _mmo
