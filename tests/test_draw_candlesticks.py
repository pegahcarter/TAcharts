import matplotlib.pyplot as plt
import pandas as pd

from ta_indicators.utils import draw_candlesticks


def frame():
    return pd.DataFrame(
        {
            "date": ["2019:01:01 00:00:00", "2019:01:01 01:00:00", "2019:01:01 02:00:00"],
            "open": [10.0, 12.0, 11.0],
            "high": [13.0, 14.0, 12.0],
            "low": [9.0, 10.0, 8.0],
            "close": [12.0, 11.0, 11.0],
        }
    )


def test_one_line_and_one_rectangle_per_candle():
    _, ax = plt.subplots()

    lines, patches = draw_candlesticks(ax, frame())

    assert len(lines) == len(patches) == 3


def test_up_candles_are_green_and_down_candles_red():
    _, ax = plt.subplots()

    _, patches = draw_candlesticks(ax, frame())

    # close above open, below open, equal to open
    assert [p.get_facecolor()[:3] for p in patches] == [
        (0.0, 0.5, 0.0), (1.0, 0.0, 0.0), (0.0, 0.5, 0.0)
    ]


def test_wick_spans_low_to_high_and_body_spans_open_to_close():
    _, ax = plt.subplots()

    lines, patches = draw_candlesticks(ax, frame())

    assert list(lines[0].get_ydata()) == [9.0, 13.0]
    assert (patches[0].get_y(), patches[0].get_height()) == (10.0, 2.0)
    assert (patches[1].get_y(), patches[1].get_height()) == (11.0, 1.0)


def test_rows_with_nan_are_skipped():
    df = frame()
    df.loc[1, "close"] = float("nan")
    _, ax = plt.subplots()

    lines, _ = draw_candlesticks(ax, df)

    assert len(lines) == 2


def test_does_not_modify_the_caller_frame():
    df = frame()
    _, ax = plt.subplots()

    draw_candlesticks(ax, df)

    assert df["date"].tolist() == frame()["date"].tolist()
