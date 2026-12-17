#!/usr/bin/env python
# -*- coding: utf-8; py-indent-offset:4 -*-
from __future__ import absolute_import, annotations, division, print_function, unicode_literals

from typing import List, Tuple

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.axes import Axes
from matplotlib import colors as mcolors
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
from matplotlib.dates import date2num

from .parse_dates import parse_dates

def draw_candlesticks(ax: Axes, df: pd.DataFrame) -> Tuple[List[Line2D], List[Rectangle]]:
    """Draw candlesticks on a matplotlib axes.

    Each candle is a wick from low to high and a body from open to close, green when
    the close is at or above the open and red otherwise. Rows with a missing value
    are skipped, and ``df`` is not modified.

    Args:
        ax: The axes to draw on.
        df: Candles with ``date``, ``open``, ``high``, ``low`` and ``close`` columns.
            Dates are read by ``parse_dates``.

    Returns:
        The wicks and the bodies that were added, one of each per candle.
    """

    df = df[["date", "open", "high", "low", "close"]].dropna()
    df['date'] = parse_dates(df['date'])

    lines = []
    patches = []

    for i, (date, _open, high, low, close) in df.iterrows():
        date = date2num(date)
        if close >= _open:
            color = "g"
            lower = _open
            height = close - _open
        else:
            color = "r"
            lower = close
            height = _open - close

        vline = Line2D(
            xdata=(date, date),
            ydata=(low, high),
            color=color,
            linewidth=0.5,
            antialiased=True,
        )

        rect = Rectangle(
            xy=(date - 0.4, lower),
            width=0.8,
            height=height,
            facecolor=color,
            edgecolor=color,
            alpha=1.0,
        )

        lines.append(vline)
        ax.add_line(vline)
        patches.append(rect)
        ax.add_patch(rect)

    ax.autoscale_view()
    return lines, patches
