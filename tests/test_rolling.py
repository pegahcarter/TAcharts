import numpy as np

from TAcharts.indicators.cmf import cmf
from TAcharts.indicators.mmo import mmo
from TAcharts.indicators.rolling import rolling
from TAcharts.indicators.sma import sma


def test_sum_keeps_first_full_window():
    src = np.array([1.0, 2.0, 3.0, 4.0])

    assert rolling(src, fn="sum", n=2).tolist() == [0.0, 3.0, 5.0, 7.0]
    assert sma(src, 2).tolist() == [0.0, 1.5, 2.5, 3.5]


def test_sum_with_n_1_is_identity():
    src = np.array([1.0, 2.0, 3.0])

    assert rolling(src, fn="sum", n=1).tolist() == [1.0, 2.0, 3.0]


def test_cmf_matches_reference(btc):
    n = 20
    mfv = (2 * btc["close"] - btc["high"] - btc["low"]) / (
        btc["high"] - btc["low"] + 0.000000001
    ) * btc["volume"]
    expected = mfv.rolling(n).sum() / btc["volume"].rolling(n).sum()

    got = cmf(btc, n=n)

    assert np.all(got[: n - 1] == 0)
    assert np.allclose(got[n - 1 :], expected[n - 1 :])


def test_mmo_matches_reference(btc):
    n = 20
    close = btc["close"]
    highest = close.rolling(n).max()
    lowest = close.rolling(n).min()
    expected = (close - (lowest + (highest - lowest) / 2)) / (highest - lowest)

    got = mmo(close, n=n)

    assert np.all(got[: n - 1] == 0)
    assert np.allclose(got[n - 1 :], expected[n - 1 :])


def test_mean_of_integers_is_not_truncated():
    # Regression for #41
    src = np.array([1, 2, 4, 7])

    assert rolling(src, fn="mean", n=2).tolist() == [0.0, 1.5, 3.0, 5.5]
