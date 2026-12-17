from __future__ import annotations

from typing import Any, Callable, Sequence, TypeVar, Union

import numpy as np
import pandas as pd

# An indicator returns the kind of array it is given: a Series on the input's index,
# or an ndarray
Array = TypeVar("Array", pd.Series, np.ndarray)

# Anything an indicator can read one column of numbers from
ArrayLike = Union[Sequence[float], np.ndarray, pd.Series]

F = TypeVar("F", bound=Callable[..., Any])
