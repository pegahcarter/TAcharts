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
    """ Return the OHLCV data for a chart class: the CSV at `filename` (relative to
    the working directory), else a copy of `df`, else the bundled BTC data, with
    lowercase headers and candles grouped by `interval` """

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
