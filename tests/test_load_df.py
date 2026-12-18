import pandas as pd
import pytest

from ta_indicators.indicators.bollinger import Bollinger
from ta_indicators.indicators.ichimoku import Ichimoku
from ta_indicators.indicators.renko import Renko

CHARTS = pytest.mark.parametrize("chart", [Bollinger, Ichimoku, Renko])


@CHARTS
def test_without_df_loads_bundled_btc(chart, cache, btc):
    df = chart().df

    assert df["close"].tolist() == btc["close"].tolist()


@CHARTS
def test_filename_is_read_from_working_directory(chart, btc, tmp_path, monkeypatch):
    btc.head(200).to_csv(tmp_path / "candles.csv", index=False)
    monkeypatch.chdir(tmp_path)

    df = chart(filename="candles.csv").df

    assert df["close"].tolist() == btc["close"].head(200).tolist()


@CHARTS
def test_uppercase_headers_are_lowercased_on_a_copy(chart, btc):
    df = btc.rename(columns=str.capitalize)
    original = df.copy()

    assert "close" in chart(df).df.columns
    pd.testing.assert_frame_equal(df, original)


@CHARTS
def test_interval_groups_candles(chart, btc):
    df = chart(btc, interval=4).df

    assert df["high"].iat[0] == btc["high"].iloc[:4].max()
    assert df["volume"].iat[0] == btc["volume"].iloc[:4].sum()
    assert df["close"].iat[0] == btc["close"].iat[3]
    assert len(df) == len(btc) // 4
