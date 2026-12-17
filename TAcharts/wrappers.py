#!/usr/bin/env python
# -*- coding: utf-8; py-indent-offset:4 -*-
from __future__ import absolute_import, division, print_function, unicode_literals

import functools

import pandas as pd
import numpy as np


def args_to_dtype(dtype):
    """ Convert arguments in a function to a specific data type, depending on what
        actions will be done with the arguments """

    def format_args(fn):
        def wrapper(*args, **kwargs):
            args = [dtype(x) if type(x) != dtype else x for x in args]
            return fn(*args, **kwargs)

        return wrapper

    return format_args


def pd_series_to_np_array(fn):
    """ Convert each pandas.Series positional argument to a numpy.array, with NaN
    filled as 0.  If the first argument is a pandas.Series and the result has one
    value per row, the result is returned as a pandas.Series on that index. """

    @functools.wraps(fn)
    def wrapper(*args, **kwargs):
        index = args[0].index if args and isinstance(args[0], pd.Series) else None

        args = tuple(
            x.fillna(0).to_numpy() if isinstance(x, pd.Series) else x for x in args
        )
        result = fn(*args, **kwargs)

        if index is not None and np.ndim(result) == 1 and len(result) == len(index):
            return pd.Series(data=result, index=index)
        return result

    return wrapper
