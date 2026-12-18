import numpy as np
import pandas as pd

from ta_indicators.indicators.atr import atr


def reference_atr(df, n):
    prev_close = df["close"].shift(1).fillna(df["close"].iat[0])
    true_range = pd.concat(
        [
            df["high"] - df["low"],
            (df["high"] - prev_close).abs(),
            (df["low"] - prev_close).abs(),
        ],
        axis=1,
    ).max(axis=1)
    return true_range.rolling(n).mean()


def test_matches_reference(btc):
    n = 14
    got = atr(btc["high"], btc["low"], btc["close"], n=n)

    assert np.allclose(got[n - 1 :], reference_atr(btc, n)[n - 1 :])


def test_uses_previous_close_for_gaps():
    df = pd.DataFrame(
        {"high": [10.0, 22.0, 23.0], "low": [9.0, 21.0, 22.0], "close": [10.0, 21.5, 22.5]}
    )

    got = atr(df["high"], df["low"], df["close"], n=1)

    # Candle 1 gaps up: |22 - 10| beats high - low
    assert got.tolist()[1:] == [12.0, 1.5]


def test_series_input_keeps_index():
    index = pd.date_range("2022-04-01", periods=5, freq="5min")
    s = pd.Series([1.0, 2.0, 3.0, 4.0, 5.0], index=index)

    got = atr(s + 1, s - 1, s, n=2)

    assert isinstance(got, pd.Series)
    assert got.index.equals(index)
