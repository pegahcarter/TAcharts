#!/usr/bin/env python
# -*- coding: utf-8; py-indent-offset:4 -*-
from __future__ import annotations

from typing import Sequence, Union, overload

import pandas as pd

# Format of the bundled OHLCV CSVs; pandas < 2 misreads it as a time of day in year 1
OHLCV_DATE_FORMAT = "%Y:%m:%d %H:%M:%S"


@overload
def parse_dates(dates: pd.Series) -> pd.Series: ...


@overload
def parse_dates(dates: Union[pd.Index, Sequence[str]]) -> pd.DatetimeIndex: ...


def parse_dates(dates):  # type: ignore[no-untyped-def]
    """ Convert `dates` to datetimes, trying the bundled OHLCV format first """

    try:
        return pd.to_datetime(dates, format=OHLCV_DATE_FORMAT)
    except (ValueError, TypeError):
        return pd.to_datetime(dates)
