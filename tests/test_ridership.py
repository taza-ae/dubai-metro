"""Tests of the ridership tables: python -m unittest discover tests (needs pandas, pyarrow).

The published tables are tested for the fault found in December 2023: a month in which part of the stations is whole and
part is cut off at a fraction of the month. The joining rule itself is tested on small made-up loads."""
import importlib.util
import pathlib
import unittest

import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("build_ridership", ROOT / "tools/build_ridership.py")
build = importlib.util.module_from_spec(spec)
spec.loader.exec_module(build)

USABLE = ["ok", "estimated"]
# Months in which many stations really fell to under half of the months around them, and why.
REAL_FALLS = {
    "2020-04": "movement restrictions of the pandemic; the metro was shut for most of the month",
    "2020-05": "movement restrictions of the pandemic",
}


def monthly():
    return pd.read_csv(ROOT / "ridership/ridership_monthly.csv")


def cut_off_stations(m, mode="metro", least=1000):
    """For each usable month: the stations standing under half of the median of the two months before and after.
    Stations with fewer than `least` trips a day around that month (Route 2020 before it opened) are left out."""
    x = m[(m["mode"] == mode) & m.quality.isin(USABLE)].pivot(index="month", columns="station_id", values="trips_per_day")
    out = {}
    for i, month in enumerate(x.index):
        around = x.iloc[[j for j in range(max(0, i - 2), min(len(x), i + 3)) if j != i]].median()
        out[month] = sorted(x.columns[(around >= least) & (x.loc[month] < 0.5 * around)])
    return out


class Tables(unittest.TestCase):
    def test_no_month_is_cut_off_at_part_of_the_stations(self):
        found = cut_off_stations(monthly())
        self.assertGreater(len(found), 80)
        for month, stations in found.items():
            if month not in REAL_FALLS:
                # three: the stations closed by the storm of April 2024
                self.assertLessEqual(len(stations), 3, f"{month}: {stations}")

    def test_the_check_would_have_caught_version_1_0(self):
        m = monthly()
        some = (m["mode"] == "metro") & (m.month == "2023-12") & m.station_id.isin(sorted(m[m["mode"] == "metro"].station_id.unique())[:23])
        m.loc[some, "trips_per_day"] = (m.loc[some, "trips_per_day"] * 0.35).round().astype(int)
        self.assertGreater(len(cut_off_stations(m)["2023-12"]), 10)

    def test_december_2023_stands_next_to_january_2024(self):
        m = monthly()
        p = m[m["mode"] == "metro"].pivot(index="station_id", columns="month", values="trips")
        self.assertGreaterEqual((p["2023-12"] / p["2024-01"]).min(), 0.7)
        self.assertEqual(int(p["2023-12"].sum()), 29_955_982)

    def test_a_month_is_never_below_a_load_it_was_made_from(self):
        """Months given as one total: the table has at least the trips of the largest set in the audit."""
        a = pd.read_csv(ROOT / "ridership/loads_audit.csv")
        largest = a[a.era == "monthly"].groupby(["mode", "month"]).network_trips.max()
        m = monthly()
        have = m[m.method == "monthly_total"].groupby(["mode", "month"]).trips.sum()
        self.assertEqual(set(largest.index), set(have.index))
        self.assertTrue((have >= largest).all())

    def test_annual_table_follows_from_the_monthly_one(self):
        want = pd.read_csv(ROOT / "ridership/ridership_annual.csv")
        got = build.annual(monthly()).reset_index(drop=True)
        self.assertEqual(want.fillna(-1).values.tolist(), got.astype(object).where(got.notna(), -1).values.tolist())

    def test_comparison_with_rta_follows_from_the_monthly_table(self):
        want = pd.read_csv(ROOT / "ridership/rta_published_totals.csv")
        got = build.against_rta(monthly(), want)
        for c in ["portal_station_sum", "ratio", "months_in_portal", "months_usable"]:
            self.assertEqual(want[c].fillna(-1).astype(float).tolist(), got[c].astype(float).fillna(-1).tolist(), c)

    def test_parquet_is_the_same_table(self):
        pd.testing.assert_frame_equal(monthly(), pd.read_parquet(ROOT / "ridership/ridership_monthly.parquet"), check_dtype=False)

    def test_figures_quoted_in_the_readme(self):
        text = (ROOT / "README.md").read_text()
        a = pd.read_csv(ROOT / "ridership/ridership_annual.csv")
        a = a[a["mode"] == "metro"].pivot(index="station_name", columns="year", values="avg_daily_trips")
        rows = [r.split("|")[1:5] for r in text.split("| Station | 2019 | 2022 | 2025 |")[1].splitlines()[2:8]]
        self.assertEqual(len(rows), 6)
        for name, *values in rows:
            self.assertEqual([int(v.replace(",", "")) for v in values], a.loc[name.strip(), [2019, 2022, 2025]].tolist(), name)
        for f in ["ridership_monthly", "loads_audit", "ridership_annual"]:
            n = len(pd.read_csv(ROOT / f"ridership/{f}.csv"))
            line = next(l for l in text.splitlines() if l.startswith(f"| [`ridership/{f}.csv`]"))
            self.assertIn(f"| {n:,} |", line)


def loads(*sets):
    """sets: (load time, year, month number, trips of stations a, b, c...) -> rows as load() returns them."""
    rows = []
    for k, (lt, year, mi, trips) in enumerate(sets):
        rows += [dict(load_timestamp=lt, block=f"{lt}#{k}", year=year, mi=mi, name=s, station_id=s, trips=t) for s, t in zip("abcdefghij", trips)]
    return pd.DataFrame(rows)


class Joining(unittest.TestCase):
    WHOLE = [100, 200, 300, 400, 500, 600, 700, 800, 900, 1000]

    def halves(self, share):
        return ([t if i < 6 else t * share for i, t in enumerate(self.WHOLE)], [t * share if i < 6 else t for i, t in enumerate(self.WHOLE)])

    def test_a_month_in_two_halves_becomes_whole(self):
        a, b = self.halves(0.33)
        d, joined = build.join_versions(loads(("2024-02-28", 2023, 12, a), ("2024-02-28", 2023, 12, b)))
        self.assertEqual(sorted(d.trips), self.WHOLE)
        self.assertEqual((d.block.nunique(), len(joined)), (1, 2))

    def test_a_day_in_two_halves_becomes_whole(self):
        a, b = self.halves(0.06)
        d, joined = build.join_versions(loads(("2025-06-29", 2025, 6, a), ("2025-06-29", 2025, 6, b)))
        self.assertEqual(sorted(d.trips), self.WHOLE)

    def test_two_different_days_in_one_load_stay_two_days(self):
        other = [t * (0.8 if i % 2 else 1.3) for i, t in enumerate(self.WHOLE)]
        d, joined = build.join_versions(loads(("2025-07-09", 2025, 7, self.WHOLE), ("2025-07-09", 2025, 7, other)))
        self.assertEqual((d.block.nunique(), len(joined)), (2, 0))

    def test_days_of_different_loads_are_not_joined(self):
        a, b = self.halves(0.06)
        d, joined = build.join_versions(loads(("2025-06-28", 2025, 6, a), ("2025-06-29", 2025, 6, b)))
        self.assertEqual(joined, set())

    def test_exact_copies_are_left_to_the_copy_rule(self):
        d, joined = build.join_versions(loads(("2024-03-08", 2024, 1, self.WHOLE), ("2024-03-08", 2024, 1, self.WHOLE)))
        self.assertEqual((d.block.nunique(), len(joined)), (2, 0))


if __name__ == "__main__":
    unittest.main()
