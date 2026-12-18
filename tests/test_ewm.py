import math

import numpy as np
import pytest

from ta_indicators.indicators._ewm import _ewm


def loop_ewm(u, alpha, y0):
    """ The recurrence one step at a time, as numpy scalars """
    y = np.float64(y0)
    out = []
    with np.errstate(all="ignore"):
        for x in u:
            y = (1 - alpha) * y + alpha * np.float64(x)
            out.append(y)
    return np.array(out)


@pytest.mark.parametrize("alpha", [1.0, 0.5, 1 / 14, 0.001])
@pytest.mark.parametrize(
    "u, y0",
    [
        ([1.0, 2.0, np.inf, 3.0, 4.0], 0.5),
        ([1.0, -np.inf, 3.0, np.inf, 4.0], 0.5),
        ([1.0, np.nan, 3.0], 0.5),
        ([1.0, 2.0, 3.0], np.inf),
        ([1.0, 2.0, 3.0], np.nan),
        ([np.inf, np.inf, 1.0], -np.inf),
        ([1e300, 2.0, -1e300], 1e300),
    ],
)
def test_follows_the_loop_through_non_finite_values(alpha, u, y0):
    expected = loop_ewm(u, alpha, y0)

    got = _ewm(u, alpha, y0)

    np.testing.assert_array_equal(np.isnan(got), np.isnan(expected))
    np.testing.assert_allclose(got, expected, rtol=1e-12)


def test_non_finite_value_after_many_blocks():
    # The cut-off carries must not drop an inf several blocks back
    u = np.ones(5_000)
    u[100] = np.inf

    got = _ewm(u, 1 / 14, 0.0)

    assert np.isfinite(got[:100]).all()
    assert (got[100:] == np.inf).all()


def test_matches_the_loop_on_long_series():
    rng = np.random.default_rng(5)
    u = np.abs(rng.normal(size=200_000))

    np.testing.assert_allclose(
        _ewm(u, 1 / 14, 0.3), loop_ewm(u, 1 / 14, 0.3), rtol=1e-12
    )
    assert math.isfinite(_ewm(u, 1 / 14, 0.3)[-1])
