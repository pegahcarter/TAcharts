import numpy as np
import pandas as pd
import pytest

from ta_indicators.indicators import (
    atr, cmf, double_smooth, ema, macd, mmo, roc, rolling, rsi, sdev, sma,
    td_sequential, tsi,
)

N = 60
INDEX = pd.RangeIndex(100, 100 + N, name="t")


@pytest.fixture
def frame():
    rng = np.random.default_rng(7)
    close = 100 + rng.normal(size=N).cumsum()
    return pd.DataFrame(
        {
            "open": close + rng.normal(size=N),
            "high": close + 2.0,
            "low": close - 2.0,
            "close": close,
            "volume": rng.uniform(1, 5, size=N),
        },
        index=INDEX,
    )


# name: (call with the data given as `as_type`)
SINGLE = {
    "double_smooth": lambda src: double_smooth(src, slow=10, fast=4),
    "ema": lambda src: ema(src, n=5),
    "macd": lambda src: macd(src, slow=10, fast=4),
    "mmo": lambda src: mmo(src, n=5),
    "roc": lambda src: roc(src, n=3),
    "rolling": lambda src: rolling(src, n=5, fn="mean"),
    "rsi": lambda src: rsi(src, n=5),
    "sdev": lambda src: sdev(src, n=5),
    "sma": lambda src: sma(src, n=5),
    "td_sequential": lambda src: td_sequential(src, n=2),
    "tsi": lambda src: tsi(src, slow=10, fast=4),
}
CASES = pytest.mark.parametrize("name", sorted(SINGLE))


@CASES
def test_series_in_gives_a_series_on_the_same_index(name, frame):
    got = SINGLE[name](frame["close"])

    assert isinstance(got, pd.Series)
    assert got.index.equals(INDEX)
    assert got.index.name == "t"


@CASES
def test_array_in_gives_an_array_with_the_same_values(name, frame):
    from_series = SINGLE[name](frame["close"])

    got = SINGLE[name](frame["close"].to_numpy())

    assert isinstance(got, np.ndarray)
    np.testing.assert_allclose(got, from_series.to_numpy(), equal_nan=True)


def test_atr_series_in_gives_a_series_and_arrays_give_an_array(frame):
    got = atr(frame["high"], frame["low"], frame["close"], n=5)
    arrays = atr(frame["high"].to_numpy(), frame["low"].to_numpy(), frame["close"].to_numpy(), n=5)

    assert isinstance(got, pd.Series) and got.index.equals(INDEX)
    assert isinstance(arrays, np.ndarray)
    np.testing.assert_allclose(arrays, got.to_numpy())


def test_cmf_gives_a_series_on_the_frame_index(frame):
    got = cmf(frame, n=5)

    assert isinstance(got, pd.Series)
    assert got.index.equals(INDEX)


def test_cmf_values_do_not_depend_on_the_index(frame):
    reset = frame.reset_index(drop=True)

    np.testing.assert_allclose(cmf(frame, n=5).to_numpy(), cmf(reset, n=5).to_numpy())


@pytest.mark.parametrize("name", ["ema", "sdev", "rsi", "macd", "double_smooth", "tsi"])
def test_nan_is_passed_through_not_filled_with_zero(name, frame):
    close = frame["close"].copy()
    close.iloc[10] = np.nan

    from_series = SINGLE[name](close)
    from_array = SINGLE[name](close.to_numpy())

    assert np.isnan(close.iloc[10])
    np.testing.assert_allclose(from_series.to_numpy(), from_array, equal_nan=True)


@pytest.mark.parametrize("name", ["ema", "rsi", "sdev", "macd", "double_smooth", "tsi"])
def test_result_does_not_share_memory_with_the_input(name, frame):
    close = frame["close"]
    before = close.copy()

    got = SINGLE[name](close)
    got.iloc[:] = -1.0

    pd.testing.assert_series_equal(close, before)


def test_input_that_is_not_one_value_per_row_is_returned_as_given():
    from ta_indicators.wrappers import series_in_series_out

    fn = series_in_series_out(lambda s: np.array([1.0, 2.0]))

    assert isinstance(fn(pd.Series([1.0, 2.0, 3.0])), np.ndarray)
