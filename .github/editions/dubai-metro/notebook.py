# %% [markdown]
# # Dubai Metro ridership: starter notebook
#
# Dubai's metro and tram network and the trips at each station, month by month. The ridership comes from the
# Roads and Transport Authority (RTA) files on the Dubai Data portal, cleaned by [Taza](https://taza.ae/) of the
# duplicate and partial loads in those files. Every monthly figure carries a `quality` flag: use `ok` and `estimated`.
#
# [Taza](https://taza.ae/): the best map of Dubai property, open and free, with AI chat. Open data and tools from the people who know Dubai homes best.
#
# GitHub: [taza-ae/dubai-metro](https://github.com/taza-ae/dubai-metro) ·
# Home prices and rents near any station, building by building: [taza.ae](https://taza.ae/)

# %%
import glob

import matplotlib.pyplot as plt
import pandas as pd

pd.set_option("display.width", 160)
RELEASE = "v1.1.0"


def table(folder, name):
    """Find a CSV of the dataset on Kaggle; elsewhere read it from the GitHub release."""
    hits = glob.glob(f"/kaggle/input/**/{name}", recursive=True)
    if hits:
        return pd.read_csv(hits[0])
    return pd.read_csv(f"https://raw.githubusercontent.com/taza-ae/dubai-metro/{RELEASE}/{folder}/{name}")


stations = table("network", "stations.csv")
monthly = table("ridership", "ridership_monthly.csv")
annual = table("ridership", "ridership_annual.csv")
rta = table("ridership", "rta_published_totals.csv")
print(len(stations), "stations;", len(monthly), "station-months from", monthly["month"].min(), "to", monthly["month"].max())
monthly["quality"].value_counts()

# %% [markdown]
# ## The network
#
# Each station at its position, coloured by line. Planned Blue Line stations are hollow: they are placed at the
# districts RTA names and may lie 1–2 km from the real sites. Union and BurJuman serve both the Red and Green lines.

# %%
colours = {"red": "#e4002b", "green": "#00a651", "tram": "#f47920", "blue": "#3d8ee8", "both": "#0f3b5f"}
fig, ax = plt.subplots(figsize=(7, 7))
for line, colour in colours.items():
    if line == "both":
        s = stations[stations["lines"] == "green;red"]
    else:
        s = stations[stations["lines"] == line]
    open_ = s[s["status"] == "open"]
    planned = s[s["status"] == "planned"]
    label = "Red and Green" if line == "both" else line.title() + (" (planned)" if open_.empty else "")
    ax.scatter(open_["lon"], open_["lat"], s=22, color=colour, label=None if open_.empty else label, zorder=3)
    ax.scatter(planned["lon"], planned["lat"], s=30, facecolors="none", edgecolors=colour, linewidths=1.5, label=label if open_.empty else None, zorder=3)
ax.set_aspect(1 / 0.9)
ax.set_xlabel("Longitude")
ax.set_ylabel("Latitude")
ax.set_title("Dubai Metro and Tram stations")
ax.legend(frameon=False, loc="upper left")
ax.spines[["top", "right"]].set_visible(False)
plt.tight_layout()
plt.show()

# %% [markdown]
# ## Metro trips a day, month by month
#
# The sum of the station figures, for months where every metro station has a usable figure. Gaps are months the
# source misses, flags, or covers with fewer than 15 days. In later years the station files add up to more than RTA's
# own published totals (see the table further down): read the line as a trend between months, not as an official total.

# %%
metro = monthly[monthly["mode"] == "metro"].copy()
usable = metro["quality"].isin(["ok", "estimated"])
per_month = metro.groupby("month").agg(stations=("station_id", "nunique"), usable=("quality", lambda q: q.isin(["ok", "estimated"]).sum()))
total = metro[usable].groupby("month")["trips_per_day"].sum()
full = per_month[per_month["usable"] == per_month["stations"]].index
months = pd.period_range(metro["month"].min(), metro["month"].max(), freq="M").strftime("%Y-%m")
series = total.where(total.index.isin(full)).reindex(months)  # missing months stay as gaps

fig, ax = plt.subplots(figsize=(10, 4))
ax.plot(pd.to_datetime(series.index), series.values / 1000, color="#0f3b5f", linewidth=2)
ax.set_ylabel("Trips a day, thousands")
ax.set_title("Dubai Metro: trips a day at all stations, by month")
ax.spines[["top", "right"]].set_visible(False)
fig.text(0.01, 0.005, "Source: Taza (https://taza.ae), dubai-metro. Records: Roads and Transport Authority open data.", fontsize=8, color="#555")
plt.tight_layout()
plt.show()

# %% [markdown]
# ## The busiest stations
#
# Average trips a day in the latest year with all 12 months usable.

# %%
year = annual.loc[(annual["mode"] == "metro") & annual["trips_year"].notna(), "year"].max()
top = annual[(annual["mode"] == "metro") & (annual["year"] == year)].nlargest(15, "avg_daily_trips").sort_values("avg_daily_trips")
fig, ax = plt.subplots(figsize=(8, 6))
ax.barh(top["station_name"], top["avg_daily_trips"] / 1000, color=[colours.get(l, colours["both"]) for l in top["lines"]])
ax.set_xlabel("Trips a day, thousands")
ax.set_title(f"Busiest Dubai Metro stations, {year}")
ax.spines[["top", "right"]].set_visible(False)
plt.tight_layout()
plt.show()

# %% [markdown]
# ## Station files against RTA's published totals
#
# For network totals, quote RTA's published figures. `ratio` = sum of the station files ÷ RTA's figure, where every
# month of the year has a figure.

# %%
rta[["year", "mode", "rta_published_riders", "portal_station_sum", "ratio", "months_usable"]]

# %% [markdown]
# ## One station over time
#
# Station ids stay the same when a station is renamed; `name_in_source` shows the name the RTA file used that month.

# %%
union = metro[(metro["station_id"] == "union") & usable]
union[["month", "trips", "trips_per_day", "days_observed", "quality", "name_in_source"]].tail(12)

# %% [markdown]
# ## Ideas to try
#
# - Track a renamed station through `station_names.csv` and see whether its ridership changed with the name.
# - Map `lines.geojson` with geopandas and colour each section by its `first_service` year.
# - Compare the tram with the metro, keeping out the months flagged `implausible_in_source`.
# - Look up home prices and rents near any station on [taza.ae](https://taza.ae/).
#
# **Credit:** Source: Taza (https://taza.ae), dubai-metro. Records: Roads and Transport Authority open data.
