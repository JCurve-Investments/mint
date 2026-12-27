"""planted faults through run() with faked sources"""
import sys,os,shutil,json,random
sys.dont_write_bytecode=True; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import refined as F
from datetime import date,timedelta,datetime
O=date.fromordinal
def world(**k):
    F.START=date(2027,12,1); F.LOG='/tmp/faultlog'; shutil.rmtree(F.LOG,ignore_errors=True); os.makedirs(F.LOG); json.dump(dict(files=F.rules()),open(F.LOG+'/frozen.json','w')); G.clear(); G.update(k)
G={}
def fake_test(T):
    n='v1' if T is F.V1 else 'l2'
    if G.get(n+'_gone') and TODAY[0]>=G[n+'_gone']: raise F.Late(n+' gone')
    end=G.get(n+'_end',date(2030,1,1)); D={}; dec=[]; g={}; d=date(2027,11,20)
    while d<min(TODAY[0],end):
        if d.weekday()<5: g[str(d)]=3600+d.day
        D[str(d)]=dict(void='',hash=n+str(d),note=f'gold to {max(g,default="2027-11-19")}; x',candidate='0.001',champion='0.001')
        for h in (0,6,12,18): dec.append(dict(book=f'btc {h:02d}',decision_utc=f'{d}T{h:02d}:00:00Z',held_weight=.5 if d.day%3 else 0,volatility=.03,quote='',price='100',note=''))
        d+=timedelta(1)
    return dict(decisions=dec,days=D,gold=g,column=T['column'])
def web(u):
    if 'coinbase' in u:
        a=int(datetime.strptime(u.split('start=')[1][:19],'%Y-%m-%dT%H:%M:%S').replace(tzinfo=F.UTC).timestamp()); b=a+3600*72
        H=G.get('cb_hole',()); return [[t,99,101,100,100+(t//3600)%5,1] for t in range(a,b,3600) if t not in H]
    if 'charts/v1/mark' in u:
        a,b=[int(x) for x in (u.split('from=')[1].split('&')[0],u.split('to=')[1])]; H=G.get('kr_hole',()); return dict(candles=[dict(time=t*1000,close=100.1+(t//3600)%5,high=106,low=99) for t in range(a,b+1,3600) if t not in H])
    if 'funding' in u: return dict(rates=[dict(timestamp=f'{TODAY[0]-timedelta(i)}T{h:02d}',relativeFundingRate=1e-6) for i in range(60) for h in range(24)])
    if 'GLDM' in u and G.get('gldm'): return dict(chart=dict(result=None))
    ts=[]; d=TODAY[0]-timedelta(200)
    while d<TODAY[0]:
        if F.nyse(d): ts.append(int(datetime(d.year,d.month,d.day,9,30,tzinfo=F.NY).timestamp()))
        d+=timedelta(1)
    return dict(chart=dict(result=[dict(timestamp=ts,indicators=dict(quote=[dict(close=[50.]*len(ts))]))]))
TODAY=[None]
class DT(datetime):
    @classmethod
    def now(c,tz=None): t=TODAY[0]; return datetime(t.year,t.month,t.day,13,tzinfo=F.UTC)
F.datetime=DT; F.web=web; F.paper_test=fake_test; F.time.sleep=lambda s:0
import io,contextlib
def go(days,**k):
    world(**k); out=[]
    for i in range(1,days+1):
        TODAY[0]=F.START+timedelta(i)
        s=io.StringIO()
        try:
            with contextlib.redirect_stdout(s): F.run()
        except SystemExit as e: out.append((str(TODAY[0]),str(e)))
        for l in s.getvalue().splitlines():
            if not l.startswith('SAVED'): out.append((str(TODAY[0]),l[:90]))
    I=F.read_inputs(); F.verify(); print(len(I),'days of',days,'| sources',[(x['day'],x['source']) for i,x in enumerate(I) if i==0 or I[i-1]['source']!=x['source']],'| notes',sorted({n for x in I for n in x['notes']+x['fund_notes']}),'| messages',len(out),out[:4])
st=lambda d,h:F.stamp(d)+3600*h
D=date(2027,12,10)
go(35)
go(35,cb_hole={st(D,h) for h in range(20,24)}); go(35,cb_hole={st(D,h) for h in range(4,12)}); go(35,kr_hole={st(D,h) for h in (5,6)})
go(35,gldm=1) if 0 else None
go(35,v1_end=date(2027,12,8)); go(40,v1_gone=date(2027,12,29)); go(35,l2_gone=date(2027,12,1),v1_end=date(2028,5,1)); go(15,l2_gone=date(2027,12,1))
# fund silent from day 10 on
w=F.web
F.web=lambda u:(dict(chart=dict(result=None)) if 'GLDM' in u and TODAY[0]>date(2027,12,12) else w(u)); go(30); F.web=w
# program dead 100 days then one run
world(); TODAY[0]=F.START+timedelta(3); F.run(); TODAY[0]=F.START+timedelta(100)
F.run()
# cut daily.csv
s=open(F.LOG+'/daily.csv').read(); open(F.LOG+'/daily.csv','w').write(s[:-37]); F.run(); print('cut file mended',open(F.LOG+'/daily.csv').read()==s)
