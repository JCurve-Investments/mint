"""News dates known beforehand. Jobs and CPI: release dates from ALFRED (St. Louis Fed). Fed: statement dates of scheduled meetings, federalreserve.gov. No prices."""
import re,subprocess,pandas as pd
def get(u,f): subprocess.run(['curl','-s','-m','60','-o',f,u],check=True); return open(f,encoding='utf8',errors='ignore').read()
R=[]
for k,rid in (('jobs',50),('cpi',10)):
    s=pd.to_datetime(pd.Series(re.findall(r'^(\d{4}-\d\d-\d\d)$',get(f'https://alfred.stlouisfed.org/release/downloaddates?rid={rid}&ff=txt',f'/tmp/gi/{k}.txt'),re.M))); s=s[(s>='2009-03-01')&(s<'2025-07-01')&(s.dt.dayofweek<5)]
    # one a month. jobs: first Thursday/Friday/other date of the month list; cpi: the last one up to the 20th, else the first later one
    for m,g in s.groupby(s.dt.to_period('M')):
        if k=='cpi': g=g[g.dt.day>=10]; h=g[g.dt.day<=20]; g=h.iloc[-1:] if len(h) else g[:1]
        for d in g[:1]: R.append((k,d+pd.Timedelta('8h30min')))
for y in range(2009,2026):
    t=get(f'https://www.federalreserve.gov/monetarypolicy/fomchistorical{y}.htm' if y<2021 else 'https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm',f'/tmp/gi/f{y}.txt')
    if y<2021:
        for b in re.split(r'<h5',t)[1:]:
            h=re.sub('<[^>]+>','',b[b.find('>')+1:b.find('</h5')]); d=re.findall(r'/(?:monetary|press/monetary/?)(20\d{6})a',b)
            if 'eeting' in h and 'nscheduled' not in h and d: R.append(('fed',pd.Timestamp(d[0])))
            else: print('skip',y,h.strip(),d[:1])
    else: 
        for d in sorted(set(re.findall(r'monetary(%d\d{4})a\.htm'%y,t))): R.append(('fed',pd.Timestamp(d)))
for y in (2020,):
    print(y,[str(d.date()) for k,d in R if k=='fed' and d.year==y])
def ft(d):
    if d.year>=2013: return '14h'
    return '12h30min' if d.strftime('%Y-%m-%d') in ('2011-04-27','2011-06-22','2011-11-02','2012-01-25','2012-04-25','2012-06-20','2012-09-13','2012-12-12') else '14h15min'
E=pd.DataFrame(R,columns=['k','t']); i=E.k=='fed'; E.loc[i,'t']=[d+pd.Timedelta(ft(d)) for d in E.t[i]]; E=E[(E.t>='2009-03-15')&(E.t<'2025-07-01')].drop_duplicates().sort_values('t'); E.to_csv('events.csv',index=False)
print(E.groupby([E.t.dt.year,'k']).size().unstack()); print(E[(E.k=='jobs')&((E.t.dt.day>10)|(E.t.dt.dayofweek!=4))].t.dt.strftime('%F %a').tolist()); print(E[E.k=='fed'].t.dt.strftime('%y%m%d').tolist()); x=E[E.k=='cpi'].t; print(x[(x.dt.day>17)].dt.strftime('%F').tolist())
