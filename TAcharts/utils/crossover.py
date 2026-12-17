#!/usr/bin/env python
# -*- coding: utf-8; py-indent-offset:4 -*-
from __future__ import absolute_import, annotations, division, print_function, unicode_literals

from TAcharts._typing import Array
from TAcharts.wrappers import pd_series_to_np_array

import numpy as np


@pd_series_to_np_array
def crossover(x1: Array, x2: Array) -> np.ndarray:
    """ Find all instances of intersections between two lines """

    x1_gt_x2 = x1 > x2
    cross = np.diff(x1_gt_x2)
    cross = np.insert(cross, 0, False)
    cross_indices = np.flatnonzero(cross)
    return cross_indices
