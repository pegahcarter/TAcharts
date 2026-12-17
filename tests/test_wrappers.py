import numpy as np
import pandas as pd

from TAcharts.indicators.rolling import rolling
from TAcharts.indicators.sma import sma
from TAcharts.utils.crossover import crossover


def test_each_series_argument_is_converted_separately():
    x1 = pd.Series([1.0, 3.0, 1.0, 3.0])
    x2 = pd.Series([2.0, 2.0, 2.0, 2.0])

    assert crossover(x1, x2).tolist() == [1, 2, 3]


def test_all_zero_series_returns_series():
    # Regression for #16: an all-zero input used to skip re-wrapping
    out = sma(pd.Series([0.0, 0.0, 0.0]), 2)

    assert isinstance(out, pd.Series)


def test_result_keeps_input_index():
    src = pd.Series([1.0, 2.0, 3.0], index=[10, 11, 12])

    out = rolling(src, fn="max", n=2)

    assert out.index.tolist() == [10, 11, 12]
    assert out.tolist() == [0.0, 2.0, 3.0]


def test_nan_is_filled_with_zero():
    out = rolling(pd.Series([1.0, np.nan, 3.0]), fn="max", n=1)

    assert out.tolist() == [1.0, 0.0, 3.0]


def test_numpy_input_returns_numpy():
    out = sma(np.array([1.0, 2.0, 3.0]), 2)

    assert isinstance(out, np.ndarray)


def test_wrapped_function_keeps_name():
    assert sma.__name__ == "sma"
