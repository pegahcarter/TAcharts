import pandas as pd
import pytest

from ta_indicators.utils import group_candles


def candles(rows=9):
    return pd.DataFrame(
        {
            "date": [f"2019:01:01 {i:02d}:00:00" for i in range(rows)],
            "open": [10.0 + i for i in range(rows)],
            "high": [20.0 + i for i in range(rows)],
            "low": [5.0 - i for i in range(rows)],
            "close": [11.0 + i for i in range(rows)],
            "volume": [1.0] * rows,
        }
    )


def test_first_group_takes_open_high_low_volume_across_the_window():
    got = group_candles(candles(), n=4).iloc[0]

    assert got["date"] == "2019:01:01 00:00:00"
    assert got["open"] == 10.0
    assert got["high"] == 23.0
    assert got["low"] == 2.0
    assert got["volume"] == 4.0


def test_group_starts_every_n_candles():
    got = group_candles(candles(), n=4)

    assert got["date"].tolist() == ["2019:01:01 00:00:00", "2019:01:01 04:00:00"]


def test_interval_is_the_second_positional_argument():
    df = candles()

    assert group_candles(df, 4).equals(group_candles(df, n=4))


def test_missing_column_raises_key_error():
    with pytest.raises(KeyError, match="Column headers"):
        group_candles(candles().drop(columns="volume"), n=4)


def test_close_is_the_last_close_in_the_window():
    got = group_candles(candles(8), n=4)

    assert got["close"].tolist() == [14.0, 18.0]


def test_every_full_group_is_returned():
    assert len(group_candles(candles(8), n=4)) == 2


def test_candles_that_do_not_fill_a_group_are_dropped():
    got = group_candles(candles(10), n=4)

    assert got["date"].tolist() == ["2019:01:01 00:00:00", "2019:01:01 04:00:00"]
    assert got["close"].tolist() == [14.0, 18.0]


def test_fewer_candles_than_a_group_gives_no_rows():
    assert group_candles(candles(3), n=4).empty


def test_n_of_one_returns_every_candle():
    df = candles(5)

    got = group_candles(df, n=1)

    assert got["close"].tolist() == df["close"].tolist()
    assert got["volume"].tolist() == df["volume"].tolist()
