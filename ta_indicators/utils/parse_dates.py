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
    """Convert dates to datetimes, trying the bundled OHLCV format first.

    Args:
        dates: Date strings or datetimes, as a Series, Index or list. The bundled
            OHLCV files use ``YYYY:MM:DD HH:MM:SS``.

    Returns:
        A Series for a Series, otherwise a DatetimeIndex. Dates in any other format
        are parsed by ``pandas.to_datetime``.

    Example:
        >>> from ta_indicators.utils import parse_dates
        >>> parse_dates(["2019:01:01 00:00:00"])[0].isoformat()
        '2019-01-01T00:00:00'
    """

    try:
        return pd.to_datetime(dates, format=OHLCV_DATE_FORMAT)
    except (ValueError, TypeError):
        return pd.to_datetime(dates)
