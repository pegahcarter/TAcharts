#!/usr/bin/env python
# -*- coding: utf-8; py-indent-offset:4 -*-
from __future__ import absolute_import, annotations, division, print_function, unicode_literals

from ta_indicators._typing import Array
from ta_indicators.wrappers import pd_series_to_np_array

import numpy as np


@pd_series_to_np_array
def crossover(x1: Array, x2: Array) -> np.ndarray:
    """Positions where the order of two lines changes.

    Args:
        x1: Values of the first line.
        x2: Values of the second line, the same length as ``x1``.

    Returns:
        The indices ``i`` where ``x1[i] > x2[i]`` differs from ``x1[i - 1] > x2[i - 1]``,
        that is, the first position after each crossing. Index 0 is never included.

    Example:
        >>> import numpy as np
        >>> from ta_indicators.utils import crossover
        >>> crossover(np.array([1.0, 3.0, 1.0, 3.0]), np.array([2.0, 2.0, 2.0, 2.0])).tolist()
        [1, 2, 3]
    """

    x1_gt_x2 = x1 > x2
    cross = np.diff(x1_gt_x2)
    cross = np.insert(cross, 0, False)
    cross_indices = np.flatnonzero(cross)
    return cross_indices
