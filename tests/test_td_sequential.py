import numpy as np
import pandas as pd

from ta_indicators.indicators import td_sequential


def test_one_value_per_input_row():
    assert len(td_sequential(np.arange(10.0), n=2)) == 10


def test_first_n_values_are_zero():
    assert list(td_sequential(np.arange(10.0), n=3))[:3] == [0, 0, 0]


def test_monotonic_series_counts_up_by_one_per_row():
    assert list(td_sequential(np.arange(8.0), n=2)) == [0, 0, 1, 2, 3, 4, 5, 6]


def test_count_restarts_at_one_when_the_comparison_flips():
    # close[i-2] > close[i] flips from False to True at index 4
    src = np.array([1.0, 2.0, 3.0, 4.0, 2.0, 1.0, 0.0])

    got = list(td_sequential(src, n=2))

    assert got[:4] == [0, 0, 1, 2]
    assert got[4] == 1


def test_series_input_returns_a_series_on_the_same_index():
    s = pd.Series(np.arange(6.0), index=list("abcdef"))

    got = td_sequential(s, n=2)

    assert isinstance(got, pd.Series)
    assert got.index.tolist() == list("abcdef")
