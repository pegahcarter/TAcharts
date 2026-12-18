import numpy as np
import pandas as pd
import pytest

from ta_indicators.indicators.roc import roc


@pytest.mark.parametrize("n", [1, 2, 20])
def test_matches_pct_change(btc, n):
    close = btc["close"]

    got = roc(close, n=n)

    assert np.all(got[:n] == 0)
    assert np.allclose(got[n:], close.pct_change(n)[n:])


def test_doubling_series():
    got = roc(pd.Series([1.0, 2.0, 4.0, 8.0, 16.0]), n=2)

    assert got.tolist() == [0.0, 0.0, 3.0, 3.0, 3.0]


def test_integer_input_is_not_truncated():
    assert roc(np.array([2, 3, 4]), n=1).tolist() == [0.0, 0.5, 1 / 3]


@pytest.mark.parametrize("n", [3, 4])
def test_period_at_or_past_the_end_gives_zeros(n):
    assert roc(np.array([1.0, 2.0, 4.0]), n=n).tolist() == [0.0, 0.0, 0.0]


def test_input_is_not_modified():
    src = pd.Series([1.0, 2.0, 4.0])

    roc(src, n=1)

    assert src.tolist() == [1.0, 2.0, 4.0]
