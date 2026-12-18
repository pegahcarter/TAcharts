# TA-Indicators 1.0.1
### By: Carter Carlson
##### Contributors: [@juanfrcaliz](https://github.com/juanfrcaliz), [@rnarciso](https://github.com/rnarciso), [@t3ch9](https://github.com/t3ch9)

[![tests](https://github.com/pegahcarter/ta-indicators/actions/workflows/tests.yml/badge.svg)](https://github.com/pegahcarter/ta-indicators/actions/workflows/tests.yml)
[![PyPI](https://img.shields.io/pypi/v/ta-indicators)](https://pypi.org/project/ta-indicators/)
[![Python versions](https://img.shields.io/pypi/pyversions/ta-indicators)](https://pypi.org/project/ta-indicators/)
[![License: MIT](https://img.shields.io/github/license/pegahcarter/ta-indicators)](https://github.com/pegahcarter/ta-indicators/blob/master/LICENSE)
[![Stars](https://img.shields.io/github/stars/pegahcarter/ta-indicators?style=flat)](https://github.com/pegahcarter/ta-indicators/stargazers)
[![Forks](https://img.shields.io/github/forks/pegahcarter/ta-indicators?style=flat)](https://github.com/pegahcarter/ta-indicators/network/members)

This repository provides technical tools to analyze OHLCV data, along with several
TA chart functionalities.  Most indicator functions are written in numpy; `sdev` calls
pandas.  [Benchmarks](#benchmarks) compares `sma`, `rolling`, `ema`, `sdev`, `atr`, `roc`,
`rsi` and `macd` with their pandas equivalents: all but `ema` and `sdev` are faster on
the bundled data, and all but `sdev` at 1,000,000 rows, where `sdev` matches pandas.
`ema` is within 5% of pandas on the bundled data.

### Install
```bash
pip install ta-indicators
```
The package is `ta-indicators` on PyPI and is imported as `ta_indicators`. It needs Python 3.9 or later and installs
pandas, numpy and matplotlib with it. Releases before 1.0.0 were published as `TAcharts` and imported as `TAcharts`.

### Quick start
```python
from ta_indicators.utils.ohlcv import OHLCV
from ta_indicators.indicators import sma, rsi, macd

df = OHLCV().btc  # 1-hour BTC candles, downloaded on first use

df["sma20"] = sma(df["close"], n=20)
df["rsi14"] = rsi(df["close"], n=14)
df["macd"] = macd(df["close"])

df[["date", "close", "sma20", "rsi14", "macd"]].tail(3)
```

|      | date                | close   | sma20   | rsi14 | macd  |
|------|---------------------|--------:|--------:|------:|------:|
| 7937 | 2019:11:28 21:00:00 | 7488.05 | 7504.84 | 51.49 | 10.00 |
| 7938 | 2019:11:28 22:00:00 | 7472.41 | 7502.91 | 49.86 |  8.19 |
| 7939 | 2019:11:28 23:00:00 | 7461.79 | 7500.57 | 48.73 |  5.96 |

A `pd.Series` in gives a `pd.Series` on the same index, and an array gives an array,
so the results line up with `df` whatever its index.  `cmf` takes the DataFrame and
returns a `pd.Series` on its index.  `Bollinger`, `Ichimoku` and `Renko` also draw
charts: see [How it works](#how-it-works).

---

### Methods
#### Indicators With Chart Functionality
* `Bollinger(df=None, filename=None, interval=None)`: Bollinger Bands
* `Ichimoku(df=None, filename=None, interval=None)`: Ichimoku Cloud
* `Renko(df=None, filename=None, interval=None)`: Renko Chart

Each takes a DataFrame `df` or a CSV `filename` relative to the working directory.
With neither, it loads the 1-hour BTC data that `OHLCV` provides. `interval` groups
that many candles into one.


#### Indicators Without Chart Functionality
* `atr(high, low, close, n=14)`: average true range from candlestick data
* `cmf(df, n=2)`: Chaikin Money Flow of an OHLCV dataset
* `double_smooth(src, slow=25, fast=13)`: The smoothed value of two EMAs
* `ema(src, n=2)`: exponential moving average for a list of `src` across `n` periods
* `macd(src, slow=25, fast=13)`: moving average convergence/divergence of `src`
* `mmo(src, n=2)`: Murrey Math oscillator of `src`
* `roc(src, n=2)`: rate of change of `src` across `n` periods
* `rolling(src, n=2, fn=None, axis=1)`: rolling `sum`, `mean`, `max`, or `min` of `src` across `n` periods (`axis` is unused)
* `rsi(src, n=2)`: relative strength index of `src` across `n` periods
* `sdev(src, n=2)`: standard deviation across n periods
* `sma(src, n=2)`: simple moving average of `src` across `n` periods
* `td_sequential(src, n=2)`: TD sequential of `src` across `n` periods
* `tsi(src, slow=25, fast=13)`: true strength indicator


#### utils
* `area_between(line1, line2)`: find the area between line1 and line2
* `crossover(x1, x2)`: find all instances of intersections between two lines
* `draw_candlesticks(ax, df)`: add candlestick visuals to a matplotlib chart
* `fill_values(averages, interval)`: Fill missing values with evenly spaced samples,
  `interval` per gap between averages.
  * Example: You're using 15-min candlestick data to find the 1-hour moving average
  and want a value at every 15-min mark, and not every 1-hour mark.
* `group_candles(df, n=4)`: combine candles so instead of needing a different
  dataset for each time interval, you can form time intervals using more precise
  data.  Trailing candles that do not fill a group are dropped.
  * Example: you have 15-min candlestick data but want to test a strategy based
  on 1-hour candlestick data (`n=4`).
* `intersection(a0, a1, b0, b1)`: find the intersection coordinates between vector
  A and vector B
* `parse_dates(dates)`: convert dates to datetimes, accepting the `YYYY:MM:DD HH:MM:SS`
  format of the bundled OHLCV CSVs

---

### How it works
#### Create your DataFrame
`OHLCV` downloads the sample CSVs on first use and caches them in `~/.cache/ta_indicators/ohlcv` (or `$XDG_CACHE_HOME/ta_indicators/ohlcv`).

```python
# NOTE: we are using 1-hour BTC OHLCV data from 2019:01:01 00:00:00 to 2019:11:28 23:00:00
from ta_indicators.utils.ohlcv import OHLCV

df = OHLCV().btc

df.head()
```

|   | date                | open    | high    | low     | close   | volume     |
|---|---------------------|--------:|--------:|--------:|--------:|-----------:|
| 0 | 2019:01:01 00:00:00 | 3699.95 | 3713.93 | 3697.00 | 3703.56 | 660.279771 |
| 1 | 2019:01:01 01:00:00 | 3703.63 | 3726.64 | 3703.34 | 3713.83 | 823.625491 |
| 2 | 2019:01:01 02:00:00 | 3714.19 | 3731.19 | 3707.00 | 3716.70 | 887.101362 |
| 3 | 2019:01:01 03:00:00 | 3716.98 | 3732.00 | 3696.14 | 3699.95 | 955.879034 |
| 4 | 2019:01:01 04:00:00 | 3699.96 | 3717.11 | 3698.00 | 3713.07 | 534.113945 |


#### Bollinger Bands
```python
from ta_indicators.indicators.bollinger import Bollinger

b = Bollinger(df)
b.build(n=20, ndev=2)

b.plot()
```

![bollinger](https://raw.githubusercontent.com/pegahcarter/ta-indicators/master/img/bollinger.PNG)

#### Ichimoku
```python
from ta_indicators.indicators.ichimoku import Ichimoku

i = Ichimoku(df)
i.build(20, 60, 120, 30)

i.plot()
```

![ichimoku](https://raw.githubusercontent.com/pegahcarter/ta-indicators/master/img/ichimoku.PNG)


#### Renko
```python
from ta_indicators.indicators.renko import Renko

r = Renko(df)
r.set_brick_size(auto=True, atr_interval=2)
r.build()

r.plot()
```

![renko](https://raw.githubusercontent.com/pegahcarter/ta-indicators/master/img/renko.PNG)

---

#### wrappers
* `@args_to_dtype(dtype)`: Convert the first positional argument (the data) to a specific
  data type.  Later positional arguments, such as window lengths, are left as they are.

  ```python
  from ta_indicators.wrappers import args_to_dtype

  # Example: `src` is converted to a list
  @args_to_dtype(list)
  def indicator(src, n=2):
      pass
  ```

* `@pd_series_to_np_array`: Convert each `pd.Series` argument to an `np.array`, with `NaN` filled as `0`.  If the first argument is a `pd.Series` and the result has one value per row, the result is returned as a `pd.Series` on the same index.  A numeric Series without `NaN` is passed without a copy, so the function must not write into the array.  On an identity function, whose result the wrapper has to copy because it is the input, a call costs about 10 µs on a 7,940-row series, against 4 µs for `@args_to_dtype(np.array)` (see [Benchmarks](#benchmarks)).

  ```python
  from ta_indicators.wrappers import pd_series_to_np_array

  # Example: `high`, `low`, and `close` are all converted into `np.array` data types
  @pd_series_to_np_array
  def atr(high, low, close, n=14):
      pass
  ```

* `@series_in_series_out`: Return the result as a `pd.Series` on the index of the first
  argument when that is a `pd.Series` or DataFrame and the result has one value per row,
  and as an `np.array` otherwise.  Arguments are passed through unchanged, so `NaN` is not
  filled as `@pd_series_to_np_array` does.  `ema`, `rsi`, `sdev`, `macd`, `double_smooth`,
  `tsi` and `cmf` use it.

  ```python
  from ta_indicators.wrappers import series_in_series_out

  # Example: `ema(series)` is a `pd.Series` on the index of `series`
  @series_in_series_out
  def ema(src, n=2):
      pass
  ```

---

### Benchmarks
`benchmarks/benchmark.py` times each indicator against its pandas equivalent, on the
bundled `ohlcv/btc.csv` and on a 1,000,000-row synthetic random walk. Before timing a
pair it checks that both return the same values wherever both are defined. Each time
is the median of 7 `timeit` repeats. To rerun it:

```bash
pip install -r requirements.txt
python benchmarks/benchmark.py --charts benchmarks/img
```

`--rows` sets the size of the synthetic series, `--repeat` the number of repeats, and
`--charts` writes the charts below from the same run. The results are from an Intel Core
Ultra 7 355 on Linux 7.0 with Python 3.14.4, pandas 3.1.2, numpy 2.5.5 and matplotlib
3.11.2. In each row the longer bar is the slower call.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/pegahcarter/ta-indicators/master/benchmarks/img/btc-dark.svg">
  <img alt="ta_indicators vs pandas on btc.csv (7,940 rows), median time per call" src="https://raw.githubusercontent.com/pegahcarter/ta-indicators/master/benchmarks/img/btc-light.svg">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/pegahcarter/ta-indicators/master/benchmarks/img/synthetic-dark.svg">
  <img alt="ta_indicators vs pandas on a 1,000,000-row synthetic series, median time per call" src="https://raw.githubusercontent.com/pegahcarter/ta-indicators/master/benchmarks/img/synthetic-light.svg">
</picture>

<details>
<summary>Exact times (a ratio below 1 means ta_indicators is faster)</summary>

btc.csv (7,940 rows), median time per call:

| function | ta_indicators | pandas | ta_indicators / pandas |
|---|---:|---:|---:|
| sma | 39.7 µs | 77.6 µs | 0.51x |
| rolling sum | 36.5 µs | 77.3 µs | 0.47x |
| rolling mean | 39.2 µs | 78.1 µs | 0.50x |
| rolling max | 57.2 µs | 113 µs | 0.51x |
| rolling min | 57.1 µs | 111 µs | 0.51x |
| ema | 66.4 µs | 63.2 µs | 1.05x |
| sdev | 124 µs | 122 µs | 1.01x |
| atr | 85.4 µs | 286 µs | 0.30x |
| roc | 15 µs | 66.9 µs | 0.22x |
| rsi | 148 µs | 226 µs | 0.65x |
| macd | 119 µs | 160 µs | 0.74x |

1,000,000 rows, median time per call:

| function | ta_indicators | pandas | ta_indicators / pandas |
|---|---:|---:|---:|
| sma | 7.31 ms | 9.65 ms | 0.76x |
| rolling sum | 6.78 ms | 9.54 ms | 0.71x |
| rolling mean | 7.45 ms | 9.66 ms | 0.77x |
| rolling max | 8.9 ms | 21.4 ms | 0.42x |
| rolling min | 8.11 ms | 21 ms | 0.39x |
| ema | 2.91 ms | 9.58 ms | 0.30x |
| sdev | 16.8 ms | 16.9 ms | 1.00x |
| atr | 21.4 ms | 23.1 ms | 0.92x |
| roc | 1.45 ms | 1.75 ms | 0.83x |
| rsi | 10.8 ms | 28.5 ms | 0.38x |
| macd | 6.96 ms | 12.6 ms | 0.55x |

</details>

Wrapper overhead on `close` as a pd.Series, median time per call:

| call | btc.csv (7,940 rows) | 1,000,000 rows |
|---|---:|---:|
| `@pd_series_to_np_array` (identity function) | 9.57 µs | 267 µs |
| `@args_to_dtype(np.array)` (identity function) | 4.11 µs | 271 µs |
| `sma(series)` | 39.7 µs | 4.34 ms |
| `sma.__wrapped__(ndarray)` (no conversion) | 29.9 µs | 4.03 ms |

What the numbers show:
* `rolling(fn="sum")` and `rolling(fn="mean")`, and `sma` built on them, use a numpy
  cumulative sum and are about 2x faster than pandas on `btc.csv` and 1.3x to 1.4x
  faster at 1,000,000 rows.  `atr`, which also uses it, is 3.3x and 1.1x faster.
* `rolling` max and min take each window's extreme from one prefix and one suffix scan
  over blocks of `n` (van Herk/Gil-Werman), which is O(n) whatever the window.  They are
  about 2x faster on `btc.csv` and 2.4x to 2.6x faster at 1,000,000 rows.
* `ema`, `rsi` and `macd` solve the smoothing recurrence in blocks of numpy operations.
  `ema` is 1.05x slower than pandas on `btc.csv` and 3.3x faster at 1,000,000 rows,
  `rsi` is 1.5x and 2.6x faster, and `macd` 1.35x and 1.8x.  `ema` returns a
  `pd.Series` on the input's index, as pandas' `ewm(...).mean()` does.  Building that
  Series added about 17 µs to a call that took 50 µs when it returned an array, which
  is the difference from pandas on `btc.csv`.  `ema` still passes input that holds `NaN`
  or `inf` to pandas, because pandas skips `NaN` when it weights the average.
* `roc` is 4.5x faster on `btc.csv` and 1.2x faster at 1,000,000 rows.
* `sdev` still calls pandas and runs at its speed.  A numpy version built from
  cumulative sums was no faster at 1,000,000 rows, so it was not kept.
* `@pd_series_to_np_array` passes a Series without `NaN` to the function without
  copying it.  The identity function returns its input, so the wrapper copies the
  result before wrapping it, and at 1,000,000 rows that copy is most of the 267 µs.
  For `sma`, the conversion and re-wrapping take about a quarter of the call on
  `btc.csv` and about 7% at 1,000,000 rows.

A second run matched these within 15% on every row except the ones below.  At
1,000,000 rows a call's time also depends on what ran before it in the same process:
`sma(series)` measures 4.3 ms in the wrapper table but 7.3 ms as the first row of the
1,000,000-row times.

| row | above | second run |
|---|---:|---:|
| rolling max and min, `btc.csv` | 57 µs | 93 µs |
| rolling max, 1,000,000 rows | 8.9 ms | 13.4 ms |
| rolling min, 1,000,000 rows | 8.11 ms | 13.5 ms |
| `sma`, 1,000,000 rows | 7.31 ms | 5.77 ms |
| rolling sum, 1,000,000 rows | 6.78 ms | 5.23 ms |
| rolling mean, 1,000,000 rows | 7.45 ms | 5.64 ms |
| `roc`, 1,000,000 rows | 1.45 ms | 1.08 ms |

---

### Running tests
```bash
pip install -r requirements.txt
pytest
```

`pytest` also runs the examples in the docstrings. To type-check, run
`pip install -e ".[typing]"` and then `mypy`.

---

### Contributing
See [CONTRIBUTING.md](CONTRIBUTING.md) for how to set up, what a new indicator needs and
how to write commits and pull requests.
