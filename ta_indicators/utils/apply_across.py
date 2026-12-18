#!/usr/bin/env python
# -*- coding: utf-8; py-indent-offset:4 -*-
from __future__ import absolute_import, annotations, division, print_function, unicode_literals

from typing import Optional

from ta_indicators._typing import Array
from ta_indicators.wrappers import pd_series_to_np_array

import numpy as np


@pd_series_to_np_array
def apply_across(*args: Array, fn: Optional[str] = None) -> Array:
    """Apply a numpy function across every position of several equal-length lists.

    Args:
        *args: One or more lists, arrays or Series of the same length.
        fn: Name of a numpy function that takes ``axis``, such as ``"mean"``,
            ``"max"`` or ``"sum"``.

    Returns:
        One value per position: ``fn`` applied to the ``i``-th value of every list.
        A Series on the index of the first argument if that is a Series.

    Raises:
        ValueError: No list is given, or ``fn`` is not.

    Example:
        >>> from ta_indicators.utils import apply_across
        >>> apply_across([1, 2, 3], [3, 2, 1], fn="mean").tolist()
        [2.0, 2.0, 2.0]
    """

    if not args:
        raise ValueError("Enter at least one list.")
    elif fn is None:
        raise ValueError("Enter a function name.")

    applied_across = getattr(np, fn)(args, axis=0)

    return applied_across
