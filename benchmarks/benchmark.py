#!/usr/bin/env python
"""Time TAcharts indicators against their pandas equivalents.

Run from the repository root:

    python benchmarks/benchmark.py

Parameters are passed by keyword: indicators decorated with `args_to_dtype`
convert every positional argument, including the window (issue #31).

Each pair is checked for matching values over the window where both are
defined before it is timed. Times are medians of per-call times from
`timeit`, and the output is a Markdown table.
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

from TAcharts.indicators.atr import atr
from TAcharts.indicators.ema import ema
from TAcharts.indicators.macd import macd
from TAcharts.indicators.roc import roc
from TAcharts.indicators.rolling import rolling
from TAcharts.indicators.rsi import rsi
from TAcharts.indicators.sdev import sdev
from TAcharts.indicators.sma import sma
from TAcharts.wrappers import args_to_dtype, pd_series_to_np_array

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
    # which is what TAcharts uses for the first candle.
    prev = close.shift(1)
    tr = pd.concat(
        [high - low, (high - prev).abs(), (low - prev).abs()], axis=1
    ).max(axis=1)
    return tr.rolling(n).mean()


def pandas_rsi(close, n):
    """Wilder RSI seeded the way TAcharts seeds it.

    TAcharts seeds up/down from the first n + 1 deltas divided by n, then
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
    """(name, TAcharts call, pandas call, first index both define)."""
    h, l, c = df["high"], df["low"], df["close"]

    def roll(fn):
        return lambda: rolling(c, n=N, fn=fn)

    return [
        ("sma", lambda: sma(c, n=N), lambda: c.rolling(N).mean(), N - 1),
        ("rolling sum", roll("sum"), lambda: c.rolling(N).sum(), N - 1),
        ("rolling mean", roll("mean"), lambda: c.rolling(N).mean(), N - 1),
        ("rolling max", roll("max"), lambda: c.rolling(N).max(), N - 1),
        ("rolling min", roll("min"), lambda: c.rolling(N).min(), N - 1),
        (
            "ema",
            lambda: ema(c, n=N),
            lambda: c.ewm(span=N, min_periods=1, adjust=False).mean(),
            0,
        ),
        ("sdev", lambda: sdev(c, n=N), lambda: c.rolling(N).std(), N - 1),
        (
            "atr",
            lambda: atr(h, l, c, n=N_ATR),
            lambda: pandas_atr(h, l, c, N_ATR),
            N_ATR - 1,
        ),
        ("roc", lambda: roc(c, n=N), lambda: c.pct_change(N), N),
        ("rsi", lambda: rsi(c, n=N_RSI), lambda: pandas_rsi(c, N_RSI), N_RSI - 1),
        (
            "macd",
            lambda: macd(c, slow=MACD_SLOW, fast=MACD_FAST),
            lambda: c.ewm(span=MACD_FAST, adjust=False).mean()
            - c.ewm(span=MACD_SLOW, adjust=False).mean(),
            0,
        ),
    ]


# Known differences between a TAcharts function and its pandas equivalent.
# While one exists it is reported under the table instead of raised; once the
# values match, the note stops printing and the pair is checked as usual.
ISSUES = "https://github.com/pegahcarter/TAcharts/issues/"
ZEROED_WINDOW = (
    f"zeroes index n - 1, the first full window ([#28]({ISSUES}28))"
)
NTH_ORDER_DIFF = (
    "uses the n-th order difference, not the change over n periods, so its "
    f"values differ from pct_change(n) ([#32]({ISSUES}32))"
)


def check(name, ta_fn, pd_fn, start):
    """Assert both agree from `start`, or return the known difference."""
    ta = np.asarray(ta_fn(), dtype=float)
    pdv = np.asarray(pd_fn(), dtype=float)
    assert ta.shape == pdv.shape, (name, ta.shape, pdv.shape)
    close = np.isclose(ta[start:], pdv[start:], rtol=1e-6, atol=1e-9)
    if close.all():
        return None
    if name == "roc":
        return NTH_ORDER_DIFF
    if (
        name in ("sma", "rolling sum", "atr")
        and ta[start] == 0
        and close[1:].all()
    ):
        return ZEROED_WINDOW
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


def machine():
    cpu = platform.processor() or platform.machine()
    try:
        with open("/proc/cpuinfo") as f:
            cpu = next(
                line.split(":", 1)[1].strip()
                for line in f
                if line.startswith("model name")
            )
    except (OSError, StopIteration):
        pass
    return (
        f"{cpu}, {platform.system()} {platform.release()}; "
        f"Python {platform.python_version()}, pandas {pd.__version__}, "
        f"numpy {np.__version__}, matplotlib {matplotlib.__version__}"
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--rows", type=int, default=1_000_000,
                        help="rows in the synthetic series (default 1000000)")
    parser.add_argument("--repeat", type=int, default=7,
                        help="timeit repeats per measurement (default 7)")
    args = parser.parse_args()

    datasets = [
        (f"btc.csv ({len(load_btc()):,} rows)", load_btc()),
        (f"synthetic ({args.rows:,} rows)", synthetic(args.rows)),
    ]

    print(machine())
    notes = {}
    marks = {}
    for label, df in datasets:
        print()
        print(f"{label}, median time per call:")
        print()
        print("| function | TAcharts | pandas | TAcharts / pandas |")
        print("|---|---:|---:|---:|")
        for name, ta_fn, pd_fn, start in cases(df):
            note = check(name, ta_fn, pd_fn, start)
            if note:
                notes.setdefault(note, set()).add(name)
                marks.setdefault(note, "\\*" * (len(marks) + 1))
            ta_t = median_time(ta_fn, args.repeat)
            pd_t = median_time(pd_fn, args.repeat)
            mark = f" {marks[note]}" if note else ""
            print(f"| {name}{mark} | {fmt(ta_t)} | {fmt(pd_t)} | {ta_t / pd_t:.2f}x |")

    for note, names in notes.items():
        print()
        print(f"{marks[note]} {', '.join(sorted(names))}: TAcharts {note}.")

    print()
    print("Wrapper overhead on `close` as a pd.Series, median time per call:")
    print()
    print("| call |"
          + "".join(f" {label} |" for label, _ in datasets))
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
            for _, df in datasets))


if __name__ == "__main__":
    main()
