#!/usr/bin/env python
# -*- coding: utf-8; py-indent-offset:4 -*-
from __future__ import absolute_import, annotations, division, print_function, unicode_literals

from typing import Dict, List, Optional, Sequence

from TAcharts.utils.load_df import load_df

from .atr import atr

import matplotlib.pyplot as plt
import matplotlib.patches as patches

import numpy as np
import pandas as pd


class Renko:
    brick_size: float
    renko: Dict[str, list]

    def __init__(
        self,
        df: Optional[pd.DataFrame] = None,
        filename: Optional[str] = None,
        interval: Optional[int] = None,
    ) -> None:
        df = load_df(df, filename, interval)

        # Shift date once to account for close
        df["date"] = df["date"].shift(1)

        self.df = df

    def set_brick_size(
        self,
        brick_size: Optional[float] = None,
        auto: bool = True,
        atr_interval: int = 14,
    ) -> float:
        """ Setting brick size """

        self.brick_size = self._optimize_brick_size(auto, brick_size, atr_interval)
        return self.brick_size

    def _optimize_brick_size(
        self, auto: bool, brick_size: Optional[float], atr_interval: int
    ) -> float:
        """ Helper function to get optimal brick size based on ATR """

        if auto and not brick_size:
            if len(self.df) <= atr_interval:
                raise ValueError("ATR interval is longer than historical data.")

            average_true_range = atr(
                self.df["high"], self.df["low"], self.df["close"], n=atr_interval
            )
            # Skip the n - 1 warm-up values, which sma() leaves as 0
            brick_size = np.median(np.asarray(average_true_range)[atr_interval - 1 :])
        if brick_size is None:
            raise ValueError("Enter a brick_size or set auto=True.")
        return brick_size

    def _apply_renko(self, i: int, price: float) -> None:
        """ Determine if there are any new bricks to paint with current price """

        num_bricks = 0

        # Truncate toward zero: floor division counts a partial drop as a full brick
        gap = np.trunc((price - self.renko["price"][-1]) / self.brick_size)
        direction = np.sign(gap)
        # No gap means there's not a new brick
        if direction == 0:
            return
        # Add brick(s) in the same direction
        if (gap > 0 and self.renko["direction"][-1] >= 0) or (
            gap < 0 and self.renko["direction"][-1] <= 0
        ):
            num_bricks = gap
        # Gap >= 2 or -2 and opposite renko direction means we're switching brick direction
        elif np.abs(gap) >= 2:
            num_bricks = gap - 2 * direction
            self._update_renko(i, direction, 2)

        for brick in range(abs(int(num_bricks))):
            self._update_renko(i, direction)

        return

    def _update_renko(self, i: int, direction: float, brick_multiplier: int = 1) -> None:
        """ Append price and new block to renko dict """

        renko_price = self.renko["price"][-1] + (
            direction * brick_multiplier * self.brick_size
        )
        self.renko["index"].append(i)
        self.renko["price"].append(renko_price)
        self.renko["direction"].append(direction)
        self.renko["date"].append(self.df["date"].iat[i])
        return

    def build(self) -> Dict[str, list]:
        """ Create Renko data """

        units = self.df["close"].iat[0] // self.brick_size
        start_price = units * self.brick_size

        # Create Genesis block
        self.renko = {
            "index": [0],
            "date": [self.df["date"].iat[0]],
            "price": [start_price],
            "direction": [0],
        }

        # Run price feed through our renko model
        close = self.df["close"].to_numpy()
        for i in range(1, len(close)):
            self._apply_renko(i, close[i])

        return self.renko

    def plot(
        self,
        num_bricks: Optional[int] = None,
        signal_indices: Optional[Sequence[int]] = None,
    ) -> None:

        prices = self.renko["price"]
        directions = self.renko["direction"]
        brick_size = self.brick_size

        # Limits display to a custom sized set
        if num_bricks:
            prices = prices[-num_bricks:]
            directions = directions[-num_bricks:]

        # Create `fig` and `ax`
        fig, ax = plt.subplots(1, figsize=(10, 5))

        if signal_indices:
            for index in signal_indices:
                ax.axvline(x=index)

        # Add title to chart
        fig.suptitle(f"Renko Chart (brick size = {round(brick_size, 2)})", fontsize=20)

        # Add label to Y-axis
        ax.set_ylabel("Price ($)")

        plt.rc("axes", labelsize=20)
        plt.rc("font", size=16)

        # Setup X-axis
        x_min = 0
        x_max = len(prices) + 1
        ax.set_xlim(x_min, x_max)

        # Setup Y-axis
        y_min = min(prices) - 2 * brick_size
        y_max = max(prices) + 2 * brick_size
        ax.set_ylim(y_min, y_max)

        # Add bricks to chart
        for x, (price, direction) in enumerate(zip(prices, directions)):

            # Setting brick color and y-position
            if direction == 1:
                facecolor = "g"
                y = price - brick_size
            else:
                facecolor = "r"
                y = price

            ax.add_patch(
                patches.Rectangle(
                    (x + 1, y),
                    height=brick_size,
                    width=1,
                    facecolor=facecolor,  # Either Green or Red
                )  # end of patches.Rectangle
            )  # end of ax.add_patch

        return plt.show()
