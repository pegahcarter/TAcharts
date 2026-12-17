#!/usr/bin/env python
# -*- coding: utf-8; py-indent-offset:4 -*-
from __future__ import absolute_import, annotations, division, print_function, unicode_literals

from typing import Tuple


def intersection(a0: float, a1: float, b0: float, b1: float) -> Tuple[float, float]:
    """ Return the intersection coordinates between vector A and vector B """

    a_diff = a1 - a0
    b_diff = b1 - b0

    pos0_diff = float(a0 - b0)

    x = pos0_diff / (b_diff - a_diff)
    y = b_diff * x + b0

    return x, y
