"""Type-checked by mypy in CI, not collected by pytest: each assignment fails the
check if the public API stops returning the type it is documented to return."""
import numpy as np
import pandas as pd

from ta_indicators.indicators import (
    Bollinger, Ichimoku, Renko, atr, cmf, ema, macd, rolling, rsi, sdev, sma,
    td_sequential, tsi,
)
from ta_indicators.utils import crossover, group_candles, parse_dates
from ta_indicators.utils.ohlcv import OHLCV

df: pd.DataFrame = OHLCV().btc
series: pd.Series = df["close"]
array: np.ndarray = series.to_numpy()

s1: pd.Series = sma(series, n=20)
a1: np.ndarray = sma(array, n=20)
s2: pd.Series = ema(series)
a2: np.ndarray = rsi(array, n=14)
s3: pd.Series = macd(series)
s4: pd.Series = atr(df["high"], df["low"], df["close"])
s5: pd.Series = cmf(df)
s6: pd.Series = rolling(series, n=5, fn="max")
s7: pd.Series = sdev(series)
s8: pd.Series = td_sequential(series)
s9: pd.Series = tsi(series)
idx: np.ndarray = crossover(series, series)
grouped: pd.DataFrame = group_candles(df, n=4)
dates: pd.Series = parse_dates(df["date"])
bands: dict = Bollinger(df).build(n=20, ndev=2)
cloud: dict = Ichimoku(df).build(20, 60, 120, 30)
brick: float = Renko(df).set_brick_size(auto=True)
