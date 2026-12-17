import numpy as np
import pandas as pd

from TAcharts.indicators.rsi import rsi


def test_integer_input_is_not_truncated():
    # Regression for #41
    ints = pd.Series([1, 3, 2, 5, 4, 6, 8, 7])

    out = rsi(ints, n=2)

    assert out.dtype == float
    np.testing.assert_allclose(out, rsi(ints.astype(float).tolist(), n=2))
    # The seed is the first n + 1 deltas, [2, -1, 3], each sum divided by n
    assert out[0] == 100 - 100 / (1 + 2.5 / 0.5)
