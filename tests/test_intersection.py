import pytest

from ta_indicators.utils import intersection


def test_crossing_lines_meet_at_the_expected_point():
    # A rises 0 -> 2 and B falls 2 -> 0 over one step
    assert intersection(0, 2, 2, 0) == pytest.approx((0.5, 1.0))


def test_offset_lines():
    # A: y = x, B: y = 3 - x
    assert intersection(0, 1, 3, 2) == pytest.approx((1.5, 1.5))


def test_point_lies_on_both_lines():
    a0, a1, b0, b1 = 4.0, 1.0, 0.5, 3.5

    x, y = intersection(a0, a1, b0, b1)

    assert y == pytest.approx((a1 - a0) * x + a0)
    assert y == pytest.approx((b1 - b0) * x + b0)


def test_parallel_lines_have_no_intersection():
    with pytest.raises(ZeroDivisionError):
        intersection(0, 1, 2, 3)
