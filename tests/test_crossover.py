import numpy as np
import pandas as pd

from ta_indicators.utils import crossover


def test_indices_are_where_the_order_of_the_lines_flips():
    x1 = np.array([1.0, 2.0, 3.0, 2.0, 1.0])
    x2 = np.array([2.0, 2.5, 2.5, 2.5, 2.5])

    assert crossover(x1, x2).tolist() == [2, 3]


def test_lines_that_never_cross_give_no_indices():
    assert len(crossover(np.array([3.0, 4.0, 5.0]), np.array([1.0, 1.0, 1.0]))) == 0


def test_series_input_gives_the_same_indices():
    x1, x2 = [1.0, 3.0, 1.0], [2.0, 2.0, 2.0]

    assert crossover(pd.Series(x1), pd.Series(x2)).tolist() == crossover(np.array(x1), np.array(x2)).tolist()
