# TAcharts 1.0.0
### By: Carter Carlson
##### Contributors: [@juanfrcaliz](https://github.com/juanfrcaliz), [@rnarciso](https://github.com/rnarciso), [@t3ch9](https://github.com/t3ch9)

[![tests](https://github.com/pegahcarter/TAcharts/actions/workflows/tests.yml/badge.svg)](https://github.com/pegahcarter/TAcharts/actions/workflows/tests.yml)
[![PyPI](https://img.shields.io/pypi/v/TAcharts)](https://pypi.org/project/TAcharts/)
[![Python versions](https://img.shields.io/pypi/pyversions/TAcharts)](https://pypi.org/project/TAcharts/)
[![License: MIT](https://img.shields.io/github/license/pegahcarter/TAcharts)](https://github.com/pegahcarter/TAcharts/blob/master/LICENSE)

This repository provides technical tools to analyze OHLCV data, along with several
TA chart functionalities.  Most indicator functions are written in numpy; `sdev` calls
pandas.  [Benchmarks](#benchmarks) compares `sma`, `rolling`, `ema`, `sdev`, `atr`, `roc`,
`rsi` and `macd` with their pandas equivalents: all but `sdev` are faster, both on the
bundled data and at 1,000,000 rows.

### Install
```bash
pip install TAcharts
```
TAcharts needs Python 3.9 or later and installs pandas, numpy and matplotlib with it.

### Quick start
```python
from TAcharts.utils.ohlcv import OHLCV
from TAcharts.indicators import sma, rsi, macd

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

Most indicators take a `pd.Series` or an array (`cmf` takes the DataFrame). Some
return a `pd.Series` on the same index and others a numpy array, so assign the result
to a column of a default-indexed DataFrame, as above, or wrap it in `np.asarray`.
`Bollinger`, `Ichimoku` and `Renko` also draw charts: see [How it works](#how-it-works).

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
`OHLCV` downloads the sample CSVs on first use and caches them in `~/.cache/TAcharts/ohlcv` (or `$XDG_CACHE_HOME/TAcharts/ohlcv`).

```python
# NOTE: we are using 1-hour BTC OHLCV data from 2019:01:01 00:00:00 to 2019:11:28 23:00:00
from TAcharts.utils.ohlcv import OHLCV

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
from TAcharts.indicators.bollinger import Bollinger

b = Bollinger(df)
b.build(n=20, ndev=2)

b.plot()
```

![bollinger](https://raw.githubusercontent.com/pegahcarter/TAcharts/master/img/bollinger.PNG)

#### Ichimoku
```python
from TAcharts.indicators.ichimoku import Ichimoku

i = Ichimoku(df)
i.build(20, 60, 120, 30)

i.plot()
```

![ichimoku](https://raw.githubusercontent.com/pegahcarter/TAcharts/master/img/ichimoku.PNG)


#### Renko
```python
from TAcharts.indicators.renko import Renko

r = Renko(df)
r.set_brick_size(auto=True, atr_interval=2)
r.build()

r.plot()
```

![renko](https://raw.githubusercontent.com/pegahcarter/TAcharts/master/img/renko.PNG)

---

#### wrappers
* `@args_to_dtype(dtype)`: Convert the first positional argument (the data) to a specific
  data type.  Later positional arguments, such as window lengths, are left as they are.

  ```python
  from TAcharts.wrappers import args_to_dtype

  # Example: `src` is converted to a list
  @args_to_dtype(list)
  def indicator(src, n=2):
      pass
  ```

* `@pd_series_to_np_array`: Convert each `pd.Series` argument to an `np.array`, with `NaN` filled as `0`.  If the first argument is a `pd.Series` and the result has one value per row, the result is returned as a `pd.Series` on the same index.  A numeric Series without `NaN` is passed without a copy, so the function must not write into the array.  On an identity function, whose result the wrapper has to copy because it is the input, a call costs about 9 µs on a 7,940-row series, against 3 µs for `@args_to_dtype(np.array)` (see [Benchmarks](#benchmarks)).

  ```python
  from TAcharts.wrappers import pd_series_to_np_array

  # Example: `high`, `low`, and `close` are all converted into `np.array` data types
  @pd_series_to_np_array
  def atr(high, low, close, n=14):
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
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/pegahcarter/TAcharts/master/benchmarks/img/btc-dark.svg">
  <img alt="TAcharts vs pandas on btc.csv (7,940 rows), median time per call" src="https://raw.githubusercontent.com/pegahcarter/TAcharts/master/benchmarks/img/btc-light.svg">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/pegahcarter/TAcharts/master/benchmarks/img/synthetic-dark.svg">
  <img alt="TAcharts vs pandas on a 1,000,000-row synthetic series, median time per call" src="https://raw.githubusercontent.com/pegahcarter/TAcharts/master/benchmarks/img/synthetic-light.svg">
</picture>

<details>
<summary>Exact times (a ratio below 1 means TAcharts is faster)</summary>

btc.csv (7,940 rows), median time per call:

| function | TAcharts | pandas | TAcharts / pandas |
|---|---:|---:|---:|
| sma | 35.5 µs | 69.9 µs | 0.51x |
| rolling sum | 32.7 µs | 69.6 µs | 0.47x |
| rolling mean | 34.9 µs | 70.2 µs | 0.50x |
| rolling max | 51.6 µs | 101 µs | 0.51x |
| rolling min | 51.4 µs | 97.7 µs | 0.53x |
| ema | 49.7 µs | 56.4 µs | 0.88x |
| sdev | 114 µs | 110 µs | 1.03x |
| atr | 78.7 µs | 259 µs | 0.30x |
| roc | 13.1 µs | 66.5 µs | 0.20x |
| rsi | 151 µs | 228 µs | 0.66x |
| macd | 115 µs | 156 µs | 0.74x |

1,000,000 rows, median time per call:

| function | TAcharts | pandas | TAcharts / pandas |
|---|---:|---:|---:|
| sma | 5.76 ms | 9.59 ms | 0.60x |
| rolling sum | 5.26 ms | 9.53 ms | 0.55x |
| rolling mean | 5.58 ms | 9.56 ms | 0.58x |
| rolling max | 14.4 ms | 21.1 ms | 0.68x |
| rolling min | 9.11 ms | 20 ms | 0.45x |
| ema | 4.38 ms | 8.03 ms | 0.55x |
| sdev | 15.4 ms | 15.5 ms | 1.00x |
| atr | 18.1 ms | 21.3 ms | 0.85x |
| roc | 1.11 ms | 1.55 ms | 0.71x |
| rsi | 13.4 ms | 26.7 ms | 0.50x |
| macd | 10.1 ms | 11.7 ms | 0.86x |

</details>

Wrapper overhead on `close` as a pd.Series, median time per call:

| call | btc.csv (7,940 rows) | 1,000,000 rows |
|---|---:|---:|
| `@pd_series_to_np_array` (identity function) | 8.89 µs | 262 µs |
| `@args_to_dtype(np.array)` (identity function) | 3.42 µs | 242 µs |
| `sma(series)` | 35.4 µs | 4.03 ms |
| `sma.__wrapped__(ndarray)` (no conversion) | 26.8 µs | 3.57 ms |

What the numbers show:
* `rolling(fn="sum")` and `rolling(fn="mean")`, and `sma` built on them, use a numpy
  cumulative sum and are about 2x faster than pandas on `btc.csv` and 1.7x to 1.8x
  faster at 1,000,000 rows.  `atr`, which also uses it, is 3.3x and 1.2x faster.
* `rolling` max and min take each window's extreme from one prefix and one suffix scan
  over blocks of `n` (van Herk/Gil-Werman), which is O(n) whatever the window.  They are
  about 2x faster on `btc.csv` and 1.5x to 2.2x faster at 1,000,000 rows.
* `ema`, `rsi` and `macd` solve the smoothing recurrence in blocks of numpy operations.
  `ema` is 1.1x faster on `btc.csv` and 1.8x faster at 1,000,000 rows, `rsi` 1.5x and
  2x, and `macd` 1.35x and 1.16x.  `ema` still passes input that holds `NaN` or `inf`
  to pandas, because pandas skips `NaN` when it weights the average.
* `roc` is 5x faster on `btc.csv` and 1.4x faster at 1,000,000 rows.
* `sdev` still calls pandas and runs at its speed.  A numpy version built from
  cumulative sums was no faster at 1,000,000 rows, so it was not kept.
* `@pd_series_to_np_array` passes a Series without `NaN` to the function without
  copying it.  The identity function returns its input, so the wrapper copies the
  result before wrapping it, and at 1,000,000 rows that copy is most of the 262 µs.
  For `sma`, the conversion and re-wrapping take about a quarter of the call on
  `btc.csv` and about a tenth at 1,000,000 rows.

Times from a second run were within 15% of these on every row but one: `rolling` max at
1,000,000 rows took 14.4 ms above and 7.7 ms in the second run.  At 1,000,000 rows a
call's time also depends on what ran before it in the same process: `sma(series)`
measures 4.0 ms in the wrapper table but 5.8 ms as the first row of the 1,000,000-row
times.

---

### Running tests
```bash
pip install -r requirements.txt
pytest
```
