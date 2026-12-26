"""Test S from the tape: exclusive brackets of one event, prices really hit within the same 5 (or 1) minutes. usage: sets.py design|late"""
import sys;sys.path.insert(0,__file__.rsplit('/',1)[0])
from lib import *
which=sys.argv[1]; M=markets(); D0=pd.Timestamp('2024-07-01',tz='UTC'); M=M[M.close<D0] if which=='design' else M[M.close>=D0]
M['k']=M.ticker.str.rsplit('-',n=1).str[1].str[0]; e=M.groupby('event').k.agg(B=lambda s:(s=='B').sum(),T=lambda s:(s=='T').sum(),n='size')
ex=e[(e.B>=3)&(e['T']<=2)&(e.B+e['T']==e.n)]; M=M[M.event.isin(ex.index)]; print('exclusive bracket events',len(ex))
t=cached(which); t=t[t.event.isin(set(M.event))].copy(); out={}
for mins in(5,1):
    t['w']=t.ts.dt.floor(f'{mins}min')
    # YES price hit: seller took -> bid; buyer took -> ask
    for nm,z in(('sell all at bids',t[~t.yes].assign(py=lambda x:100-x.c)),('buy all at asks',t[t.yes].assign(py=lambda x:x.c))):
        g=z.sort_values('ts').groupby(['event','w','ticker'],observed=True).agg(py=('py','last'),n=('n','last')).reset_index()
        g['f']=tfee(g.py); a=g.groupby(['event','w'],observed=True).agg(k=('py','size'),s=('py','sum'),f=('f','sum'),n=('n','min')).reset_index()
        a['cat']=a.event.map(M.drop_duplicates('event').set_index('event').cat)
        if nm[0]=='s': a['gain']=a.s-a.f-100; full=a[a.k>=2]
        else: a['tot']=a.event.map(ex.n); full=a[a.k==a.tot]; full=full.assign(gain=100-full.s-full.f); 
        h=full[full.gain>0]; first=h.drop_duplicates('event'); full=full.assign(gross=full.gain+full.f)
        nxt=full.merge(h[['event','w']].assign(w=lambda x:x.w+pd.Timedelta(minutes=mins)),on=['event','w']); nh=nxt[nxt.gain>0]
        per=dict(hits_with_prints_next_window=len(nxt),next_window_still_pays=len(nh),dollars_next_window=float((nh.gain*nh.n).sum()/100))
        out[f'{nm}, {mins} min']=dict(**per,windows=len(full),events=int(full.event.nunique()),gross_positive=int((full.gross>0).sum()),hits=len(h),hit_events=int(h.event.nunique()),median_gain_cents=float(h.gain.median()) if len(h) else 0,median_sets=float(h.n.median()) if len(h) else 0,dollars_all=float((h.gain*h.n).sum()/100),dollars_first_per_event=float((first.gain*first.n).sum()/100),by_cat=h.groupby('cat').size().to_dict())
json.dump(out,open(__file__.rsplit('/',1)[0]+f'/out/sets_{which}.json','w'),indent=1); print(json.dumps(out,indent=1))
