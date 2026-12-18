import pandas as pd

from ta_indicators.indicators.renko import Renko
from ta_indicators.utils import ohlcv
from ta_indicators.utils.demo_df import demo_df
from ta_indicators.utils.ohlcv import OHLCV


def test_issue_17_downloads_and_loads_every_coin(cache, btc):
    data = OHLCV()

    pd.testing.assert_frame_equal(data.btc, btc)
    for coin in ohlcv.COINS:
        assert (cache / f"{coin}.csv").is_file()
        assert not getattr(data, coin).empty
    assert not list(cache.glob("*.part"))


def test_reads_from_cache_after_first_download(cache, monkeypatch):
    OHLCV()
    monkeypatch.setattr(ohlcv, "DOWNLOAD_URL", "/nonexistent")

    assert not OHLCV().eth.empty


def test_usecols(cache):
    data = OHLCV(usecols=["date", "close"])

    assert list(data.btc.columns) == ["date", "close"]


def test_demo_df_and_renko_default_to_btc(cache, btc):
    pd.testing.assert_frame_equal(demo_df(), btc)

    r = Renko()
    r.set_brick_size(auto=True, atr_interval=2)
    r.build()
    assert [str(p) for p in cache.iterdir()] == [str(cache / "btc.csv")]
