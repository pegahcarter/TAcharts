import numpy as np
import pandas as pd
import pytest

from ta_indicators.utils import area_between


def test_lines_that_do_not_cross_give_the_trapezoid_area():
    # Gaps 2, 4, 3: trapezoids of 3 and 3.5
    assert area_between([3.0, 5.0, 4.0], [1.0, 1.0, 1.0]) == pytest.approx(6.5)


def test_order_of_lines_does_not_matter():
    line1, line2 = np.array([1.0, 4.0, 2.0]), np.array([2.0, 2.0, 2.0])

    assert area_between(line1, line2) == pytest.approx(area_between(line2, line1))


def test_crossing_areas_add_instead_of_cancelling():
    # Each segment crosses at its midpoint: two triangles of area 1/4
    got = area_between(pd.Series([1.0, -1.0, 1.0]), pd.Series([0.0, 0.0, 0.0]))

    assert got == pytest.approx(1.0)


def test_crossing_matches_fine_sampling():
    line1 = np.array([2.0, -1.0, 0.5, 3.0])
    line2 = np.zeros(4)

    x = np.linspace(0, 3, 300001)
    dense = np.abs(np.interp(x, range(4), line1 - line2))
    expected = ((dense[:-1] + dense[1:]) / 2 * np.diff(x)).sum()

    assert area_between(line1, line2) == pytest.approx(expected, rel=1e-6)


def test_touching_lines_have_zero_area():
    assert area_between([1.0, 1.0], [1.0, 1.0]) == 0.0
