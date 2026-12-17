# Changelog

## Unreleased

### Breaking

* Every indicator returns a `pd.Series` on the input's index when given a `pd.Series`
  (or, for `cmf`, a DataFrame), and an `np.ndarray` otherwise. `cmf`, `double_smooth`,
  `ema`, `macd`, `rsi`, `sdev` and `tsi` returned arrays for a Series, and
  `td_sequential` returned a list for an array
  ([#46](https://github.com/pegahcarter/TAcharts/issues/46)). Code that indexes the
  result by position, such as `ema(close)[0]`, needs `.iloc` or `.to_numpy()` when the
  input is a Series with a non-default index.
* New `series_in_series_out` wrapper, which does this without filling `NaN`.
* `ema` on a Series builds its result Series, which takes about 17 µs: on `btc.csv` it is now
  1.05x the time of pandas instead of 0.88x, and 3.3x faster at 1,000,000 rows. The README
  benchmarks and charts are from a new run.

## 1.0.0

Changes since 0.0.29, the last release on PyPI.

### Breaking

* `fill_values` no longer takes the undefined `end` argument and keeps the last average.
* `args_to_dtype` converts only the first positional argument (the data). Later
  positional arguments, such as window lengths, are left as they are.
* `pd_series_to_np_array` converts each `pd.Series` argument on its own.
* `apply_across` raises `ValueError` when it gets no lists.
* `OHLCV` downloads the sample CSVs on first use and caches them in
  `~/.cache/TAcharts/ohlcv` (or `$XDG_CACHE_HOME/TAcharts/ohlcv`). `Renko` and the
  other charts load their default data through it.
* `area_between` returns the unsigned area and splits segments at crossings.

### Fixed

* `group_candles` takes `close` from the last candle of each group and keeps the final
  full group. It read the first candle of the next group and dropped the last group, so
  charts built with `interval` had the wrong close
  ([#43](https://github.com/pegahcarter/TAcharts/issues/43)).
* `roc` divides the n-period change, not the n-th order difference.
* `rolling` keeps the first full window of a rolling sum, and `rolling` and `rsi`
  return floats for integer input.
* `atr` computes the true range with `np.maximum.reduce`.
* `ichimoku` builds its lines from rolling max and min and extends dates safely.
* `renko` builds and plots from the stored close and brick size, and truncates the
  brick gap toward zero.
* The bundled OHLCV date format (`YYYY:MM:DD HH:MM:SS`) is parsed explicitly.
* Unused imports are gone, including the undeclared `requests`.

### Performance

* `rolling`, `sma`, `ema`, `rsi`, `roc`, `macd` and `atr` are computed in numpy and are
  faster than their pandas equivalents. `sdev` still calls pandas. See the README
  benchmarks.

### Packaging

* Relicensed under MIT. The repository held the GPLv3 text while the package metadata
  and PyPI declared MIT. The license is an SPDX expression, and the package metadata
  moved from `setup.py` to `pyproject.toml`, which requires setuptools 77 or later.
* The `ref` directory of third-party reference code is removed.
* The package is marked Production/Stable. The author is Carter Carlson, and the URL
  and README images point at `pegahcarter/TAcharts`.
* Dependency floors are set to versions with Python 3.9 wheels, and CI runs the tests on
  Python 3.9 to 3.15 and builds the package.
