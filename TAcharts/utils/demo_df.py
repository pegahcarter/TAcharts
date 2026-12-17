# File to create a quick, easy DataFrame using BTC's hourly 2019 prices
import pandas as pd

from .ohlcv import load_ohlcv


def demo_df(url=None):
    """ Return BTC's 1-hour 2019 OHLCV data, or the CSV at `url` """

    if url is None:
        return load_ohlcv("btc")
    return pd.read_csv(url)
