# Sources

## Records

| What | Publisher | Where | Used for |
|---|---|---|---|
| `metro_passengers_trips_by_station_monthly` (export of 28 Sep 2026) | Roads and Transport Authority (RTA) | Dubai Data portal, https://data.dubai/ | Metro ridership |
| `tram_passengers_trips_by_station_monthly` (export of 22 Dec 2026) | RTA | Dubai Data portal | Tram ridership |
| GTFS feed (feed dated 20 Nov 2026) | RTA | Dubai Data portal | Rail stop ids, platform positions, line shapes |

All three are published under the Dubai Open Data Licence. Only the rail routes of the GTFS feed were read: four routes
(Red Line 1 and 2, Green Line, Tram T1), their stops and shapes. Nothing else from the feed is in this repository.

## Dates and names

Each opening date and each name in `network/events.csv` and `network/station_names.csv` carries its own source link
and a confidence level (one name has no link, see the points of doubt below). Most come from releases of RTA and the
Government of Dubai Media Office (https://www.mediaoffice.ae/). The rest come from Gulf News, Khaleej Times, The
National, Railway Gazette, MEED and Zawya. Wikipedia was used only to find leads; the two facts that rest on it alone
(the e& renaming dates) are marked `low`.

Points of doubt, left visible in the files:

- **First Gulf Bank to First Abu Dhabi Bank:** no date was found. The bank merger of 2017 is the likely moment.
- **Deira City Centre to City Centre Deira:** no date was found. RTA's network map of August 2021 still has the old word order. The row of the current name has no dates and no source link; its spelling is the GTFS feed's.
- **Etisalat to "Etisalat by e&" (February 2023) and to "e&" (September 2024):** from news lists only.
- **Green Line, 9 September 2011:** RTA counts 18 stations at the opening. One trade report leaves Stadium and Oud Metha out of its list, so both are marked `medium`.
- **Renames:** the date given is the announcement or effective date in the source. New signs often went up weeks later.

## Blue Line

- **Announced and approved, 24 Nov 2023:** https://www.arabianbusiness.com/industries/transport/dubai-metro-sheikh-mohammed-announces-5bn-blue-line-with-first-train-over-creek
- **Contract awarded, 19 Dec 2024** (MAPA, LIMAK, CRRC; AED 20.5 billion; opening 9 Sep 2029): https://www.mediaoffice.ae/en/news/2024/december/19-12/rta-awards-dubai-metro-blue-line-contract
- **Foundation stone, 9 Jun 2025** (Emaar Properties station at Dubai Creek Harbour): https://www.mediaoffice.ae/en/news/2025/june/09-06/mohammed-bin-rashid-lays-foundation-stone-for-dubai-metro-blue-line
- **10% complete, 9 Nov 2025:** https://www.thenationalnews.com/news/uae/2025/11/09/dubai-metro-blue-line-10-complete-rta-says
- **Tunnelling starts, 3 May 2026** (20% complete): https://www.mediaoffice.ae/en/news/2026/may/03-05/mohammed-bin-rashid-inaugurates-tunneling-works-for-the-dubai-metro-blue-line-tunnels
- **30% complete, 22 Nov 2026:** https://www.gulftoday.ae/news/2026/11/22/dubai-metro-blue-line-project-is-30-complete-and-to-be-operational-on-sep9-2029

How the planned stations were placed:

- **Creek and Centrepoint** use the existing stations.
- **The other stations** are placed by Taza at the district each release names, rounded to 0.001°: Dubai Festival City, Dubai Creek Harbour, Ras Al Khor Industrial, International City 1 and 2, Dubai Silicon Oasis, Academic City, Mirdif and Al Warqa. They may lie 1–2 km from the real station sites.
- **International City 3** has no published location and no point.
- **RTA counts 14 stations;** its releases name 12 places, and the remaining ones are described as future stations.
- **The two routes** are drawn as smoothed lines through these points, in the order of RTA's description. They are schematics, not the alignment.

## RTA's published yearly ridership

Listed with the link to each year's release in `ridership/rta_published_totals.csv` (2018–2025).

## Maps

The pictures in `img/` are drawn by Taza with the files of this repository, over coastline and water from
© OpenStreetMap contributors, through OpenMapTiles and OpenFreeMap. No OpenStreetMap data is in the data files.
