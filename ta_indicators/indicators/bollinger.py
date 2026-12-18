#!/usr/bin/env python
# -*- coding: utf-8; py-indent-offset:4 -*-
from __future__ import absolute_import, annotations, division, print_function, unicode_literals

from typing import Any, Dict, Optional

from ta_indicators.utils.load_df import load_df
from ta_indicators.utils.draw_candlesticks import draw_candlesticks
from ta_indicators.utils.parse_dates import parse_dates

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import pandas as pd

from .sma import sma
from .sdev import sdev


class Bollinger:
    """Bollinger Bands: a moving average with bands a number of standard deviations
    above and below it.

    Create it, call ``build`` and then ``plot``.

    Args:
        df: Candles with ``date``, ``open``, ``high``, ``low``, ``close`` and ``volume``
            columns, in any letter case. It is copied and not modified.
        filename: A CSV of candles, relative to the working directory. It takes
            priority over ``df``.
        interval: If given, candles are grouped in sets of this many. With no ``df``
            and no ``filename``, the bundled 1-hour BTC data is used.

    Example:
        >>> from ta_indicators.indicators import Bollinger
        >>> b = Bollinger()  # doctest: +SKIP
        >>> b.build(n=20, ndev=2)  # doctest: +SKIP
        >>> b.plot()  # doctest: +SKIP
    """

    n: int
    ndev: float

    def __init__(
        self,
        df: Optional[pd.DataFrame] = None,
        filename: Optional[str] = None,
        interval: Optional[int] = None,
    ) -> None:
        self.df = load_df(df, filename, interval)
        self.bollinger: Dict[str, pd.Series] = {}

    def _validate_data(self, interval: Optional[int]) -> None:
        """ Make sure we have enough data """

        if interval and interval > len(self.df):
            raise AssertionError(
                f"Error: make sure the dataset has more than {interval} rows."
            )

    def build(self, n: int = 20, ndev: float = 2) -> Dict[str, pd.Series]:
        """Calculate the bands of the closing price.

        Args:
            n: Candles in the moving average and the standard deviation.
            ndev: Standard deviations between the average and each band.

        Returns:
            A dict of Series on the index of ``df``: ``sma`` (the simple moving
            average), ``h_band`` (average plus ``ndev`` standard deviations) and
            ``l_band`` (average minus). The first ``n - 1`` values of ``sma`` are 0
            and of the bands are ``NaN``. The dict is also kept as ``bollinger``.

        Raises:
            AssertionError: ``df`` has fewer than ``n`` rows.
        """

        self._validate_data(n)

        # Create base simple moving average
        self.bollinger["sma"] = sma(self.df["close"], n=n)

        rng = ndev * sdev(self.df["close"], n=n)

        # Create upper and lower bands
        self.bollinger["h_band"] = self.bollinger["sma"] + rng
        self.bollinger["l_band"] = self.bollinger["sma"] - rng

        self.n = n
        self.ndev = ndev
        return self.bollinger

    def plot(self) -> None:
        """Show a candlestick chart with the average and both bands.

        Call ``build`` first.
        """
        fig, ax = plt.subplots(1, figsize=(20, 10))

        x: Any
        try:
            x = parse_dates(self.df["date"])
        except:
            x = range(len(self.df))

        plt.plot(x, self.bollinger["l_band"], color="blue", label=None)
        plt.plot(x, self.bollinger["h_band"], color="blue", label=None)
        plt.plot(
            x, self.bollinger["sma"], color="orange", label="Simple Moving Average"
        )

        draw_candlesticks(ax, self.df)

        plt.rc("axes", labelsize=20)
        plt.rc("font", size=18)

        ax.xaxis.set_major_formatter(mdates.DateFormatter("%m/%d/%y"))
        ax.xaxis.set_major_locator(mdates.MonthLocator())
        plt.xticks(rotation=45)

        fig.suptitle("Bollinger Bands", fontsize=30)
        plt.ylabel("BTC price ($)")
        plt.legend(f"{self.n}MA")

        return plt.show()
