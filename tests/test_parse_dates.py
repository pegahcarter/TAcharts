import pandas as pd

from ta_indicators.utils.parse_dates import parse_dates


def test_bundled_csv_format(btc):
    dates = parse_dates(btc["date"])

    assert dates.iat[0] == pd.Timestamp("2019-01-01 00:00:00")
    assert dates.iat[1] == pd.Timestamp("2019-01-01 01:00:00")


def test_other_formats_fall_back_to_inference():
    dates = parse_dates(pd.Series(["2022-05-20 09:15:00", "2022-05-20 09:20:00"]))

    assert dates.iat[1] == pd.Timestamp("2022-05-20 09:20:00")


def test_datetimes_pass_through():
    original = pd.Series(pd.date_range("2022-01-01", periods=3, freq="h"))

    pd.testing.assert_series_equal(parse_dates(original), original)
