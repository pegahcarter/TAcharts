#!/usr/bin/env python
# -*- coding: utf-8; py-indent-offset:4 -*-
from __future__ import absolute_import, annotations, division, print_function, unicode_literals

from ta_indicators._typing import ArrayLike
from ta_indicators.wrappers import pd_series_to_np_array

import numpy as np


@pd_series_to_np_array
def area_between(line1: ArrayLike, line2: ArrayLike) -> float:
    """Unsigned area between two lines sampled at consecutive integer positions.

    The points are one unit apart and joined by straight lines. Where the lines
    cross inside a segment, the two triangles on either side of the crossing are
    added, so the areas never cancel.

    Args:
        line1: Values of the first line.
        line2: Values of the second line, the same length as ``line1``.

    Returns:
        The area between the lines.

    Example:
        >>> from ta_indicators.utils import area_between
        >>> float(area_between([0, 2, 0], [1, 1, 1]))
        1.0
    """

    diff = np.asarray(line1, dtype=float) - np.asarray(line2, dtype=float)
    d1 = np.abs(diff[:-1])
    d2 = np.abs(diff[1:])

    # A segment where the lines cross is two triangles meeting at the crossing,
    # with bases d1 and d2 and widths d1 / (d1 + d2) and d2 / (d1 + d2)
    crosses = diff[:-1] * diff[1:] < 0
    crossing_area = np.divide(
        d1 ** 2 + d2 ** 2, 2 * (d1 + d2), out=np.zeros_like(d1), where=crosses
    )
    _area_between = np.where(crosses, crossing_area, (d1 + d2) / 2).sum()

    return _area_between
