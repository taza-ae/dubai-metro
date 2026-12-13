"""Checks run before each release: python tools/check.py (needs pandas)."""
import json, sys, pandas as pd
ok = True
def check(cond, msg):
    global ok
    print(('ok    ' if cond else 'FAIL  ') + msg); ok &= bool(cond)
for f in ['network/stations.csv','network/station_names.csv','network/events.csv','ridership/ridership_monthly.csv',
          'ridership/ridership_annual.csv','ridership/rta_published_totals.csv','ridership/loads_audit.csv']:
    b = open(f,'rb').read(); check(not b.startswith(b'\xef\xbb\xbf'), f'{f}: UTF-8 without BOM'); pd.read_csv(f)
st = pd.read_csv('network/stations.csv'); m = pd.read_csv('ridership/ridership_monthly.csv')
check(st.station_id.is_unique, 'station ids unique')
check(set(m.station_id) <= set(st[st.status=='open'].station_id), 'every ridership station is an open station')
check(st[st.status=='open'].gtfs_stop_ids.notna().all(), 'every open station joins to RTA GTFS stops')
check(not m.duplicated(['mode','station_id','month']).any(), 'no duplicate (station, month)')
check(m.quality.isin(['ok','estimated','too_few_days','implausible_in_source']).all(), 'quality values known')
check((m[m.quality=='too_few_days'].trips.isna()).all(), 'no monthly total where fewer than 15 days')
L = json.load(open('network/lines.geojson'))['features']; S = json.load(open('network/stations.geojson'))['features']
ids = set(st.station_id)
check(all(f['properties']['from_station'] in ids and f['properties']['to_station'] in ids for f in L), 'line ends are stations')
check(all(f['properties']['status']=='planned' for f in L if f['properties']['line']=='blue'), 'Blue Line marked planned')
check(all(f['properties'].get('first_service') for f in L if f['properties']['status']=='open'), 'open sections have a first-service date')
check(len(S) == len(st), 'stations.geojson matches stations.csv')
ar = st.name_ar.dropna(); check(ar.str.contains('[؀-ۿ]').all(), 'Arabic names are Arabic script')
bad = [c for c in list(st.columns)+list(m.columns) if any(k in c.lower() for k in ('building','distance','nearest','within'))]
check(not bad, 'no building or distance fields')
t = pd.read_csv('ridership/rta_published_totals.csv'); e = t[(t.year<=2019)]
check(((e.ratio-1).abs() < 0.01).all(), 'station sums match RTA published totals within 1% for 2018-2019')
sys.exit(0 if ok else 1)
