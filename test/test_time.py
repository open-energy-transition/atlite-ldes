# SPDX-FileCopyrightText: Contributors to atlite <https://github.com/pypsa/atlite>
#
# SPDX-License-Identifier: MIT

"""Tests for the time-axis check and the time-step helper."""

import numpy as np
import pandas as pd
import pytest
import xarray as xr

from atlite import Cutout
from atlite.schema import CUTOUT_SCHEMA_VERSION, SCHEMA_VERSION_ATTR
from atlite.utils import check_time_index, time_step


def make_data(time):
    # A tiny cutout dataset (2 x 2 cells) with the given time labels.
    x = [0.0, 0.25]
    y = [50.0, 50.25]
    return xr.Dataset(
        {
            "temperature": (("time", "y", "x"), np.zeros((len(time), 2, 2))),
            "height": (("y", "x"), np.zeros((2, 2))),
        },
        coords={"time": time, "x": x, "y": y},
        attrs={"module": "era5", SCHEMA_VERSION_ATTR: CUTOUT_SCHEMA_VERSION},
    )


def hours(start, periods, freq="h"):
    return pd.date_range(start, periods=periods, freq=freq)


def hours_without_leap_day():
    # Hourly labels from 28 February to 1 March 2012, with 29 February removed.
    time = pd.date_range("2012-02-28", "2012-03-01 23:00", freq="h")
    return time[~((time.month == 2) & (time.day == 29))]


# --- time_step ---


@pytest.mark.parametrize("freq", ["1h", "3h"])
def test_time_step(freq):
    ds = xr.Dataset(coords={"time": hours("2013-01-01", 8, freq)})
    assert time_step(ds) == pd.Timedelta(freq)


def test_time_step_ignores_missing_leap_day():
    time = hours_without_leap_day()
    # One gap is now 25 hours; the most frequent gap is still one hour.
    assert pd.Timedelta("25h") in time[1:] - time[:-1]
    assert time_step(xr.Dataset(coords={"time": time})) == pd.Timedelta("1h")


def test_time_step_works_on_a_single_variable():
    da = xr.DataArray(np.zeros(4), coords={"time": hours("2013-01-01", 4)})
    assert time_step(da) == pd.Timedelta("1h")


def test_time_step_needs_time():
    with pytest.raises(ValueError, match="no 'time' coordinate"):
        time_step(xr.Dataset())


def test_time_step_needs_two_labels():
    with pytest.raises(ValueError, match="At least two time labels"):
        time_step(xr.Dataset(coords={"time": hours("2013-01-01", 1)}))


# --- time-axis check when a cutout is opened ---


def test_standard_calendar_is_accepted(tmp_path):
    Cutout(tmp_path / "standard.nc", data=make_data(hours("2012-02-28", 48)))


def test_missing_leap_day_is_accepted(tmp_path):
    Cutout(tmp_path / "no_leap_day.nc", data=make_data(hours_without_leap_day()))


def test_data_without_time_are_accepted():
    check_time_index(xr.Dataset({"height": (("y", "x"), np.zeros((2, 2)))}))


@pytest.mark.parametrize("calendar", ["noleap", "360_day"])
def test_other_calendars_are_rejected(tmp_path, calendar):
    time = xr.date_range(
        "2013-01-01", periods=4, freq="h", calendar=calendar, use_cftime=True
    )
    with pytest.raises(ValueError, match=f"calendar '{calendar}'"):
        Cutout(tmp_path / "other_calendar.nc", data=make_data(time))


def test_other_calendar_is_rejected_when_opening_a_file(tmp_path):
    path = tmp_path / "noleap.nc"
    time = xr.date_range(
        "2013-01-01", periods=4, freq="h", calendar="noleap", use_cftime=True
    )
    make_data(time).to_netcdf(path)
    with pytest.raises(ValueError, match="calendar 'noleap'"):
        Cutout(path)


@pytest.mark.parametrize(
    "time",
    [
        pd.DatetimeIndex(["2013-01-01 02:00", "2013-01-01 00:00", "2013-01-01 01:00"]),
        pd.DatetimeIndex(["2013-01-01 00:00", "2013-01-01 01:00", "2013-01-01 01:00"]),
    ],
    ids=["unsorted", "duplicate"],
)
def test_time_not_strictly_increasing_is_rejected(tmp_path, time):
    with pytest.raises(ValueError, match="strictly increasing"):
        Cutout(tmp_path / "bad_order.nc", data=make_data(time))


def test_conversion_suggested_in_the_error_works():
    # The error message advises convert_calendar; check that the advice works.
    time = xr.date_range(
        "2013-01-01", periods=4, freq="h", calendar="noleap", use_cftime=True
    )
    converted = make_data(time).convert_calendar("standard", use_cftime=False)
    check_time_index(converted)
    assert isinstance(converted.indexes["time"], pd.DatetimeIndex)
