#!/usr/bin/env python
# -*- coding: utf-8; py-indent-offset:4 -*-
from __future__ import absolute_import, annotations, division, print_function, unicode_literals

import functools
from typing import Any, Callable, cast

import pandas as pd
import numpy as np

from ._typing import F


def args_to_dtype(dtype: type) -> Callable[[F], F]:
    """ Convert the first positional argument (the data) to `dtype`.  Later
    positional arguments, such as window lengths, are passed through unchanged. """

    def format_args(fn: F) -> F:
        @functools.wraps(fn)
        def wrapper(*args, **kwargs):
            if args and type(args[0]) != dtype:
                args = (dtype(args[0]),) + args[1:]
            return fn(*args, **kwargs)

        return cast(F, wrapper)

    return format_args


def _series_to_array(series: pd.Series) -> np.ndarray:
    """ The Series as a numpy.array with NaN filled as 0.  A numeric Series without
    NaN is returned without a copy, so the array may share the Series' memory. """

    arr = series.to_numpy()
    if arr.dtype.kind in "biu":
        return arr
    # Every product is >= 0 or NaN, so the dot product is NaN only if an element is
    if arr.dtype.kind == "f" and not np.isnan(np.dot(arr, arr)):
        return arr
    return series.fillna(0).to_numpy()


def pd_series_to_np_array(fn: F) -> F:
    """ Convert each pandas.Series positional argument to a numpy.array, with NaN
    filled as 0.  If the first argument is a pandas.Series and the result has one
    value per row, the result is returned as a pandas.Series on that index.

    An array may share memory with its Series, so `fn` must not write into it. """

    @functools.wraps(fn)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        index = args[0].index if args and isinstance(args[0], pd.Series) else None

        args = tuple(
            _series_to_array(x) if isinstance(x, pd.Series) else x for x in args
        )
        result = fn(*args, **kwargs)

        if index is not None and np.ndim(result) == 1 and len(result) == len(index):
            # A result that is (a view of) an input array would share the caller's
            # memory, so only a result `fn` allocated is wrapped without a copy
            copy = isinstance(result, np.ndarray) and any(
                isinstance(x, np.ndarray) and np.may_share_memory(result, x)
                for x in args
            )
            return pd.Series(data=result, index=index, copy=copy)
        return result

    return cast(F, wrapper)


def series_in_series_out(fn: F) -> F:
    """ Return the result as a pandas.Series on the index of the first argument when
    that is a pandas.Series or DataFrame and the result has one value per row, and as
    a numpy.array when it is not.  Arguments are passed to `fn` unchanged, so NaN is
    not filled as `pd_series_to_np_array` does. """

    @functools.wraps(fn)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        first = args[0] if args else None
        index = first.index if isinstance(first, (pd.Series, pd.DataFrame)) else None
        result = fn(*args, **kwargs)

        if isinstance(result, pd.Series):
            if result.index is index:
                return result
            result = result.to_numpy()
        if index is None or np.ndim(result) != 1 or len(result) != len(index):
            return result

        # Copy a result that is (a view of) an input, which would share the caller's
        # memory, and one that is read-only, which the Series would not let them edit
        copy = isinstance(result, np.ndarray) and (
            not result.flags.writeable
            or any(
                isinstance(x, (pd.Series, np.ndarray))
                and np.may_share_memory(
                    result, x.to_numpy() if isinstance(x, pd.Series) else x
                )
                for x in args
            )
        )
        return pd.Series(data=result, index=index, copy=copy)

    return cast(F, wrapper)
