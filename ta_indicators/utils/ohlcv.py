#!/usr/bin/env python
# -*- coding: utf-8; py-indent-offset:4 -*-
from __future__ import annotations

import os
from typing import Optional, Sequence

import pandas as pd

DOWNLOAD_URL = "https://raw.githubusercontent.com/pegahcarter/ta-indicators/master/ohlcv"
COINS = ["btc", "eth", "ethusd", "xrp", "ltc", "eos", "ada"]
# A user cache directory, since the installed package directory may be read-only
BASEPATH = os.path.join(
    os.environ.get("XDG_CACHE_HOME") or os.path.join(os.path.expanduser("~"), ".cache"),
    "ta_indicators",
    "ohlcv",
)


def load_ohlcv(coin: str, usecols: Optional[Sequence[str]] = None) -> pd.DataFrame:
    """Return the 1-hour OHLCV data for ``coin``, downloading it on first use.

    The CSV is cached in ``~/.cache/ta_indicators/ohlcv``, or in
    ``$XDG_CACHE_HOME/ta_indicators/ohlcv`` if that variable is set. An interrupted
    download is not cached.

    Args:
        coin: One of ``btc``, ``eth``, ``ethusd``, ``xrp``, ``ltc``, ``eos`` or ``ada``.
        usecols: Columns to read. ``None`` reads all of them.

    Returns:
        The candles with ``date`` (a string such as ``2019:01:01 00:00:00``), ``open``,
        ``high``, ``low``, ``close`` and ``volume`` columns.
    """

    path = os.path.join(BASEPATH, f"{coin}.csv")
    if not os.path.isfile(path):
        os.makedirs(BASEPATH, exist_ok=True)
        # Download to a temporary file so an interrupted fetch is not cached
        tmp_path = f"{path}.part"
        pd.read_csv(f"{DOWNLOAD_URL}/{coin}.csv").to_csv(tmp_path, index=False)
        os.replace(tmp_path, path)

    return pd.read_csv(path, usecols=usecols)  # type: ignore[arg-type]


class OHLCV:
    """1-hour OHLCV data for every coin in ``COINS``, one DataFrame attribute per coin.

    Every coin is loaded when the object is created, which downloads any CSV that is
    not cached yet.

    Example:
        >>> from ta_indicators.utils.ohlcv import OHLCV
        >>> df = OHLCV().btc  # doctest: +SKIP
    """

    btc: pd.DataFrame
    eth: pd.DataFrame
    ethusd: pd.DataFrame
    xrp: pd.DataFrame
    ltc: pd.DataFrame
    eos: pd.DataFrame
    ada: pd.DataFrame

    def __init__(self, usecols: Optional[Sequence[str]] = None) -> None:
        for coin in COINS:
            setattr(self, coin, load_ohlcv(coin, usecols=usecols))
