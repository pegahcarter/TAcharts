#!/usr/bin/env python
# -*- coding: utf-8; py-indent-offset:4 -*-
from __future__ import absolute_import, annotations, division, print_function, unicode_literals

import itertools
from typing import List

import numpy as np

from ta_indicators._typing import ArrayLike


def fill_values(averages: ArrayLike, interval: int) -> List[float]:
    """Fill missing values with evenly spaced samples: ``interval`` values from each
    average up to the next, then the last average.

    Args:
        averages: Values spaced ``interval`` rows apart in the finer data.
        interval: Rows of finer data per average.

    Returns:
        ``interval * (len(averages) - 1) + 1`` values.

    Example:
        >>> from ta_indicators.utils import fill_values
        >>> [float(x) for x in fill_values([1.0, 3.0, 2.0], 2)]
        [1.0, 2.0, 3.0, 2.5, 2.0]

    Example: You're using 15-min candlestick data but want to include a 1-hour moving
        average with a value at every 15-min mark, and not just every 1-hour mark.
    """

    # Combine every two values with the number of intervals between each value
    avgs_zip = zip(
        averages[:-1], averages[1:], itertools.repeat(interval), itertools.repeat(False)
    )

    # Generate evenly-spaced samples between every point
    avgs_gen = (np.linspace(*x) for x in avgs_zip)

    # Unpack all values into one list; endpoint=False leaves out the last average
    _fill_values = list(itertools.chain.from_iterable(avgs_gen)) + list(averages[-1:])

    return _fill_values
