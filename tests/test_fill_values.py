import pandas as pd

from ta_indicators.utils import fill_values


def test_interval_samples_per_gap_then_last_average():
    got = fill_values([1.0, 2.0, 3.0], 4)

    assert got == [1.0, 1.25, 1.5, 1.75, 2.0, 2.25, 2.5, 2.75, 3.0]


def test_series_input():
    got = fill_values(pd.Series([4.0, 2.0], index=[10, 20]), 2)

    assert got == [4.0, 3.0, 2.0]


def test_single_average_is_returned_as_is():
    assert fill_values([5.0], 4) == [5.0]
