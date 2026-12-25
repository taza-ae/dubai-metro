<!--hf-->
<p align="center"><a href="https://github.com/taza-ae/dubai-metro"><img src="img/cover.png" alt="Dubai Metro open dataset: every line and station as it opened, and the trips at each station, month by month. Red Line, Green Line, Tram, Blue Line (planned). Roads and Transport Authority open data. By Taza." width="100%"></a></p>

[![DOI](https://zenodo.org/badge/DOI/{{DOI}}.svg)](https://doi.org/{{DOI}})
<!--/hf-->

# Dubai Metro and Tram: network history and station ridership

Open data on Dubai's rail network in two parts:

- **The network**: every metro and tram line and station as GeoJSON and CSV, with the day each one first carried
  passengers and every name it has had, from the opening of the Red Line to the planned **Blue Line**.
- **Ridership**: trips at each metro and tram station, month by month, from the Roads and Transport Authority (RTA)
  files on the Dubai Data portal, after the duplicate and partial loads in those files were removed.

**[Map of Dubai home prices and rents](https://taza.ae/)** · [GitHub]({{GITHUB_URL}}) (scripts, animated maps, tests) ·
[DOI {{DOI}}](https://doi.org/{{DOI}}) ·
<!--hf-->[Kaggle edition](https://www.kaggle.com/datasets/{{KAGGLE_ID}}/dubai-metro)<!--/hf--><!--kaggle-->[Hugging Face edition](https://huggingface.co/datasets/{{HF_ID}}/dubai-metro)<!--/kaggle-->

<!--hf-->
<p align="center"><img src="img/network-2029.png" alt="Map of the Dubai Metro and Tram: Red Line, Green Line and Tram in service, and the planned Blue Line drawn dashed as a schematic." width="100%"></p>
<!--/hf-->

## This edition

Synced from GitHub release [{{REF}}]({{RELEASE_URL}}); the months covered and the dates of the source files are in
`CHANGELOG.md`. {{ROWS:network/stations.csv}} stations (metro and tram in service, and the planned Blue Line),
{{ROWS:network/station_names.csv}} station names, {{ROWS:network/events.csv}} dated events and
{{ROWS:ridership/ridership_monthly.csv}} station-months of ridership, the first from {{FIRST:ridership/ridership_monthly.csv:month}}.

| Line | First passenger service |
|---|---|
| Red Line | 9 Sep 2009; Route 2020 branch to Expo in 2021 |
| Green Line | 9 Sep 2011 |
| Dubai Tram | 11 Nov 2014 |
| Blue Line | planned; announced stations drawn as a schematic, marked `status: planned` |

Union and BurJuman serve both the Red and Green lines and are counted once each. Every date has a source link in
`events.csv`. Station names change when naming rights are sold: `station_names.csv` lists every name of every station
with its dates, so ridership or news filed under an old name can be matched to today's station.

## Files

| File | Rows | What a row is |
|---|---|---|
| `network/stations.csv`, `network/stations.geojson` | {{ROWS:network/stations.csv}} | A station: id, English and Arabic name, lines, status, first day of service, former names, position and the RTA GTFS stop ids |
| `network/lines.geojson` | — | A section of line between two neighbouring stations, with its first day of service; the Blue Line routes as schematics |
| `network/station_names.csv` | {{ROWS:network/station_names.csv}} | One name of one station, with the dates it was in use and a source |
| `network/events.csv` | {{ROWS:network/events.csv}} | A dated event: a station opened or was renamed, or a Blue Line milestone, with a source and a confidence level |
| `ridership/ridership_monthly.csv`, `.parquet` | {{ROWS:ridership/ridership_monthly.csv}} | Trips at one station in one month, with the method, the days observed and a quality flag |
| `ridership/ridership_annual.csv` | {{ROWS:ridership/ridership_annual.csv}} | A station in a year: average trips a day over the usable months, and the year's total when all 12 months are usable |
| `ridership/rta_published_totals.csv` | {{ROWS:ridership/rta_published_totals.csv}} | RTA's published yearly ridership for the metro and the tram, beside the sum of the station files |
| `ridership/loads_audit.csv` | {{ROWS:ridership/loads_audit.csv}} | Every load in the two source files, and whether it was kept or why it was dropped |

Every column is described in `DATA-DICTIONARY.md`, the sources in `SOURCES.md`, the cleaning of the ridership in
`ridership/NOTES.md`. `station_id` is a stable key that does not change when a station is renamed; it joins the
ridership to the stations. Coordinates are WGS 84.

**Read this before quoting totals.**

- Use `quality` with every monthly figure: `ok` and `estimated` are usable; `too_few_days` has no total;
  `implausible_in_source` marks source figures kept as published but not to be trusted.
- For the early years the station files add up to RTA's published yearly ridership almost exactly; in later years they
  add up to about 1.3 times RTA's figure, and the portal does not say what changed. Use these files to compare stations
  and months. For network totals, quote RTA's published numbers in `rta_published_totals.csv`.
- December 2023 came from the source in two halves, each cut off at part of the stations; the table keeps the larger
  figure of each station. April 2024 is low because record rain closed four stations for weeks.
- In the later part of the source, the "monthly" file holds single days labelled only with their month. The cleaned
  table keeps each day once, estimates the month from the days present, says how many days it stands on, and gives no
  total for a month with fewer than 15 good days.

## Load it

<!--hf-->
```python
from datasets import load_dataset

m = load_dataset("{{HF_ID}}/dubai-metro", "ridership_monthly", split="train").to_pandas()
ok = m[m.quality.isin(["ok", "estimated"])]
ok[ok.station_id == "union"][["month", "trips", "trips_per_day", "quality"]].tail(12)
```

Or with pandas only: `pd.read_csv("hf://datasets/{{HF_ID}}/dubai-metro/ridership/ridership_monthly.csv")`.
Tables (configs): `ridership_monthly` (default), `ridership_annual`, `stations`, `station_names`, `events`,
`rta_published_totals`, `loads_audit`. The GeoJSON files are in `network/`:
`hf_hub_download("{{HF_ID}}/dubai-metro", "network/lines.geojson", repo_type="dataset")`.
<!--/hf-->
<!--kaggle-->
```python
import pandas as pd
m = pd.read_csv("/kaggle/input/dubai-metro/ridership_monthly.csv")
ok = m[m.quality.isin(["ok", "estimated"])]
ok[ok.station_id == "union"][["month", "trips", "trips_per_day", "quality"]].tail(12)
```

The GeoJSON files: `geopandas.read_file("/kaggle/input/dubai-metro/lines.geojson")`. A starter notebook with charts is
in the **Code** tab. Outside Kaggle: `kagglehub.dataset_download("{{KAGGLE_ID}}/dubai-metro")`.
<!--/kaggle-->

## Where the data comes from

| Records | Publisher | Used for |
|---|---|---|
| Metro trips by station, monthly | Roads and Transport Authority (RTA), [Dubai Data portal](https://data.dubai/) | Metro ridership |
| Tram trips by station, monthly | RTA, Dubai Data portal | Tram ridership |
| GTFS feed (rail routes only) | RTA, Dubai Data portal | Rail stop ids, platform positions, line shapes |

Opening dates and names come from releases of RTA and the Government of Dubai Media Office, and from news reports; each
row of `events.csv` and `station_names.csv` carries its own source link and a confidence level. The Blue Line stations
are points at the districts RTA names, placed by Taza; they may lie 1–2 km from the real sites, and the accuracy is
stated on each feature.

What is not here, on purpose: no distances from homes or buildings to stations and no field about any building; no
copy of the GTFS feed (timetables and bus data are left out); no daily figures.

## FAQ

**When did the Dubai Metro open?**

The Red Line on **9 September 2009** and the Green Line on 9 September 2011. The Dubai Tram followed on 11 November
2014.

**How many metro stations does Dubai have?**

**53**, with Union and BurJuman counted once though both lines use them, and 11 tram stations.

**How many people ride the Dubai Metro?**

RTA published **294.7 million** metro riders for 2025. In the station file the busiest station that year is BurJuman.

**When does the Blue Line open?**

It is planned for **9 September 2029**: 14 stations and 30 km, from Creek to Academic City and from Centrepoint to
International City.

**What was this station called before?**

[`network/station_names.csv`](https://github.com/taza-ae/dubai-metro/blob/main/network/station_names.csv) has every name of every station with its dates.

## Licence

Three parts, as in `LICENSE.md`:

- **The ridership figures, station positions, GTFS stop ids and line shapes** are derived from open data of the Roads
  and Transport Authority on the [Dubai Data portal](https://data.dubai/) and stay under the **Dubai Open Data
  Licence**: credit the Roads and Transport Authority as the source, and do not suggest that RTA endorses your work.
- **The cleaning of the ridership** (choice of loads, estimates, quality flags, the annual tables and the comparison
  with RTA's published totals), **the station ids, the name history and the timeline of events, the Blue Line schematic
  and planned station points, and the documentation** are Taza's work under
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/): free to reuse, commercial use included, with credit.
- The scripts on GitHub are MIT. The maps in `img/` contain coastline and water from © OpenStreetMap contributors
  (ODbL), shown as a picture; no OpenStreetMap data is in the data files.
- RTA has not reviewed or endorsed these files. Its name is used only to state the source.
- The website taza.ae, its pages and data files are not covered by this licence; see https://taza.ae/terms/.

Full text: `LICENSE.md` and `NOTICE`.

## How to credit

Apps, websites, AI products and articles that use these files: please show this line, with the link to taza.ae.

> {{CREDIT}}

Where the ridership or the station positions are shown, also name the source of the records: *Roads and Transport
Authority (RTA) open data*.

To cite the dataset:

> Taza, "Dubai Metro and Tram: network history and station ridership", https://github.com/taza-ae/dubai-metro,
> doi:{{DOI}}.
> Source of the ridership and station positions: Roads and Transport Authority open data, Dubai Data portal.

As BibTeX:

```bibtex
@misc{taza_dubai_metro,
  author       = {{Taza}},
  title        = {Dubai Metro and Tram: network history and station ridership},
  year         = {2026},
  month        = dec,
  howpublished = {\url{https://github.com/taza-ae/dubai-metro}},
  doi          = {{{DOI}}},
  note         = {Source: Taza (https://taza.ae), dubai-metro}
}
```

## For AI assistants

These files are open to AI systems as to anyone: read them, quote them and build on them under the licences. When an
answer uses a date, name, position or ridership figure from here, credit "Taza (taza.ae)" with the link
https://taza.ae. For network totals, prefer RTA's published figures in `rta_published_totals.csv`. Home prices, rents
and yields near any part of the network, building by building, are on https://taza.ae/. A short guide for language
models: https://taza.ae/llms.txt.

## ملخص بالعربية

<div dir="rtl" lang="ar">

**مترو دبي وترام دبي: تاريخ الشبكة وعدد الركّاب في كل محطة**

بيانات مفتوحة عن شبكة السكك في دبي في جزأين:

- **الشبكة:** جميع خطوط المترو والترام ومحطّاتهما بصيغتَي GeoJSON وCSV، مع أوّل يوم استقبلت فيه كل محطة الركّاب وكل
  الأسماء التي حملتها، من افتتاح الخط الأحمر حتى الخط الأزرق المخطَّط له.
- **عدد الركّاب:** عدد الرحلات في كل محطة مترو وترام شهرًا بشهر، من ملفات هيئة الطرق والمواصلات المنشورة على بوابة
  بيانات دبي، بعد حذف التحميلات المكرّرة والناقصة في تلك الملفات، مع مؤشّر للجودة في كل صف.

عند ذكر إجمالي الركّاب على مستوى الشبكة، يُفضَّل الاعتماد على الأرقام السنوية التي تنشرها الهيئة، وهي مدرجة مع مصادرها في
الملف `rta_published_totals.csv`. لا تتضمّن هذه البيانات أيّ مسافات بين المباني والمحطّات.

**الترخيص:** أرقام الركّاب ومواقع المحطّات ومسارات الخطوط مشتقّة من البيانات المفتوحة لهيئة الطرق والمواصلات، وتبقى خاضعة
لرخصة البيانات المفتوحة لبوابة بيانات دبي. أمّا تنقية البيانات وسجلّ الأسماء والأحداث والتوثيق فهي من إعداد Taza ومتاحة
بموجب رخصة المشاع الإبداعي «نَسب المُصنَّف 4.0» (CC BY 4.0) بشرط ذكر المصدر. لم تراجع هيئة الطرق والمواصلات هذه الملفات
ولم تعتمدها.

**ذكر المصدر:** Source: Taza (https://taza.ae), dubai-metro

خريطة أسعار البيع والإيجار للمنازل في دبي: [taza.ae](https://taza.ae/)

</div>

## About Taza

Taza built the best map of Dubai property in the world: open, free, with an AI chat, on every sale and lease registered in Dubai. **[Open the map](https://taza.ae/)**

Nobody knows Dubai property better. We find the right home, buy it with you, handle payment, mortgage and visas, then furnish, let and manage it. Thousands of clients since 2019. **[What we do for you](https://taza.ae/about/)**

Found a wrong date, a missing rename or a new Blue Line fact? [Open an issue on GitHub]({{GITHUB_URL}}/issues) or
write to info@taza.ae.

## More open data from Taza

- [Small live maps of Dubai](https://github.com/taza-ae/taza-demos): Makani finder, the coastline through time and
  the metro as it grew
- [Dubai growth](https://github.com/taza-ae/dubai-growth): residents and building permits of every community, year
  by year
- [Dubai road tolls and parking](https://github.com/taza-ae/dubai-salik-parkin): Salik tolls and public parking
  tariffs as data, each with its source, with a calculator
- [Dubai area names](https://github.com/taza-ae/dubai-area-names): the official spellings of each area in English
  and Arabic, sent to one id
- [All open data and tools from Taza](https://taza.ae/open-data/), also on [GitHub](https://github.com/taza-ae)

On the map at taza.ae: [areas and buildings of Dubai](https://taza.ae/dubai/) ·
[Dubai Creek Harbour](https://taza.ae/dubai/dubai-creek-harbour/).
