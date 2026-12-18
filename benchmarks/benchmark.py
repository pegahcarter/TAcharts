#!/usr/bin/env python
"""Time ta_indicators indicators against their pandas equivalents.

Run from the repository root:

    python benchmarks/benchmark.py

Each pair is checked for matching values over the window where both are
defined before it is timed. Times are medians of per-call times from
`timeit`, and the output is a Markdown table. With --charts, the same
results are also drawn as SVG bar charts (see charts.py).
"""
import argparse
import os
import platform
import statistics
import sys
import timeit

import matplotlib
import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import charts

from ta_indicators.indicators.atr import atr
from ta_indicators.indicators.ema import ema
from ta_indicators.indicators.macd import macd
from ta_indicators.indicators.roc import roc
from ta_indicators.indicators.rolling import rolling
from ta_indicators.indicators.rsi import rsi
from ta_indicators.indicators.sdev import sdev
from ta_indicators.indicators.sma import sma
from ta_indicators.wrappers import args_to_dtype, pd_series_to_np_array

N = 20
N_ATR = 14
N_RSI = 14
MACD_SLOW, MACD_FAST = 25, 13


def load_btc():
    return pd.read_csv(os.path.join(ROOT, "ohlcv", "btc.csv"))


def synthetic(rows, seed=0):
    """Random-walk OHLC data with strictly positive prices."""
    rng = np.random.default_rng(seed)
    close = 100 * np.exp(np.cumsum(rng.normal(0, 0.01, rows)))
    spread = close * rng.uniform(0, 0.01, rows)
    return pd.DataFrame(
        {"high": close + spread, "low": close - spread, "close": close}
    )


def pandas_atr(high, low, close, n):
    # The first row has no previous close; max(skipna) then picks high - low,
    # which is what ta_indicators uses for the first candle.
    prev = close.shift(1)
    tr = pd.concat(
        [high - low, (high - prev).abs(), (low - prev).abs()], axis=1
    ).max(axis=1)
    return tr.rolling(n).mean()


def pandas_rsi(close, n):
    """Wilder RSI seeded the way ta_indicators seeds it.

    ta_indicators seeds up/down from the first n + 1 deltas divided by n, then
    applies (prev * (n - 1) + x) / n from index n on, which is ewm with
    alpha = 1 / n and adjust=False started at the seed.
    """
    deltas = close.diff().to_numpy()[1:]
    seed = deltas[: n + 1]
    # Index n - 1 holds the seed; index i >= n steps with deltas[i - 1].
    gains = np.concatenate(
        [[seed[seed > 0].sum() / n], np.clip(deltas[n - 1 :], 0, None)]
    )
    losses = np.concatenate(
        [[-seed[seed < 0].sum() / n], np.clip(-deltas[n - 1 :], 0, None)]
    )
    up = pd.Series(gains).ewm(alpha=1 / n, adjust=False).mean().to_numpy()
    down = pd.Series(losses).ewm(alpha=1 / n, adjust=False).mean().to_numpy()
    out = np.full(len(close), np.nan)
    out[n - 1 :] = 100 - 100 / (1 + up / down)
    return out


def cases(df):
    """(name, pandas equivalent, ta_indicators call, pandas call, first index both
    define)."""
    h, l, c = df["high"], df["low"], df["close"]

    def roll(fn):
        return (
            f"rolling {fn}",
            f"vs rolling({N}).{fn}()",
            lambda: rolling(c, n=N, fn=fn),
            lambda: getattr(c.rolling(N), fn)(),
            N - 1,
        )

    return [
        ("sma", f"vs rolling({N}).mean()", lambda: sma(c, n=N),
         lambda: c.rolling(N).mean(), N - 1),
        roll("sum"),
        roll("mean"),
        roll("max"),
        roll("min"),
        ("ema", f"vs ewm(span={N}).mean()", lambda: ema(c, n=N),
         lambda: c.ewm(span=N, min_periods=1, adjust=False).mean(), 0),
        ("sdev", f"vs rolling({N}).std()", lambda: sdev(c, n=N),
         lambda: c.rolling(N).std(), N - 1),
        ("atr", f"vs true range + rolling({N_ATR}).mean()",
         lambda: atr(h, l, c, n=N_ATR),
         lambda: pandas_atr(h, l, c, N_ATR), N_ATR - 1),
        ("roc", f"vs pct_change({N})", lambda: roc(c, n=N),
         lambda: c.pct_change(N), N),
        ("rsi", f"vs ewm(alpha=1/{N_RSI}) gains and losses",
         lambda: rsi(c, n=N_RSI), lambda: pandas_rsi(c, N_RSI), N_RSI - 1),
        ("macd", f"vs ewm({MACD_FAST}) - ewm({MACD_SLOW})",
         lambda: macd(c, slow=MACD_SLOW, fast=MACD_FAST),
         lambda: c.ewm(span=MACD_FAST, adjust=False).mean()
         - c.ewm(span=MACD_SLOW, adjust=False).mean(), 0),
    ]


def check(name, ta_fn, pd_fn, start):
    """Assert both return the same values from index `start` on."""
    ta = np.asarray(ta_fn(), dtype=float)
    pdv = np.asarray(pd_fn(), dtype=float)
    assert ta.shape == pdv.shape, (name, ta.shape, pdv.shape)
    np.testing.assert_allclose(
        ta[start:], pdv[start:], rtol=1e-6, atol=1e-9, err_msg=name
    )


def median_time(fn, repeat):
    timer = timeit.Timer(fn)
    number, _ = timer.autorange()
    return statistics.median(t / number for t in timer.repeat(repeat, number))


def fmt(seconds):
    for unit, scale in (("s", 1), ("ms", 1e-3), ("µs", 1e-6)):
        if seconds >= scale:
            return f"{seconds / scale:.3g} {unit}"
    return f"{seconds / 1e-9:.3g} ns"


def identity(x):
    return x


def unwrapped_sma(close):
    arr = close.to_numpy()
    return lambda: sma.__wrapped__(arr, n=N)


def cpu_name():
    try:
        with open("/proc/cpuinfo") as f:
            return next(
                line.split(":", 1)[1].strip()
                for line in f
                if line.startswith("model name")
            )
    except (OSError, StopIteration):
        return platform.processor() or platform.machine()


def versions():
    return (
        f"Python {platform.python_version()}, pandas {pd.__version__}, "
        f"numpy {np.__version__}"
    )


def machine():
    return (
        f"{cpu_name()}, {platform.system()} {platform.release()}; "
        f"{versions()}, matplotlib {matplotlib.__version__}"
    )


def dataset_label(name, df, sep=None):
    """'btc.csv (7,940 rows)', 'btc.csv · 7,940 rows', or just the row count
    for a dataset without a name."""
    rows = f"{len(df):,} rows"
    if name is None:
        return rows
    return f"{name}{sep}{rows}" if sep else f"{name} ({rows})"


def write_charts(directory, slug, title, results, repeat):
    os.makedirs(directory, exist_ok=True)
    repeats = f"{repeat} timeit repeat{'' if repeat == 1 else 's'}"
    footer = f"Median of {repeats} · {versions()} · {cpu_name()}"
    for theme in charts.THEMES:
        path = os.path.join(directory, f"{slug}-{theme}.svg")
        with open(path, "w", encoding="utf-8") as f:
            f.write(charts.render(title, results, footer, fmt, theme))


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--rows", type=int, default=1_000_000,
                        help="rows in the synthetic series (default 1000000)")
    parser.add_argument("--repeat", type=int, default=7,
                        help="timeit repeats per measurement (default 7)")
    parser.add_argument("--charts", metavar="DIR",
                        help="also write <dataset>-light.svg and "
                             "<dataset>-dark.svg bar charts to DIR")
    args = parser.parse_args()

    btc = load_btc()
    datasets = [
        ("btc", "btc.csv", btc),
        ("synthetic", None, synthetic(args.rows)),
    ]

    print(machine())
    for slug, name, df in datasets:
        label = dataset_label(name, df)
        print()
        print(f"{label}, median time per call:")
        print()
        print("| function | ta_indicators | pandas | ta_indicators / pandas |")
        print("|---|---:|---:|---:|")
        results = []
        for fn_name, description, ta_fn, pd_fn, start in cases(df):
            check(fn_name, ta_fn, pd_fn, start)
            ta_t = median_time(ta_fn, args.repeat)
            pd_t = median_time(pd_fn, args.repeat)
            results.append((fn_name, description, ta_t, pd_t))
            print(f"| {fn_name} | {fmt(ta_t)} | {fmt(pd_t)} | {ta_t / pd_t:.2f}x |")
        if args.charts:
            write_charts(args.charts, slug, dataset_label(name, df, " · "),
                         results, args.repeat)

    print()
    print("Wrapper overhead on `close` as a pd.Series, median time per call:")
    print()
    print("| call |"
          + "".join(f" {dataset_label(name, df)} |" for _, name, df in datasets))
    print("|---|" + "---:|" * len(datasets))
    via_series_wrapper = pd_series_to_np_array(identity)
    via_args_to_dtype = args_to_dtype(np.array)(identity)
    wrapper_rows = [
        ("`@pd_series_to_np_array` (identity function)",
         lambda c: (lambda: via_series_wrapper(c))),
        ("`@args_to_dtype(np.array)` (identity function)",
         lambda c: (lambda: via_args_to_dtype(c))),
        ("`sma(series)`", lambda c: (lambda: sma(c, n=N))),
        ("`sma.__wrapped__(ndarray)` (no conversion)", unwrapped_sma),
    ]
    for name, make in wrapper_rows:
        print(f"| {name} |" + "".join(
            f" {fmt(median_time(make(df['close']), args.repeat))} |"
            for _, _, df in datasets))


if __name__ == "__main__":
    main()
