import numpy as np
import pandas as pd
import pytest

from ta_indicators.utils import apply_across


def test_applies_fn_at_each_index():
    got = apply_across(np.array([1.0, 5.0]), np.array([3.0, 4.0]), fn="max")

    assert got.tolist() == [3.0, 5.0]


def test_series_input_keeps_index():
    a = pd.Series([1.0, 5.0], index=[10, 11])

    got = apply_across(a, pd.Series([3.0, 4.0]), fn="min")

    assert got.tolist() == [1.0, 4.0]
    assert got.index.tolist() == [10, 11]


def test_no_lists_raises_value_error():
    with pytest.raises(ValueError, match="at least one"):
        apply_across(fn="max")


def test_no_fn_raises_value_error():
    with pytest.raises(ValueError, match="function name"):
        apply_across(np.array([1.0]))
