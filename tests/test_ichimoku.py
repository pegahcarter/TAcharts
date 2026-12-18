import numpy as np
import pandas as pd

from ta_indicators.indicators.ichimoku import Ichimoku

TENKAN, KIJUN, SENKOU_B, DISPLACEMENT = 20, 60, 120, 30


def midpoint(df, n):
    return (df["high"].rolling(n).max() + df["low"].rolling(n).min()) / 2


def build(df):
    i = Ichimoku(df.copy())
    i.build(TENKAN, KIJUN, SENKOU_B, DISPLACEMENT)
    return i


def test_lines_use_highest_high_and_lowest_low(btc):
    lines = build(btc).ichimoku

    for key, n in [("tenkan", TENKAN), ("kijun", KIJUN)]:
        got = lines[key].dropna()
        assert np.allclose(got, midpoint(btc, n).loc[got.index])


def test_spans_are_shifted_into_future_rows(btc):
    i = build(btc)
    last = len(btc) - 1

    # Future rows hold dates but no candles or base lines
    assert i.df.index[-1] == last + DISPLACEMENT
    assert i.df["close"].iloc[-DISPLACEMENT:].isna().all()
    assert i.ichimoku["tenkan"].iloc[-DISPLACEMENT:].isna().all()
    assert pd.api.types.is_datetime64_any_dtype(i.df["date"])

    senkou_a = (midpoint(btc, TENKAN) + midpoint(btc, KIJUN)) / 2
    assert np.isclose(i.ichimoku["senkou_a"].iloc[-1], senkou_a.iat[last])
    assert np.isclose(i.ichimoku["senkou_b"].iloc[-1], midpoint(btc, SENKOU_B).iat[last])


def test_chikou_is_close_shifted_back(btc):
    i = build(btc)

    chikou = i.ichimoku["chikou"]
    k = chikou.index[0]
    assert chikou.iat[0] == btc["close"].iat[k + DISPLACEMENT]


def test_readme_example_plots(btc):
    i = Ichimoku(btc)
    i.build(TENKAN, KIJUN, SENKOU_B, DISPLACEMENT)
    i.plot()
