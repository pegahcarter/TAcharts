#!/usr/bin/env python
# -*- coding: utf-8; py-indent-offset:4 -*-
import pandas as pd

# Format of the bundled OHLCV CSVs; pandas < 2 misreads it as a time of day in year 1
OHLCV_DATE_FORMAT = "%Y:%m:%d %H:%M:%S"


def parse_dates(dates):
    """ Convert `dates` to datetimes, trying the bundled OHLCV format first """

    try:
        return pd.to_datetime(dates, format=OHLCV_DATE_FORMAT)
    except (ValueError, TypeError):
        return pd.to_datetime(dates)
