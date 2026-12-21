<!--
SPDX-FileCopyrightText: Contributors to atlite <https://github.com/pypsa/atlite>

SPDX-License-Identifier: CC-BY-4.0
-->

# Conventions

atlite applies the following conventions to geospatial and temporal data.

## Grid coordinates

Following the `xarray` conventions, grid coordinates are sorted such that both
`x` and `y` are ascending.

The coordinates are points in the **centre** of the grid cells.
[`Cutout.grid`][atlite.Cutout.grid] returns the grid as a GeoPandas
`GeoDataFrame` with coordinates and geometries. The coordinates are the
centroids of the geometries, the grid cells. For example, this cutout

``` python
cutout = atlite.Cutout(
    "example", module="era5", x=slice(5, 10), y=slice(30, 35), time="2013"
)
```

has centroids starting at 5° for `x` (longitude) and 30° for `y` (latitude).
With the default resolution of 0.25° x 0.25° per grid cell, the cutout
therefore covers longitudes from 4.875° to 10.125° and latitudes from
29.875° to 35.125°. [`Cutout.extent`][atlite.Cutout.extent] returns these bounds:

``` python
>>> cutout.extent
array([ 4.875, 10.125, 29.875, 35.125])
```

## Time points

### Time axis

The time coordinate of a cutout must be a `pandas.DatetimeIndex` in the
standard calendar, sorted from early to late and without duplicates. atlite
checks this whenever a cutout is opened or created and raises a `ValueError`
otherwise. Data from climate models often use another calendar, such as
`noleap` (365 days in every year) or `360_day` (30 days in every month).
Convert such data to the standard calendar first, for example with
[`xarray.Dataset.convert_calendar`](https://docs.xarray.dev/en/stable/generated/xarray.Dataset.convert_calendar.html).
Missing time steps, such as a removed 29 February, are allowed.

The time step of a cutout is the most frequent difference between neighbouring
time labels. [`time_step`][atlite.utils.time_step] returns it, for example
one hour for ERA5 data.

### Meaning of a time label

Following the ERA5 convention, the time index of time-dependent data refers to
the **end** of the period over which the data is averaged or accumulated. For a
time resolution of 1 hour, the time index 12:00 refers to the period from 11:00
to 12:00. Instantaneous values refer to the time of their label.

| Variable | Value | Time label |
| --- | --- | --- |
| `influx_toa`, `influx_direct`, `influx_diffuse` | Mean radiation over the period, in W/m² | End of the period |
| `runoff` | Depth of water that runs off during the period, in m | End of the period |
| `temperature`, `wnd100m` and other ERA5 state variables | Instantaneous value | The time of the label |
| `discharge` (GloFAS) | Mean river discharge over one day, in m³/s | **Start** of the day |

Other datasets do not necessarily follow this convention. SARAH data, for
example, are instantaneous values: the time index 12:00 refers to the value at
12:00. atlite takes such differences into account to align datasets before it
merges them.

!!! note

    Many energy system models, such as PyPSA, label a period by its **start**:
    a snapshot at 12:00 covers 12:00 to 13:00. A cutout value labelled 12:00
    covers 11:00 to 12:00. Keep this one-period difference in mind when you
    combine cutout data with such a model.
