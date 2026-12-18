import numpy as np
import pytest

from ta_indicators.indicators import cmf, double_smooth, ema, macd, rsi, sdev, tsi


@pytest.mark.parametrize(
    "fn, args, kwargs",
    [
        (ema, (20,), {"n": 20}),
        (sdev, (20,), {"n": 20}),
        (rsi, (14,), {"n": 14}),
        (macd, (25, 13), {"slow": 25, "fast": 13}),
        (tsi, (25, 13), {"slow": 25, "fast": 13}),
        (double_smooth, (25, 13), {"slow": 25, "fast": 13}),
    ],
    ids=lambda x: getattr(x, "__name__", None),
)
def test_positional_parameters_match_keywords(fn, args, kwargs, btc):
    close = btc["close"]

    got = np.asarray(fn(close, *args), dtype=float)
    expected = np.asarray(fn(close, **kwargs), dtype=float)

    assert np.allclose(got, expected, equal_nan=True)


def test_cmf_positional_window(btc):
    assert np.allclose(cmf(btc, 20), cmf(btc, n=20))


def test_data_argument_is_still_converted(btc):
    # tsi is decorated with args_to_dtype(pd.Series); a list only works converted
    got = tsi(btc["close"].tolist(), 25, 13)

    expected = tsi(btc["close"].to_numpy(), slow=25, fast=13)
    assert np.allclose(got, expected, equal_nan=True)


def test_wrapped_function_keeps_name():
    assert sdev.__name__ == "sdev"
