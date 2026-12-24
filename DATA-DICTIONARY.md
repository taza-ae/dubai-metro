# Data dictionary

All files are UTF-8 without BOM. Dates are ISO 8601. A date written `YYYY-MM` or `YYYY` is known only to that precision.
Coordinates are WGS 84 (EPSG:4326), longitude first in GeoJSON.

`station_id` is a stable key made by Taza from today's name (`union`, `burj-khalifa-dubai-mall`, `tram-dubai-marina`,
`blue-mirdif`). It does not change when a station is renamed again.

## network/stations.csv and network/stations.geojson

| Column | Meaning |
|---|---|
| station_id | Stable key (see above) |
| name_en | Name in use today, as RTA writes it |
| name_ar | Arabic name as written in an Arabic release of RTA or the Dubai Media Office; empty where none was found |
| mode | `metro` or `tram` |
| lines | `red`, `green`, `tram` or `blue`; two lines are separated by `;` (Union and BurJuman: `green;red`) |
| status | `open` or `planned` |
| opened | First day of passenger service at the station (the earliest line, for the two interchanges). Empty for planned stations |
| former_names | Earlier names in service, oldest first, separated by `; ` |
| lat, lon | Position. Open stations: the average of the RTA GTFS platform stops. Planned stations: see below |
| gtfs_stop_ids | The platform stop ids of the station in the RTA GTFS feed, separated by spaces |
| name_ar_source | Link to the release the Arabic name was taken from |

The GeoJSON has the same fields as properties, plus for planned stations:

| Property | Meaning |
|---|---|
| route | `route-1` (Creek – Academic City), `route-2` (Centrepoint – International City 1) or `both` |
| planned_opening | The opening date RTA has announced |
| location_accuracy | `existing station` (the planned platforms at Creek and Centrepoint), `district only, placed by Taza; 1-2 km`, or `not published` (geometry is `null`) |
| source | Announcement the station is listed in |

## network/lines.geojson

One feature per section of line between two neighbouring stations, plus one feature per planned Blue Line route.

| Property | Meaning |
|---|---|
| line | `red`, `green`, `tram`, `blue` |
| from_station, to_station | `station_id` at each end |
| status | `open` or `planned` |
| first_service | First day trains carried passengers over this section. Trains ran through some stations before they opened, so a section can be older than its stations |
| planned_opening, route, source | Blue Line only |
| geometry_source | `RTA GTFS shapes`, or for the Blue Line the way it was drawn |
| geometry_accuracy | How far the line can be trusted |

The tram runs in a loop around Jumeirah Beach Residence and Dubai Marina Mall, so the tram has more sections than a
straight line through its 11 stations would.

## network/station_names.csv

| Column | Meaning |
|---|---|
| station_id | Station |
| name | One name |
| kind | `name in service` or `planned name, never used in service` (for example Burj Dubai, Al Quoz) |
| valid_from, valid_to | First and last day of use; empty `valid_to` means still in use |
| source | Link to the announcement or report |
| confidence | `high` (RTA or Dubai Media Office release, or two news reports agreeing), `medium`, `low` (one secondary source) |
| note | Detail on the date, such as when signs were changed later than the announcement |

## network/events.csv

| Column | Meaning |
|---|---|
| date | Date of the event |
| event | `station opened`, `station renamed`, `line opened`, or a Blue Line milestone (approved, contract awarded, foundation stone, % complete, planned opening) |
| line | Line(s) concerned |
| station_id | Station, if any |
| name_before, name_after | For renames; for openings `name_after` is the name the station opened under |
| source | Link |
| confidence | As above; `planned` for a future date |

## ridership/ridership_monthly.csv (and .parquet)

One row per station and month.

| Column | Meaning |
|---|---|
| mode | `metro` or `tram` |
| station_id | Station (joins to `network/stations.csv`) |
| station_name | Today's name |
| lines | Line(s) of the station |
| month | `YYYY-MM` |
| trips | Trips in the month as counted in the RTA station file. Empty when fewer than 15 days were observed |
| trips_per_day | Average trips a day in the month |
| days_observed | Days the monthly figure stands on (May 2024 onwards); empty for months published as one total |
| method | `monthly_total` (published as one figure for the month), `scaled_from_days` (average of the days present × days in the month), `too_few_days` |
| quality | `ok`, `estimated` (scaled from 15 or more days), `too_few_days`, `implausible_in_source` (see [NOTES](ridership/NOTES.md)) |
| name_in_source | The station name(s) as written in the RTA file for that month |

## ridership/ridership_annual.csv

Built from months with `quality` = `ok` or `estimated` only.

| Column | Meaning |
|---|---|
| mode, station_id, station_name, lines | As above |
| year | Calendar year |
| avg_daily_trips | Trips in the usable months ÷ days in those months |
| months_used | How many months of the year were usable |
| trips_year | The year's total, only when all 12 months were usable |

## ridership/rta_published_totals.csv

| Column | Meaning |
|---|---|
| year, mode | Year and `metro` or `tram` |
| rta_published_riders | Yearly ridership published by RTA |
| portal_station_sum | Sum of `trips` over all stations, when all 12 months have a figure |
| ratio | `portal_station_sum ÷ rta_published_riders` |
| months_in_portal | Months of the year that have a figure in the station file |
| months_usable | Months with quality `ok` or `estimated` |
| rta_source | Link to RTA's release or the report quoting it |

## ridership/loads_audit.csv

| Column | Meaning |
|---|---|
| mode | `metro` or `tram` |
| load_timestamp | The batch's load time in the source file |
| block | Station-set number inside the batch (a batch can hold the same month or day several times) |
| year, month | Labels of the station-set |
| stations, network_trips | Rows and total trips in the station-set |
| era | `monthly` (to April 2024) or `daily` (from May 2024) |
| action | `kept`, `joined: larger figure of each station` (one month or day given in two halves; see [NOTES](ridership/NOTES.md)), `dropped: exact copy`, `dropped: partial load`, `dropped: smaller second version`, `dropped: repeated row` |
