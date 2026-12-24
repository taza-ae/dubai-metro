"""Clean the RTA station ridership files (Dubai Data portal) into one row per station and month.

Usage: put the two downloads in raw/ (any export date):
  raw/metro_passengers_trips_by_station_monthly_*.csv.gz
  raw/tram_passengers_trips_by_station_monthly_*.csv.gz
then run  python tools/build_ridership.py   (needs pandas, numpy, pyarrow).
Writes every table in ridership/: the monthly table (CSV and Parquet), the annual averages, the comparison with RTA's
published totals and the audit of the loads. ridership/NOTES.md explains every rule."""
import pandas as pd, numpy as np, calendar, glob, os
OUT='ridership'
M=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']
PARTIAL=0.5      # a day-load below half the month's median day is a partial load
DAILY_FROM='2024-06-12'  # first load timestamp of the day-by-day era (May 2024 onwards)
MIN_DAYS=15      # monthly total estimated only from at least this many valid days
CUT=0.5          # a station's figure below half of its other figure for the same period is a cut-off one
CUT_SHARE=0.9    # two sets of one load are one period in two halves when this share of stations is cut off in one of them

METRO_NAMES={ # name in the portal file -> station_id
'Rashidiya Metro Station':'centrepoint','Emirates Metro Station':'emirates','Airport Terminal 3 Metro Station':'airport-terminal-3',
'Airport Terminal 1 Metro Station':'airport-terminal-1','GGICO  Metro Station':'al-garhoud','Deira City Centre Metro Station':'city-centre-deira',
'Al Rigga Metro Station':'al-rigga','Union  Metro Station':'union','BurJuman Metro Station':'burjuman','ADCB Metro Station':'adcb',
'Al Jafiliya Metro Station':'max','World Trade Centre Metro Station':'world-trade-centre','Emirates Towers Metro Station':'emirates-towers',
'Financial Centre Metro Station':'financial-centre','Burj Khalifa/ Dubai Mall Metro Station':'burj-khalifa-dubai-mall',
'Business Bay Metro Station':'business-bay','Noor Bank Metro Station':'garmin','First Abu Dhabi Bank Metro Station':'equiti',
'Mall of the Emirates Metro Station':'mall-of-the-emirates','Sharaf DG Metro Station':'insurancemarket','Mashreq Metro Station':'insurancemarket',
'Dubai Internet City  Metro Station':'dubai-internet-city','Nakheel Metro Station':'al-fardan-exchange','DAMAC Properties Metro Station':'sobha-realty',
'Jumeirah Lakes Towers Metro Station':'dmcc','DMCC Metro Station':'dmcc','Nakheel Harbour & Tower Metro Station':'national-paints',
'Jabal Ali Metro Station':'national-paints','Ibn Battuta Metro Station':'ibn-battuta','Energy  Metro Station':'energy','Danube Metro Station':'danube',
'UAE Exchange Metro Station':'life-pharmacy','The Gardens Metro Station':'the-gardens','Discovery Gardens Metro Station':'discovery-gardens',
'Al Furjan Metro Station':'al-furjan','Jumeirah Golf Estates Metro Station':'jumeirah-golf-estates','Dubai Investment Park Metro Station':'dubai-investment-park',
'EXPO Metro Station':'expo-2020','Etisalat Metro Station':'e-and','Al Qusais  Metro Station':'al-qusais','Dubai Airport Free Zone Metro Station':'dubai-airport-free-zone',
'Al Nahda Metro Station':'al-nahda','Stadium Metro Station':'stadium','Al Qiyadah Metro Station':'al-qiyadah','Abu Hail Metro Station':'abu-hail',
'Abu Baker Al Siddique Metro Station':'abu-baker-al-siddique','Salah Al Din Metro Station':'salah-al-din','Baniyas Square Metro Station':'baniyas-square',
'Palm Deira Metro Station':'gold-souq','Gold Souq Metro Station':'gold-souq','Al Ras Metro Station':'al-ras','Al Ghubaiba Metro Station':'al-ghubaiba',
'Al Fahidi  Metro Station':'sharaf-dg','Oud Metha Metro Station':'oud-metha','Dubai Healthcare City Metro Station':'dubai-healthcare-city',
'Al Jadaf Metro Station':'al-jadaf','Creek Metro Station':'creek'}
TRAM_NAMES={'Al Sufouh':'tram-al-sufouh','Knowledge Village':'tram-knowledge-village','Media City':'tram-media-city','Palm Jumeirah':'tram-palm-jumeirah',
'Mina Seyahi':'tram-mina-seyahi','Marina Towers':'tram-marina-towers','Dubai Marina':'tram-dubai-marina','Dubai Marina Mall':'tram-dubai-marina-mall',
'Jumeirah Beach Residence 1':'tram-jbr-1','Jumeirah Beach Residence 2':'tram-jbr-2','Jumeirah Lakes Towers':'tram-jumeirah-lakes-towers'}
# months where the portal's own figures are implausible (see NOTES): network falls 70-95 % with service running
SUSPECT={'metro':[(2020,10),(2020,11),(2020,12),(2021,1),(2021,2),(2021,3),(2021,4)],
         'tram':'from-2020-10'}

def load(mode):
    if mode=='metro':
        f=glob.glob('raw/metro_passengers_trips_by_station_monthly_*.csv.gz')[0]
        d=pd.read_csv(f).rename(columns={'metro_station':'name'}); names=METRO_NAMES
    else:
        f=glob.glob('raw/tram_passengers_trips_by_station_monthly_*.csv.gz')[0]
        d=pd.read_csv(f).rename(columns={'tram_station':'name'}); names=TRAM_NAMES
    unk=set(d.name)-set(names); assert not unk, unk
    d['station_id']=d.name.map(names); d['mi']=d.month.map(M.index)+1
    d['k']=d.groupby(['load_timestamp','name']).cumcount()   # several day-blocks or copies inside one load
    d['block']=d.load_timestamp+'#'+d.k.astype(str)
    return d, os.path.basename(f)

def two_halves(a,b):
    """a, b: trips by station_id in two sets of one load. True when they are one period, each set cut off at the
    stations where the other is whole. Two different days differ far less, station by station."""
    lo,hi=np.minimum(a,b),np.maximum(a,b)
    return bool(((lo<CUT*hi).mean()>=CUT_SHARE) and (a>b).any() and (b>a).any())

def join_versions(d):
    """Where the source gives one month (monthly era) or one day (daily era, inside one load) in two versions and
    neither is the fuller one at every station, keep the larger figure of each station.
    Returns the rows with the joined version under the first block's id, and the blocks that were joined."""
    d=d.copy(); joined=set()
    S=d.groupby(['block','station_id']).trips.sum().unstack('block')
    I=d.groupby('block').agg(lt=('load_timestamp','first'),year=('year','first'),mi=('mi','first'),n=('station_id','nunique'))
    I=I[I.n>2]; I['monthly']=I['lt']<DAILY_FROM
    I['period']=[f'{r.year}-{r.mi}' if r.monthly else f'{r.lt}/{r.year}-{r.mi}' for r in I.itertuples()]
    for _,g in I.groupby('period'):
        blocks=[]
        for b in g.index:
            if not any(S[b].equals(S[c]) for c in blocks): blocks.append(b)   # exact copies are dropped elsewhere
        if len(blocks)<2: continue
        assert len(blocks)==2 or not g.monthly.any(), blocks
        for i,x in enumerate(blocks):
            for y in blocks[i+1:]:
                a,b=S[x],S[y]
                if x in joined or y in joined or (a>=b).all() or (b>=a).all(): continue
                if not g.monthly.all() and not two_halves(a,b): continue        # two different days in one load
                y_wins=set(S.index[b>a])
                drop=((d.block==x)&d.station_id.isin(y_wins))|((d.block==y)&~d.station_id.isin(y_wins))
                d=d[~drop]; d.loc[d.block==y,'block']=x; joined|={x,y}
    return d,joined

def build(mode):
    d,src=load(mode); given=d.groupby('block').agg(n=('station_id','size'),tot=('trips','sum'))
    first=d.groupby('block').agg(lt=('load_timestamp','first'),year=('year','first'),mi=('mi','first'))
    d,joined=join_versions(d); nst=d[d.load_timestamp>=DAILY_FROM].groupby('block').station_id.nunique().max()
    audit=[]; rows=[]
    B=d.groupby('block').agg(lt=('load_timestamp','first'),year=('year','first'),mi=('mi','first'),n=('station_id','size'),tot=('trips','sum')).reset_index()
    B['sig']=d.sort_values(['block','station_id']).groupby('block').apply(lambda x: hash(tuple(zip(x.station_id,x.trips))),include_groups=False).reindex(B.block).values
    B['era']=np.where(B['lt']>=DAILY_FROM,'daily','monthly')
    # 1) exact copies: identical station->trips vectors for the same month
    B['dup']=B.duplicated(['year','mi','sig'])
    # 2) monthly era: two versions of a month, one fuller at every station (or a repeated row) -> keep the fuller one
    mon=B[(B.era=='monthly')&~B.dup].copy(); mon['rank']=mon.groupby(['year','mi']).tot.rank(ascending=False,method='first')
    B['superseded']=B.block.isin(mon[mon['rank']>1].block)
    # 3) daily era: incomplete blocks and partial-day loads
    day=B[(B.era=='daily')&~B.dup].copy(); day['med']=day.groupby(['year','mi']).tot.transform('median')
    B['partial']=B.block.isin(day[(day.tot<PARTIAL*day.med)|(day.n<nst)].block)
    B['kept']=~(B.dup|B.superseded|B.partial)
    # the audit lists the sets as the source gives them, the second half of a joined pair included
    G=first.join(given).reset_index().merge(B[['block','dup','superseded','partial','kept']],how='left',on='block')
    G['joined']=G.block.isin(joined); G['era']=np.where(G['lt']>=DAILY_FROM,'daily','monthly')
    for c in ['dup','superseded','partial','kept']: G[c]=G[c].eq(True)
    assert (G.kept|G.dup|G.superseded|G.partial|G.joined).all()
    assert not (G.joined&(G.dup|G.superseded|G.partial)).any()
    for _,b in G.iterrows():
        audit.append(dict(mode=mode,load_timestamp=b['lt'],block=int(b.block.split('#')[1]),year=b.year,month=f'{b.year}-{b.mi:02d}',stations=b.n,
            network_trips=b.tot,era=b.era,action='joined: larger figure of each station' if b.joined else 'kept' if b.kept else ('dropped: exact copy' if b.dup else ('dropped: repeated row' if b.n<=2 else 'dropped: smaller second version') if b.superseded else 'dropped: partial load')))
    K=d[d.block.isin(B[B.kept].block)].merge(B[['block','era']],on='block')
    # names as given, per station-month
    nm=K.groupby(['station_id','year','mi']).name.agg(lambda s:'; '.join(sorted(set(s)))).rename('name_in_source')
    # monthly era: one block per month; a station that appears under two names in one block is summed
    a=K[K.era=='monthly'].groupby(['station_id','year','mi']).trips.sum().rename('trips').reset_index()
    a['days_observed']=np.nan; a['method']='monthly_total'
    # daily era
    dd=K[K.era=='daily']
    nd=dd.groupby(['year','mi']).block.nunique().rename('days_observed')
    sd=dd.groupby(['station_id','year','mi']).trips.agg(['sum','count']).reset_index().merge(nd.reset_index())
    sd['dim']=[calendar.monthrange(y,m)[1] for y,m in zip(sd.year,sd.mi)]
    sd['trips_per_day']=sd['sum']/sd.days_observed
    sd['trips']=np.where(sd.days_observed>=MIN_DAYS,np.round(sd.trips_per_day*sd.dim),np.nan)
    sd['method']=np.where(sd.days_observed>=MIN_DAYS,'scaled_from_days','too_few_days')
    out=pd.concat([a,sd[['station_id','year','mi','trips','days_observed','trips_per_day','method']]])
    out['dim']=[calendar.monthrange(y,m)[1] for y,m in zip(out.year,out.mi)]
    out['trips_per_day']=out.trips_per_day.fillna(out.trips/out.dim)
    out=out.merge(nm.reset_index(),how='left')
    def q(r):
        if mode=='metro' and (r.year,r.mi) in SUSPECT['metro']: return 'implausible_in_source'
        if mode=='tram' and (r.year,r.mi)>=(2020,10): return 'implausible_in_source'
        if r.method=='too_few_days': return 'too_few_days'
        if r.method=='scaled_from_days': return 'estimated'
        return 'ok'
    out['quality']=out.apply(q,axis=1); out['mode']=mode
    out['month']=[f'{y}-{m:02d}' for y,m in zip(out.year,out.mi)]
    out['source_file']=src
    return out, pd.DataFrame(audit), B

def annual(m):
    """Average trips a day per station and year over the usable months; the year's total when all 12 are usable."""
    u=m[m.quality.isin(['ok','estimated'])&m.trips.notna()].copy()
    u['year']=u.month.str[:4].astype(int); u['days']=pd.to_datetime(u.month+'-01').dt.days_in_month
    a=u.groupby(['mode','station_id','year']).agg(station_name=('station_name','first'),lines=('lines','first'),
        t=('trips','sum'),d=('days','sum'),months_used=('month','nunique')).reset_index()
    a['avg_daily_trips']=(a.t.astype(float)/a.d).round().astype(int)
    a['trips_year']=a.t.astype('Int64').where(a.months_used==12)
    return a[['mode','station_id','station_name','lines','year','avg_daily_trips','months_used','trips_year']]

def against_rta(m,t):
    """Recompute the columns of rta_published_totals.csv that come from the station files."""
    t=t.copy(); y=m.month.str[:4].astype(int)
    for i,r in t.iterrows():
        x=m[(m['mode']==r['mode'])&(y==r.year)]; full=x[x.trips.notna()]; n=full.month.nunique()
        t.loc[i,'months_in_portal']=n; t.loc[i,'months_usable']=x[x.quality.isin(['ok','estimated'])].month.nunique()
        t.loc[i,'portal_station_sum']=int(full.trips.sum()) if n==12 else np.nan
    t['ratio']=(t.portal_station_sum/t.rta_published_riders).round(3)
    for c in ['portal_station_sum','months_in_portal','months_usable']: t[c]=t[c].astype('Int64')
    return t

def main():
    res=[];aud=[]
    for mode in ['metro','tram']:
        o,a,B=build(mode); res.append(o); aud.append(a)
        print(mode, a.action.value_counts().to_dict())
    R=pd.concat(res).sort_values(['mode','station_id','month']); A=pd.concat(aud)
    R['trips']=R.trips.astype(float); R['days_observed']=R.days_observed.astype(float); R['trips_per_day']=R.trips_per_day.round(0).astype('Int64')
    st=pd.read_csv('network/stations.csv').set_index('station_id')
    R['station_name']=R.station_id.map(st.name_en); R['lines']=R.station_id.map(st.lines); assert R.station_name.notna().all()
    R=R[['mode','station_id','station_name','lines','month','trips','trips_per_day','days_observed','method','quality','name_in_source']]
    assert not R.duplicated(['mode','station_id','month']).any()
    R.to_csv(f'{OUT}/ridership_monthly.csv',index=False)
    m=pd.read_csv(f'{OUT}/ridership_monthly.csv'); m.to_parquet(f'{OUT}/ridership_monthly.parquet',index=False)
    annual(m).to_csv(f'{OUT}/ridership_annual.csv',index=False)
    against_rta(m,pd.read_csv(f'{OUT}/rta_published_totals.csv')).to_csv(f'{OUT}/rta_published_totals.csv',index=False)
    A.sort_values(['mode','load_timestamp','block']).to_csv(f'{OUT}/loads_audit.csv',index=False)

if __name__=='__main__': main()
