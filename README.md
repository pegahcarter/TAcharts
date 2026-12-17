# TAcharts 0.0.30
### By: Carter Carlson
##### Contributors: [@juanfrcaliz](https://github.com/juanfrcaliz), [@rnarciso](https://github.com/rnarciso), [@t3ch9](https://github.com/t3ch9)



This repository provides technical tools to analyze OHLCV data, along with several
TA chart functionalities.  Some indicators are written directly in numpy and others
call pandas; [Benchmarks](#benchmarks) shows which are faster than their pandas
equivalents and which are slower.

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
* `group_candles(df, interval=4)`: combine candles so instead of needing a different
  dataset for each time interval, you can form time intervals using more precise
  data.
  * Example: you have 15-min candlestick data but want to test a strategy based
  on 1-hour candlestick data (`interval=4`).
* `intersection(a0, a1, b0, b1)`: find the intersection coordinates between vector
  A and vector B
* `parse_dates(dates)`: convert dates to datetimes, accepting the `YYYY:MM:DD HH:MM:SS`
  format of the bundled OHLCV CSVs

---

### How it works
#### Create your DataFrame
`OHLCV` downloads the sample CSVs on first use and caches them in `~/.cache/TAcharts/ohlcv` (or `$XDG_CACHE_HOME/TAcharts/ohlcv`).

```python
# NOTE: we are using 1-hour BTC OHLCV data from 2019.01.01 00:00:00 to 2019.12.31 23:00:00
from TAcharts.utils.ohlcv import OHLCV

df = OHLCV().btc

df.head()
```
&nbsp;  |  date | open |	high |	low	| close |	volume
--------|-------|------|-------|------|-------|--------  
0	  | 2019-01-01 00:00:00	| 3699.95 |	3713.93 |	3697.00 |	3703.56 |	660.279771
1	  | 2019-01-01 01:00:00	| 3703.63	| 3726.64	| 3703.34	| 3713.83 |	823.625491
2	  | 2019-01-01 02:00:00	| 3714.19	| 3731.19	| 3707.00	| 3716.70 |	887.101362
3	  | 2019-01-01 03:00:00	| 3716.98	| 3732.00	| 3696.14	| 3699.95 |	955.879034
4	  | 2019-01-01 04:00:00	| 3699.96	| 3717.11	| 3698.00	| 3713.07 |	534.113945


#### Bollinger Bands
```python
from TAcharts.indicators.bollinger import Bollinger

b = Bollinger(df)
b.build(n=20, ndev=2)

b.plot()
```

![bollinger](https://raw.githubusercontent.com/carlfarterson/TAcharts/master/img/bollinger.PNG)

#### Ichimoku
```python
from TAcharts.indicators.ichimoku import Ichimoku

i = Ichimoku(df)
i.build(20, 60, 120, 30)

i.plot()
```

![ichimoku](https://raw.githubusercontent.com/carlfarterson/TAcharts/master/img/ichimoku.PNG)


#### Renko
```python
from TAcharts.indicators.renko import Renko

r = Renko(df)
r.set_brick_size(auto=True, atr_interval=2)
r.build()

r.plot()
```

![renko](https://raw.githubusercontent.com/carlfarterson/TAcharts/master/img/renko.PNG)

---

#### wrappers
* `@args_to_dtype(dtype)`: Convert the first positional argument (the data) to a specific
  data type.  Later positional arguments, such as window lengths, are left as they are.

  ```python
  from TAcharts.wrappers import args_to_dtype

  # Example: `src` is converted to a list
  @args_to_dtype(list)
  def rsi(src, n=2):
      pass
  ```

* `@pd_series_to_np_array`: Convert each `pd.Series` argument to an `np.array`, with `NaN` filled as `0`.  If the first argument is a `pd.Series` and the result has one value per row, the result is returned as a `pd.Series` on the same index.  The NaN fill and the re-wrapping make it slower than `@args_to_dtype(np.array)`: about 21 µs against 4 µs per call on a 7,940-row series (see [Benchmarks](#benchmarks)).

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
| sma | 54.9 µs | 77.3 µs | 0.71x |
| rolling sum | 50.4 µs | 76.5 µs | 0.66x |
| rolling mean | 135 µs | 77.1 µs | 1.75x |
| rolling max | 211 µs | 112 µs | 1.88x |
| rolling min | 212 µs | 108 µs | 1.95x |
| ema | 66 µs | 62.8 µs | 1.05x |
| sdev | 125 µs | 122 µs | 1.03x |
| atr | 123 µs | 286 µs | 0.43x |
| roc | 34.6 µs | 67 µs | 0.52x |
| rsi | 3.38 ms | 227 µs | 14.90x |
| macd | 138 µs | 160 µs | 0.86x |

1,000,000 rows, median time per call:

| function | TAcharts | pandas | TAcharts / pandas |
|---|---:|---:|---:|
| sma | 6.4 ms | 9.61 ms | 0.67x |
| rolling sum | 6.11 ms | 9.52 ms | 0.64x |
| rolling mean | 16 ms | 9.65 ms | 1.65x |
| rolling max | 26 ms | 21 ms | 1.24x |
| rolling min | 26 ms | 20.9 ms | 1.25x |
| ema | 8.73 ms | 8.74 ms | 1.00x |
| sdev | 16.7 ms | 16.7 ms | 1.00x |
| atr | 18.1 ms | 22.5 ms | 0.80x |
| roc | 2.35 ms | 1.71 ms | 1.37x |
| rsi | 434 ms | 28.6 ms | 15.18x |
| macd | 12.8 ms | 12.7 ms | 1.00x |

</details>

Wrapper overhead on `close` as a pd.Series, median time per call:

| call | btc.csv (7,940 rows) | 1,000,000 rows |
|---|---:|---:|
| `@pd_series_to_np_array` (identity function) | 21.2 µs | 548 µs |
| `@args_to_dtype(np.array)` (identity function) | 3.93 µs | 273 µs |
| `sma(series)` | 54.9 µs | 4.65 ms |
| `sma.__wrapped__(ndarray)` (no conversion) | 29.4 µs | 3.94 ms |

What the numbers show:
* `rolling(fn="sum")`, and `sma` and `atr` built on it, use a numpy cumulative sum and
  are 1.2x to 2.3x faster than pandas.
* `rolling` mean, max and min use a strided numpy view and are 1.2x to 2x slower than
  pandas.
* `ema`, `sdev` and `macd` call pandas themselves and stay within about 15% of it.
* `roc` is about 2x faster on `btc.csv` but 1.4x slower at 1,000,000 rows, where most
  of the gap is the Series conversion shown in the wrapper table.
* `rsi` steps through the series in a Python loop and is about 15x slower.
* Converting a `pd.Series` in `@pd_series_to_np_array` takes about half of an `sma`
  call on `btc.csv`, and about 15% at 1,000,000 rows.

Times from two runs differed by at most 12% on every row. At 1,000,000 rows a call's
time also depends on what ran before it in the same process: `sma(series)` measures
4.7 ms in the wrapper table but 6.4 ms as the first row of the 1,000,000-row times.

---

### Running tests
```bash
pip install -r requirements.txt
pytest
```
