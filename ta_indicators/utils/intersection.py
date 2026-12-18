#!/usr/bin/env python
# -*- coding: utf-8; py-indent-offset:4 -*-
from __future__ import absolute_import, annotations, division, print_function, unicode_literals

from typing import Tuple


def intersection(a0: float, a1: float, b0: float, b1: float) -> Tuple[float, float]:
    """Where two straight lines cross, each running from x = 0 to x = 1.

    Line A goes from ``a0`` to ``a1`` and line B from ``b0`` to ``b1``.

    Args:
        a0: Value of line A at x = 0.
        a1: Value of line A at x = 1.
        b0: Value of line B at x = 0.
        b1: Value of line B at x = 1.

    Returns:
        The ``(x, y)`` of the crossing. ``x`` is outside 0 to 1 when the lines cross
        outside the segment. Parallel lines have no crossing: Python numbers raise
        ``ZeroDivisionError`` and numpy floats give ``inf`` or ``nan``.

    Example:
        >>> from ta_indicators.utils import intersection
        >>> intersection(0, 2, 2, 0)
        (0.5, 1.0)
    """

    a_diff = a1 - a0
    b_diff = b1 - b0

    pos0_diff = float(a0 - b0)

    x = pos0_diff / (b_diff - a_diff)
    y = b_diff * x + b0

    return x, y
