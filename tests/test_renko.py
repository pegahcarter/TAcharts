import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pytest

from TAcharts.indicators.renko import Renko


def test_readme_example_plots(btc):
    r = Renko(btc)
    r.set_brick_size(auto=True, atr_interval=2)
    r.build()
    r.plot()

    assert len(r.renko["price"]) > 1


def test_issue_19_timestamp_dates(btc):
    df = btc.copy()
    df["date"] = pd.to_datetime(df["date"], format="%Y:%m:%d %H:%M:%S")

    r = Renko(df)
    r.set_brick_size(auto=True, atr_interval=2)
    r.build()
    r.plot()


def test_issue_22_uppercase_columns_and_datetime_index(btc):
    df = btc.rename(columns=str.capitalize)
    df.index = pd.date_range("2022-04-01", periods=len(df), freq="5min")

    r = Renko(df)
    r.set_brick_size(auto=True, atr_interval=2)
    r.build()


def test_auto_brick_size_skips_warm_up(btc):
    r = Renko(btc)
    n = 14
    brick_size = r.set_brick_size(auto=True, atr_interval=n)

    tr = np.maximum.reduce(
        [
            btc["high"] - btc["low"],
            (btc["high"] - btc["close"].shift(1)).abs(),
            (btc["low"] - btc["close"].shift(1)).abs(),
        ]
    )
    expected = np.median(pd.Series(tr).rolling(n).mean()[n:])
    assert np.isclose(brick_size, expected)


def test_auto_brick_size_needs_more_rows_than_atr_interval():
    df = pd.DataFrame(
        {"date": [1, 2], "high": [2.0, 3.0], "low": [1.0, 2.0], "close": [1.5, 2.5]}
    )

    with pytest.raises(ValueError):
        Renko(df).set_brick_size(auto=True, atr_interval=2)

def test_does_not_modify_callers_df(btc):
    original = btc.copy()

    Renko(btc)

    pd.testing.assert_frame_equal(btc, original)


def test_signal_indices_drawn_on_chart(btc):
    r = Renko(btc)
    r.set_brick_size(brick_size=500, auto=False)
    r.build()
    r.plot(signal_indices=[3])

    ax = plt.gcf().axes[0]
    assert any(list(line.get_xdata()) == [3, 3] for line in ax.lines)


def test_interval_groups_candles(btc):
    r = Renko(btc, interval=4)

    assert r.df["high"].iat[0] == btc["high"].iloc[:4].max()
    assert r.df["volume"].iat[0] == btc["volume"].iloc[:4].sum()


def bricks(closes, brick_size=10):
    df = pd.DataFrame(
        {
            "date": pd.date_range("2022-01-01", periods=len(closes), freq="h"),
            "open": closes,
            "high": closes,
            "low": closes,
            "close": closes,
        }
    )
    r = Renko(df)
    r.set_brick_size(brick_size=brick_size, auto=False)
    return r.build()


def test_partial_move_down_does_not_paint_brick():
    # 85 is 1.5 bricks below 100: one brick to 90, not two to 80
    assert bricks([100.0, 85.0])["price"] == [100.0, 90.0]


def test_reversal_needs_two_full_bricks():
    renko = bricks([100.0, 120.0, 105.0, 95.0, 80.0])

    assert renko["price"] == [100.0, 110.0, 120.0, 100.0, 90.0, 80.0]
    # 105 is only 1.5 bricks below the 120 top; the reversal waits for 95
    assert renko["index"] == [0, 1, 1, 3, 4, 4]
