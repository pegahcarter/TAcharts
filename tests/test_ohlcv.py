import os

import pandas as pd
import pytest

from TAcharts.indicators.renko import Renko
from TAcharts.utils import ohlcv
from TAcharts.utils.demo_df import demo_df
from TAcharts.utils.ohlcv import OHLCV

from conftest import ROOT


@pytest.fixture
def cache(tmp_path, monkeypatch):
    basepath = tmp_path / "missing-parent" / "ohlcv"
    monkeypatch.setattr(ohlcv, "BASEPATH", str(basepath))
    monkeypatch.setattr(ohlcv, "DOWNLOAD_URL", os.path.join(ROOT, "ohlcv"))
    return basepath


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
