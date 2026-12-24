# How the ridership files were cleaned

## The source

Two files of the Roads and Transport Authority (RTA), published on the Dubai Data portal (https://data.dubai/) under the
Dubai Open Data Licence:

| File | As downloaded | Rows | Columns |
|---|---|---:|---|
| `metro_passengers_trips_by_station_monthly` | export of 28 Sep 2026 | 33,988 | metro_station, month, trips, year, load_timestamp |
| `tram_passengers_trips_by_station_monthly` | export of 22 Dec 2026 | 9,386 | month, tram_station, trips, year, load_timestamp |

`load_timestamp` is the time the portal loaded a batch of rows. The files keep every batch ever loaded, so one month can
appear many times. The script that does the cleaning is [`tools/build_ridership.py`](../tools/build_ridership.py).

## Two eras in the files

**January 2018 to April 2024: one batch per month.** Each batch holds one row per station with the month's total. Problems:

- **Exact copies.** A batch was sometimes loaded two or three times; July 2021, December 2021, January 2024 and February 2024 appear twice or three times with identical figures. August 2023 was loaded twice, the second time in December 2023. Copies are dropped.
- **A month delivered in two halves.** December 2023 is in the file twice, with all 53 stations each time and a different figure at every station. Neither version is the whole month. In the first, 30 stations are whole and 23 hold about a third of the month; in the second it is the other way round. Set against January 2024, the smaller figure of a station is 0.24 to 0.47 of the month and the larger 0.73 to 1.15 (EXPO aside, which had the COP28 conference next door). The **larger figure of each station** is kept: 29.96 million trips, against 23.1 and 17.5 million in the two versions. Version 1.0 kept the first version whole, which understated 23 stations; [`CHANGELOG.md`](../CHANGELOG.md) has the correction.
- **Two versions, one of them fuller everywhere.** Tram, June 2023: the later one is kept. Tram, December 2021 (a flagged month): neither is fuller everywhere, so the larger figure of each station is kept.
- **A repeated row.** April 2024 has Abu Hail twice with the same figure. It is kept once.
- **Missing months.** There is no metro batch for September, October or November 2023, and none for several tram months (see the table at the end).

**May 2024 onwards: one batch per day.** From the batch loaded on 12 June 2024, each batch is one day's trips at every station, still labelled only with year and month. A normal day is 0.6 to 1.5 million metro trips, against 22 to 32 million for a full month in 2023 and early 2024. Problems:

- **Days loaded more than once.** Some days were loaded twice or more. The February 2026 batch, loaded on 26 March 2026, holds the same day 22 times. A day whose station-by-station figures are identical to a day already kept for that month is dropped as a copy.
- **A day delivered in two halves.** The metro batch of 29 June 2025 holds one day twice, in the same way as December 2023: 34 stations are whole in the first set and the other 19 in the second, while the rest hold 3–15% of a usual day. The larger figure of each station is kept, and the two sets count as one day.
- **Partial days.** Some batches stopped part-way. Of the 22 metro batches dropped as partial, 21 hold 5–11% of a normal day and one a single station. Weekends and holidays fall to 60–75% of a normal day, never below that, so any batch under **half of the month's median day** is dropped as partial. A batch that lacks some stations is dropped too.
- **Missing days.** Most months have 24–30 good days. Others have very few: May 2024 has 7, October 2024 has 4, and February to August 2026 have one each. The source holds nothing for those other days.

For each month of this era, the cleaned table gives:

- `trips_per_day`: the average over the good days, for each station;
- `days_observed`: how many good days there were;
- `trips`: `trips_per_day` × the days in the month, only when 15 or more days were observed (`method = scaled_from_days`, `quality = estimated`). With fewer days, `trips` is empty and `quality = too_few_days`.

The day of a batch cannot be known for sure from the file: a batch loaded on the evening of the 3rd usually holds the 2nd, but not always. That is why no daily table is published.

Every batch, with the decision taken on it, is listed in [`loads_audit.csv`](loads_audit.csv):

| | Metro | Tram |
|---|---:|---:|
| Batches in the source file | 617 | 880 |
| Kept | 589 | 763 |
| Joined: two halves of one month or day | 4 | 2 |
| Dropped: exact copy | 31 | 12 |
| Dropped: partial load | 22 | 104 |
| Dropped: smaller second version / repeated row | 1 | 1 |

(The counts are of station-sets: one batch can hold several.)

## Months that look wrong in the source

**Metro, October 2020 to April 2021.** The monthly totals are 0.5–2.8 million trips. September 2020 had 9.1 million and May 2021 had 14.4 million, while the metro ran normally in between. RTA's published total for 2020 is 113.6 million; the station file adds up to 86.8 million. These seven months are kept as published but flagged `quality = implausible_in_source`.

**Tram, from October 2020.** The tram figures drop from about 300 thousand a month to a few tens of thousands and stay low, for example 438 thousand for all of 2021 against RTA's published 5.34 million. Every tram month from October 2020 is flagged `implausible_in_source`. For 2018 and 2019 the tram figures add up to RTA's published totals.

**Metro, April 2024: low, and right.** The month has 22.5 million trips against 31.5 million in February and 31.9 million in March. It is a real fall, not a cut-off load, and it stays `ok`. On 16 April 2024 record rain flooded the city. Four Red Line stations stayed shut for weeks: Onpassive (now GARMIN), Equiti and Mashreq (now InsuranceMarket) [reopened on 19 May](https://mediaoffice.ae/en/news/2024/may/18-05/rta-announces-resumption-of-metro-service-at-onpassive), and Energy was due back [by 28 May](https://rta.ae/wps/portal/rta/ae/home/news-and-media/all-news/NewsDetails/resuming-metro-services-at-stations-affected-by-weather-conditions-by-may-28th). The file shows exactly that: these four are among the hardest hit, at 0.34 to 0.62 of their February and March level, next to a median of 0.74 for all stations. The Eid al-Fitr holiday fell in the same month. The four stations' averages for 2024 rest on ten usable months and carry this gap.

## The station files against RTA's published totals

RTA publishes the year's metro and tram ridership each February. The sum of the station files, for years where all 12 months are usable:

| Year | Mode | RTA published | Sum of station files | Ratio |
|---|---|---:|---:|---:|
| 2018 | metro | 204.4 million | 204.4 million | 1.000 |
| 2019 | metro | 203.0 million | 203.0 million | 1.000 |
| 2022 | metro | 225.1 million | 294.9 million | 1.310 |
| 2025 | metro | 294.7 million | 386.4 million | 1.311 |
| 2018 | tram | 6.40 million | 6.39 million | 0.999 |
| 2019 | tram | 6.51 million | 6.51 million | 0.999 |

So until 2019 the station files are on the same basis as RTA's published ridership. From 2022 (and probably from May 2021) their sum is 31% higher. The gap is not the same at every station: in 2025, BurJuman is 24.1 million here against 17.8 million in RTA's release, and Al Rigga 16.3 against 13.8 million.

The portal does not document the change. It may count interchanges, entries and exits, or card taps differently from the published figure, but this is a guess and is not used anywhere in the files. What follows:

- **Within the files**, stations and months are on one basis from mid-2021 onwards, so comparisons over time and between stations hold.
- **Across the break**, and against RTA's press figures, they do not. For network totals quote RTA's figures, listed with their sources in [`rta_published_totals.csv`](rta_published_totals.csv).

## Station names

The portal keeps its own fixed names, mostly the names stations had around 2018: "Rashidiya", "GGICO", "Noor Bank", "UAE Exchange", "Al Fahidi"…
Each is mapped to today's station in `station_id`, and the name as written in the file is kept in `name_in_source`.

Two mappings need care:

- **Sharaf DG.** The name "Sharaf DG Metro Station" in 2018–2020 is the **Red Line** station now called InsuranceMarket. The Green Line station now called Sharaf DG appears in the file as "Al Fahidi".
- **Several names in one month.** Where a station appears under two names in the same month, for example "Palm Deira" and "Gold Souq" in 2020, the rows are added together.

Nakheel Harbour & Tower (now National Paints) has a row for January 2018 only, none in 2019, and only 4 to 140 trips a month in the ten months of 2020 it appears in. Union and BurJuman have one row each: the source does not split them by line.

## Months with no figures

| Mode | Months missing from the source |
|---|---|
| Metro | 2023-09, 2023-10, 2023-11 |
| Tram | 2022-05, 2022-08, 2022-10, 2023-02, 2023-05, 2023-09, 2023-10, 2023-11, 2024-01, 2024-02 |
