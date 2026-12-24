# Changelog

## v1.1.0 (24 December 2026)

Corrects the ridership. Please take the new files if you use metro figures for December 2023 or for the year 2023.

- **Metro, December 2023.** The source delivered the month in two halves, each cut off at part of the stations. Earlier versions kept
  one half whole, so 23 of 53 stations stood at about a third of their real figure. Now the larger figure of each station is kept:
  29.96 million trips instead of 23.13 million. The 2023 averages of those 23 stations rise by 8 to 11%, for example Mall of the Emirates
  from 34,289 to 37,256 trips a day.
- **Metro, June 2025.** One day (loaded on 29 June) came in two halves in the same way. The month rises by 1.4% and the
  2025 averages of 19 stations by 0.3%.
- **Tram.** Figures to 21 December 2026, from the file exported on 22 December. December 2021, a flagged month, joined by the same rule.
- Notes: why April 2024 is low (the storm of 16 April closed four stations for weeks).
- Every month and every table is now tested for loads cut off at part of the stations.

## v1.0.1 (17 December 2026)

- First release archived on Zenodo, with a DOI. No change in the data.
- README: short FAQ, BibTeX, links to the editions on other platforms and to the rest of Taza's open data. No data
  changed.

## v1.0.0 (14 December 2026)

First edition.

- network: 53 metro stations, 11 tram stations and 12 planned Blue Line stations; 64 line sections and 2 Blue Line routes; 100 station names and 101 dated events, each with a source.
- ridership: metro January 2018 to August 2026 and tram January 2018 to November 2026 from the RTA files exported on 28 Sep 2026 (metro) and 22 Nov 2026 (tram). Geometry from the RTA GTFS feed dated 20 Nov 2026.
