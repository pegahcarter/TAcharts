#!/usr/bin/env python
# -*- coding: utf-8; py-indent-offset:4 -*-
from __future__ import absolute_import, division, print_function, unicode_literals

import functools

import pandas as pd
import numpy as np


def args_to_dtype(dtype):
    """ Convert the first positional argument (the data) to `dtype`.  Later
    positional arguments, such as window lengths, are passed through unchanged. """

    def format_args(fn):
        @functools.wraps(fn)
        def wrapper(*args, **kwargs):
            if args and type(args[0]) != dtype:
                args = (dtype(args[0]),) + args[1:]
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
