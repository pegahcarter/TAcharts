#!/usr/bin/env python
# -*- coding: utf-8; py-indent-offset:4 -*-
from __future__ import absolute_import, annotations, division, print_function, unicode_literals

import os
from typing import Optional

import pandas as pd

from .demo_df import demo_df
from .group_candles import group_candles


def load_df(
    df: Optional[pd.DataFrame] = None,
    filename: Optional[str] = None,
    interval: Optional[int] = None,
) -> pd.DataFrame:
    """Return the OHLCV data for a chart class, with lowercase column names.

    The data is the CSV at ``filename`` if given, else a copy of ``df``, else the
    bundled BTC data. ``df`` is never modified.

    Args:
        df: Candles to use.
        filename: A CSV path relative to the working directory. It takes priority
            over ``df``.
        interval: If given, candles are grouped in sets of this many by
            ``group_candles``.

    Returns:
        The candles as a DataFrame.
    """

    if filename:
        df = pd.read_csv(os.path.join(os.getcwd(), filename))
    elif df is None:
        df = demo_df()
    else:
        df = df.copy()

    df.columns = [col.lower() for col in df]  # type: ignore[attr-defined]

    if interval:
        df = group_candles(df, interval)
    return df
