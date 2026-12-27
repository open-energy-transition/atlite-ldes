# SPDX-FileCopyrightText: Contributors to atlite <https://github.com/pypsa/atlite>
#
# SPDX-License-Identifier: MIT

"""Tests for runoff smoothing and normalisation at different time steps."""

import geopandas as gpd
import numpy as np
import pandas as pd
import pytest
import xarray as xr
from shapely.geometry import box

from atlite import Cutout
from atlite.convert import _smoothing_window

CALM = 0.0001  # m of runoff per hour without the storm
STORM = 0.001  # m of runoff per hour added by the storm
STORM_HOURS = slice("2013-01-03 00:00", "2013-01-03 11:00")
# The last storm hour is labelled 11:00 on 3 January, so a seven-day window
# no longer holds any storm water from 11:00 on 10 January.
STORM_GONE = pd.Timestamp("2013-01-10 11:00")

# One region that covers the 2 x 2 cells of the cutout.
SHAPES = gpd.GeoSeries(
    [box(-0.125, 49.875, 0.375, 50.375)],
    index=pd.Index(["AA"], name="countries"),
    crs=4326,
)
YEARLY = pd.DataFrame({"AA": [100.0]}, index=[2013])


def make_cutout(path, step="1h", end="2013-12-31 23:00"):
    # Hourly runoff from 1 January 2013, summed to coarser steps. Each step
    # is labelled at its last hour, like ERA5.
    hours = pd.date_range("2013-01-01", end, freq="h")
    depth = pd.Series(CALM, index=hours)
    depth[STORM_HOURS] += STORM
    n = pd.Timedelta(step) // pd.Timedelta("1h")
    values = depth.to_numpy().reshape(-1, n).sum(axis=1)
    time = hours[n - 1 :: n]

    ds = xr.Dataset(
        {
            "runoff": (("time", "y", "x"), np.tile(values[:, None, None], (1, 2, 2))),
            "height": (("y", "x"), np.ones((2, 2))),
        },
        coords={"time": time, "x": [0.0, 0.25], "y": [50.0, 50.25]},
        attrs={"module": "era5", "prepared_features": ["runoff"]},
    )
    return Cutout(path, data=ds)


def region_runoff(cutout, **kwargs):
    # Runoff of the region, one value per time step.
    return cutout.runoff(shapes=SHAPES, aggregate_time=None, **kwargs)


@pytest.mark.parametrize(
    ("smooth", "step", "expected"),
    [
        (True, "1h", 168),
        (True, "3h", 56),
        ("7D", "6h", 28),
        ("72h", "3h", 24),
        (pd.Timedelta("7D"), "3h", 56),
        ("7D", "5h", 34),  # 33.6 steps, rounded
        (100, "3h", 100),  # an integer is a number of steps
        (np.int64(56), "1h", 56),
    ],
)
def test_smoothing_window(tmp_path, smooth, step, expected):
    cutout = make_cutout(tmp_path / "runoff.nc", step, end="2013-01-30 23:00")
    assert _smoothing_window(smooth, cutout.data) == expected


@pytest.mark.parametrize("smooth", ["0h", "-1D"])
def test_smoothing_window_must_be_positive(tmp_path, smooth):
    cutout = make_cutout(tmp_path / "runoff.nc", end="2013-01-30 23:00")
    with pytest.raises(ValueError, match="positive"):
        _smoothing_window(smooth, cutout.data)


def test_hourly_smoothing_unchanged(tmp_path):
    # Before the window was measured in time, True meant 168 steps.
    cutout = make_cutout(tmp_path / "runoff.nc", end="2013-01-30 23:00")
    seven_days = region_runoff(cutout, smooth=True)
    old_default = region_runoff(cutout, smooth=168)
    xr.testing.assert_equal(seven_days, old_default)


def test_smooth_false_means_no_smoothing(tmp_path):
    cutout = make_cutout(tmp_path / "runoff.nc", end="2013-01-30 23:00")
    xr.testing.assert_equal(region_runoff(cutout, smooth=False), region_runoff(cutout))


@pytest.mark.parametrize("step", ["1h", "3h", "6h"])
def test_storm_smoothed_over_seven_days(tmp_path, step):
    cutout = make_cutout(tmp_path / "runoff.nc", step, end="2013-01-30 23:00")
    smoothed = region_runoff(cutout, smooth=True).sel(countries="AA").to_series()

    calm = smoothed.iloc[-1]
    after_storm = smoothed[smoothed.index > STORM_HOURS.stop]
    back_to_calm = after_storm[np.isclose(after_storm, calm)].index[0]
    assert back_to_calm == STORM_GONE


@pytest.mark.parametrize("step", ["1h", "3h", "6h"])
def test_normalisation_at_any_step(tmp_path, step):
    hourly = region_runoff(
        make_cutout(tmp_path / "hourly.nc"), normalize_using_yearly=YEARLY
    )
    coarse = region_runoff(
        make_cutout(tmp_path / "coarse.nc", step), normalize_using_yearly=YEARLY
    )

    # Before normalisation, the year holds the same water at every step.
    np.testing.assert_allclose(
        region_runoff(make_cutout(tmp_path / "coarse.nc", step)).sum(),
        region_runoff(make_cutout(tmp_path / "hourly.nc")).sum(),
        rtol=1e-6,
    )
    # The year adds up to the statistic, whatever the step.
    np.testing.assert_allclose(coarse.sum(), 100.0, rtol=1e-6)
    # Each coarse step holds the same water as its hours in the hourly result.
    hours = pd.Timedelta(step) // pd.Timedelta("1h")
    summed = hourly.coarsen(time=hours, coord_func={"time": "max"}).sum()
    np.testing.assert_allclose(coarse, summed, rtol=1e-6)


@pytest.mark.parametrize("step", ["1h", "3h"])
def test_normalisation_needs_a_full_year(tmp_path, step):
    cutout = make_cutout(tmp_path / "runoff.nc", step, end="2013-06-30 23:00")
    with pytest.raises(AssertionError, match="full year"):
        region_runoff(cutout, normalize_using_yearly=YEARLY)
