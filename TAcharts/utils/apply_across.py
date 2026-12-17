#!/usr/bin/env python
# -*- coding: utf-8; py-indent-offset:4 -*-
from __future__ import absolute_import, annotations, division, print_function, unicode_literals

from typing import Optional

from TAcharts._typing import Array
from TAcharts.wrappers import pd_series_to_np_array

import numpy as np


@pd_series_to_np_array
def apply_across(*args: Array, fn: Optional[str] = None) -> Array:
    # Apply function across every `i` index for multiple lists

    if not args:
        raise ValueError("Enter at least one list.")
    elif fn is None:
        raise ValueError("Enter a function name.")

    applied_across = getattr(np, fn)(args, axis=0)

    return applied_across
