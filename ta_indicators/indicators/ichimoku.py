#!/usr/bin/env python
# -*- coding: utf-8; py-indent-offset:4 -*-
from __future__ import absolute_import, annotations, division, print_function, unicode_literals

from typing import Any, Dict, Optional

from ta_indicators.utils.load_df import load_df
from ta_indicators.utils.draw_candlesticks import draw_candlesticks
from ta_indicators.utils.parse_dates import parse_dates

from .rolling import rolling

import matplotlib.dates as mdates

import matplotlib.pyplot as plt

import pandas as pd


class Ichimoku:
    """Ichimoku Cloud: two trend lines, a lagging price line and a shaded cloud.

    Create it, call ``build`` and then ``plot``.

    Args:
        df: Candles with ``date``, ``open``, ``high``, ``low``, ``close`` and ``volume``
            columns, in any letter case. It is copied and not modified.
        filename: A CSV of candles, relative to the working directory. It takes
            priority over ``df``.
        interval: If given, candles are grouped in sets of this many. With no ``df``
            and no ``filename``, the bundled 1-hour BTC data is used.

    Example:
        >>> from ta_indicators.indicators import Ichimoku
        >>> i = Ichimoku()  # doctest: +SKIP
        >>> i.build(20, 60, 120, 30)  # doctest: +SKIP
        >>> i.plot()  # doctest: +SKIP
    """

    def __init__(
        self,
        df: Optional[pd.DataFrame] = None,
        filename: Optional[str] = None,
        interval: Optional[int] = None,
    ) -> None:
        self.df = load_df(df, filename, interval)
        self.ichimoku: Dict[str, pd.Series] = {}

        self._validate_data(interval)

    def _validate_data(self, interval: Optional[int]) -> None:
        """ Make sure we have enough data to form the cloud """

        if interval and interval > len(self.df):
            raise AssertionError(
                f"Error: make sure the dataset has more than {interval} rows."
            )

    def _extend_window(self, displacement: int) -> None:
        """ Append `displacement` rows of future dates so the senkou spans can be
        shifted past the last candle """

        dates = parse_dates(self.df["date"])
        last_date = dates.iat[-1]
        window = last_date - dates.iat[-2]
        new_dates = [last_date + window * (1 + i) for i in range(displacement)]
        self.df = pd.concat(
            [self.df.assign(date=dates), pd.DataFrame({"date": new_dates})],
            ignore_index=True,
            sort=False,
        )
        return

    def _build_lines(self, **kwargs: int) -> None:
        for key, val in kwargs.items():
            high = rolling(self.df["high"], fn="max", n=val)
            low = rolling(self.df["low"], fn="min", n=val)
            self.ichimoku[key] = (high + low) / 2
        return

    def _build_spans(self, senkou_b_interval: int, displacement: int) -> None:
        # Lines were built on the real candles; future rows have no value
        for key in ["tenkan", "kijun", "senkou_b"]:
            self.ichimoku[key] = self.ichimoku[key].reindex(self.df.index)

        self.ichimoku["chikou"] = self.df["close"].shift(-displacement)
        self.ichimoku["senkou_a"] = (
            (self.ichimoku["tenkan"] + self.ichimoku["kijun"]) / 2
        ).shift(displacement)
        self.ichimoku["senkou_b"] = self.ichimoku["senkou_b"].shift(displacement)

        start = senkou_b_interval + displacement
        for indicator in ["tenkan", "kijun", "chikou", "senkou_a", "senkou_b"]:
            self.ichimoku[indicator] = self.ichimoku[indicator].iloc[start:]

        self.df = self.df.iloc[start:]
        return

    def build(
        self,
        tenkan_interval: int,
        kijun_interval: int,
        senkou_b_interval: int,
        displacement: int,
    ) -> Dict[str, pd.Series]:
        """Calculate the Ichimoku lines.

        Each line is the midpoint of the highest high and lowest low over a window.

        Args:
            tenkan_interval: Window of ``tenkan``, the conversion line.
            kijun_interval: Window of ``kijun``, the base line.
            senkou_b_interval: Window of ``senkou_b``, the second leading span.
            displacement: Periods ``senkou_a`` and ``senkou_b`` are shifted forward
                and ``chikou`` backward.

        Returns:
            A dict of Series: ``tenkan``, ``kijun``, ``senkou_a`` (the mean of
            ``tenkan`` and ``kijun``, shifted forward), ``senkou_b`` (shifted
            forward) and ``chikou`` (the close, shifted backward). The dict is also
            kept as ``ichimoku``.

            Rows without a full window are dropped: ``build`` replaces ``df`` with
            the candles after the first ``senkou_b_interval + displacement`` rows,
            plus ``displacement`` rows of future dates so the cloud can extend past
            the last candle.

        Raises:
            AssertionError: ``df`` has fewer than ``senkou_b_interval`` rows.
        """

        self._validate_data(senkou_b_interval)

        # Tenkan (conversion line) = (highest high + lowest low)/2 for the past x intervals
        # Kijun (base line) = (highest high + lowest low)/2 for the past x*3 intervals
        # Senkou span B base = (highest high + lowest low)/2 for the past x*6 intervals
        self._build_lines(
            tenkan=tenkan_interval, kijun=kijun_interval, senkou_b=senkou_b_interval
        )

        self._extend_window(displacement)

        # Chikou (lagging span) = Current closing price time-shifted backwards x*3 intervals
        # Senkou span A (leading span A) = (tenkan + kijun)/2 time-shifted forwards x*3 intervals
        # Senkou span B (leading span B) = senkou span B base, shifted forwards x*3 intervals
        self._build_spans(
            senkou_b_interval=senkou_b_interval, displacement=displacement
        )

        return self.ichimoku

    def plot(self) -> None:
        """Show a candlestick chart with the lines and the cloud.

        The cloud is green where ``senkou_a`` is above ``senkou_b`` and red where it
        is below. Call ``build`` first.
        """
        fig, ax = plt.subplots(figsize=(30, 10))

        x: Any = self.df["date"]
        try:
            x = parse_dates(x)
        except:
            x = range(len(self.df))

        plt.plot(x, self.ichimoku["tenkan"], color="blue")
        plt.plot(x, self.ichimoku["kijun"], color="maroon")
        plt.plot(x, self.ichimoku["senkou_a"], color="green", linewidth=0.5)
        plt.plot(x, self.ichimoku["senkou_b"], color="red", linewidth=0.5)

        draw_candlesticks(ax, self.df)

        fig.suptitle("Ichimoku", fontsize=30)
        plt.ylabel("BTC price ($)")
        plt.rc("axes", labelsize=20)
        plt.rc("font", size=18)

        ax.xaxis.set_major_locator(mdates.MonthLocator())
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%m/%d/%y"))
        plt.xticks(rotation=45)

        plt.fill_between(
            x,
            self.ichimoku["senkou_a"],
            self.ichimoku["senkou_b"],
            where=self.ichimoku["senkou_a"] >= self.ichimoku["senkou_b"],
            facecolor="limegreen",
            interpolate=True,
        )
        plt.fill_between(
            x,
            self.ichimoku["senkou_a"],
            self.ichimoku["senkou_b"],
            where=self.ichimoku["senkou_a"] <= self.ichimoku["senkou_b"],
            facecolor="salmon",
            interpolate=True,
        )
        return plt.show()
