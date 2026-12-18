import numpy as np
import pandas as pd
import pytest

from ta_indicators.indicators.ema import ema


def pandas_ema(src, n):
    return pd.Series(src).ewm(span=n, min_periods=1, adjust=False).mean().to_numpy()


@pytest.mark.parametrize("n", [1, 2, 13, 20, 25, 200, 10_000])
def test_matches_pandas(btc, n):
    close = btc["close"]

    got = ema(close, n=n)

    assert isinstance(got, pd.Series)
    assert got.index.equals(close.index)
    assert got[0] == close[0]
    np.testing.assert_allclose(got, pandas_ema(close, n), rtol=1e-12)


def test_n_1_is_the_input():
    src = np.array([3.0, -1.0, 4.0])

    assert ema(src, n=1).tolist() == [3.0, -1.0, 4.0]


@pytest.mark.parametrize("length", [0, 1, 2, 31, 32, 33, 64, 65, 1025, 1057])
@pytest.mark.parametrize("n", [2, 20])
def test_lengths_around_block_edges(length, n):
    # Blocks are 32 values; the carries between them are solved in blocks again
    src = 100 + np.random.default_rng(length).normal(size=length).cumsum()

    np.testing.assert_allclose(ema(src, n=n), pandas_ema(src, n), rtol=1e-12)


@pytest.mark.parametrize("n", [2, 20, 1000])
def test_long_series_is_stable(n):
    rng = np.random.default_rng(3)
    src = 100 * np.exp(np.cumsum(rng.normal(0, 0.01, 1_000_000)))

    np.testing.assert_allclose(ema(src, n=n), pandas_ema(src, n), rtol=1e-12)


def test_series_with_mixed_signs_and_scales():
    rng = np.random.default_rng(4)
    src = rng.normal(size=100_000) * 10.0 ** rng.integers(-8, 8, size=100_000)

    got = ema(src, n=20)

    np.testing.assert_allclose(got, pandas_ema(src, 20), rtol=1e-9, atol=1e-9)


@pytest.mark.parametrize(
    "src",
    [
        [np.nan, 1.0, 2.0, 3.0],
        [1.0, np.nan, np.nan, 4.0, 5.0],
        [1.0, np.inf, 2.0],
        [1e300, -1e300, 1e300],
    ],
)
def test_non_finite_or_huge_input_matches_pandas(src):
    np.testing.assert_array_equal(ema(src, n=3), pandas_ema(src, 3))


def test_list_series_and_array_agree():
    src = [1.0, 4.0, 2.0, 8.0]

    assert ema(src, 3).tolist() == ema(np.array(src), 3).tolist()
    assert ema(src, 3).tolist() == ema(pd.Series(src), 3).tolist()


def test_window_must_be_positive():
    with pytest.raises(ValueError):
        ema([1.0, 2.0], n=0)



def test_macd_and_double_smooth_take_lists_arrays_and_series():
    from ta_indicators.indicators.double_smooth import double_smooth
    from ta_indicators.indicators.macd import macd

    src = [1.0, 4.0, 2.0, 8.0, 5.0, 7.0]
    for fn in (macd, double_smooth):
        expected = fn(pd.Series(src), 5, 3)
        assert isinstance(expected, pd.Series)
        assert fn(src, 5, 3).tolist() == expected.tolist()
        assert fn(np.array(src), 5, 3).tolist() == expected.tolist()
