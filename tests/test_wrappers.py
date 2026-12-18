import numpy as np
import pandas as pd

from ta_indicators.indicators.rolling import rolling
from ta_indicators.indicators.sma import sma
from ta_indicators.utils.crossover import crossover
from ta_indicators.wrappers import pd_series_to_np_array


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


def test_nan_in_one_argument_is_filled_without_touching_the_series():
    x1 = pd.Series([1.0, np.nan, 3.0])

    out = pd_series_to_np_array(lambda a, b: a + b)(x1, pd.Series([1.0, 1.0, 1.0]))

    assert out.tolist() == [2.0, 1.0, 4.0]
    assert np.isnan(x1[1])


def test_integer_series_keeps_its_dtype():
    out = rolling(pd.Series([1, 5, 2]), fn="max", n=2)

    assert out.dtype.kind == "i"
    assert out.tolist() == [0, 5, 5]


def test_result_that_is_the_input_is_copied():
    # The array passed to `fn` can share the Series' memory, so returning it must
    # not hand the caller a second Series on that memory
    src = pd.Series([1.0, 2.0, 3.0])

    out = pd_series_to_np_array(lambda a: a)(src)
    out.iloc[0] = 10.0

    assert src.tolist() == [1.0, 2.0, 3.0]
    assert not np.shares_memory(out.to_numpy(), src.to_numpy())


def test_result_allocated_by_fn_is_not_copied():
    made = []

    def fn(a):
        made.append(a * 2)
        return made[-1]

    out = pd_series_to_np_array(fn)(pd.Series([1.0, 2.0]))

    assert np.shares_memory(out.to_numpy(), made[0])
