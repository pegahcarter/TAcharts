import os

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd
import pytest

from ta_indicators.utils import ohlcv

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


@pytest.fixture
def btc():
    return pd.read_csv(os.path.join(ROOT, "ohlcv", "btc.csv"))


@pytest.fixture
def cache(tmp_path, monkeypatch):
    """ An empty OHLCV cache that downloads from the bundled CSVs """
    basepath = tmp_path / "missing-parent" / "ohlcv"
    monkeypatch.setattr(ohlcv, "BASEPATH", str(basepath))
    monkeypatch.setattr(ohlcv, "DOWNLOAD_URL", os.path.join(ROOT, "ohlcv"))
    return basepath


@pytest.fixture(autouse=True)
def no_show(monkeypatch):
    monkeypatch.setattr(plt, "show", lambda *args, **kwargs: None)
    yield
    plt.close("all")
