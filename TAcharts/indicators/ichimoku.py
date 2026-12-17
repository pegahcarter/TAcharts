#!/usr/bin/env python
# -*- coding: utf-8; py-indent-offset:4 -*-
from __future__ import absolute_import, annotations, division, print_function, unicode_literals

from typing import Any, Dict, Optional

from TAcharts.utils.load_df import load_df
from TAcharts.utils.draw_candlesticks import draw_candlesticks
from TAcharts.utils.parse_dates import parse_dates

from .rolling import rolling

import matplotlib.dates as mdates

import matplotlib.pyplot as plt

import pandas as pd


class Ichimoku:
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
        """ Create Ichimoku data """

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
