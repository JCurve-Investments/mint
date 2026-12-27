"""Scores the preserved smaller-start versions on days after a start date, from public daily and hourly prices. It reads files and prints; it trades nothing and changes no paper test.
python3 -B score.py <folder> <first day> [last day]     e.g.  python3 -B score.py /tmp/ext 2020-01-01 2025-06-26   (the used-up past, as a test)
The folder holds coinbase_btcusd_1h.csv, binance_btcusdt_1h.csv (open_time, open, high, low, close; full history from 2015), GLD.csv (date, close) and dtb3.csv (date, rate)."""
import sys,os,json; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
from own import *
def load(d,last=None):
    rd=lambda f:pd.read_csv(f,index_col=0,parse_dates=True); a,b=[rd(f'{d}/{f}').astype(float) for f in('coinbase_btcusd_1h.csv','binance_btcusdt_1h.csv')]; x=pd.concat([a[a.index<b.index[0]],b]).close; x.index=x.index.floor('h'); x=x[~x.index.duplicated(keep='last')]
    end=(pd.Timestamp(last)+pd.Timedelta('1D')) if last else x.index[-1].floor('D'); D0=RD[0]; ix=pd.date_range(D0,end-pd.Timedelta('1h'),freq='h'); days=pd.date_range(D0,end-pd.Timedelta('1D')); prev=x[:D0-pd.Timedelta('1h')]; first=prev.iloc[-1]; gap=x.reindex(ix).isna(); c=x.reindex(ix).ffill().fillna(first)
    g=rd(f'{d}/GLD.csv').close.dropna(); g.index=g.index.normalize(); g=g[g.index<=days[-1]]; t=pd.to_numeric(rd(f'{d}/dtb3.csv').iloc[:,0],errors='coerce').dropna(); ir=np.maximum(t.reindex(pd.date_range(t.index[0],days[-1])).ffill()/100-.0025,0).reindex(days).values/365; z=np.zeros(len(days))
    print('hours without a price since 2016:',int(gap['2016':].sum()),'| last gold day',g.index[-1].date(),'| last T-bill day',t.index[-1].date()); return NS(p=np.r_[first,c.values],g=g,ir=ir,res=ir,kd=z),days
def book(M,name,shift,kb=1.):
    """full trend's Bitcoin half and gold half without coins, crash orders and funding, which are the same in all versions"""
    p=M.p; q=p[np.clip(np.arange(len(M.ir))*24+shift,0,len(p)-1)]; mode,t=MODE[name]; v=np.nan_to_num(eng.evol(q),nan=.04); w=hold(q,roll(q,200),eng.evol(q),mode,t,1.,True,np.ones(len(q),bool)); r=np.r_[q[1:]/q[:-1]-1,0.]; k=np.abs(np.diff(np.r_[0.,w])); return M.ir+.5*kb*(w*(r-M.ir)-k*(.0008+.02*v))
def gain(x,y,c):
    """advantage at equal swing in points a year, with its error from 91-day blocks"""
    u=(x-c).std()/(y-c).std(); d=x-(c+u*(y-c)); return dict(points=round(36500*d.mean(),2),error=round(36500*d[eng.cb(len(d),3000)].mean(1).std(),2) if len(d)>=182 else None,fall=round(float(fall(x)),2),fall_of_rival=round(float(fall(c+u*(y-c))),2),swing_kept=round(u,2))
if __name__=='__main__':
    import hashlib; F=json.load(open(H+'/FROZEN.json')) if os.path.exists(H+'/FROZEN.json') else {}
    for f,h in F.get('sha256',{}).items(): assert hashlib.sha256(open(H+'/'+f,'rb').read()).hexdigest()==h,f+' was changed after the freeze'
    M,days=load(sys.argv[1],sys.argv[3] if len(sys.argv)>3 else None); calendar(days); on=days>=pd.Timestamp(sys.argv[2]); on[-1]=False; wg,vg,pg,ses=gold2(M,False); I=NS(wg=wg,pg=pg,ses=ses); c=M.ir[on]; S=range(-12,12)
    # wealth in 24 equal parts, one for each order hour
    X={n:np.mean([core(M,I,n,shift=s)[0] for s in S],0)[on] for n in('base','A2')}; Y={n:np.mean([book(M,n,s) for s in range(24)],0)[on] for n in('base','A2','A3')}
    out={'days':int(on.sum()),'PRIMARY CORE half dose (A2), mean of 24 order hours':gain(X['A2'],X['base'],c),'CORE half dose, its own hour':gain(core(M,I,'A2')[0][on],core(M,I,'base')[0][on],c),'full trend half dose (A2), mean of 24 hours':gain(Y['A2'],Y['base'],c),'second reading: full trend no stacking (A3)':gain(Y['A3'],Y['base'],c)}
    p=M.p[::24][:-1]; v=eng.evol(p); z=np.full(len(p),np.nan); z[30:]=(p[30:]/p[:-30]-1)/(v[30:]*30**.5); y=np.clip(np.r_[p[1:]/p[:-1]-1,np.nan]/v,-8,8); k=on&np.isfinite(y)&(z>0); s,w=k&(z>1),k&(z<=1)
    if s.sum()>20 and w.sum()>20: out['link: a strong rise pays more than a weak one, % of a day swing']=dict(strong=round(100*y[s].mean(),1),weak=round(100*y[w].mean(),1),difference=round(100*(y[s].mean()-y[w].mean()),1),plain_error=round(100*(y[s].var()/s.sum()+y[w].var()/w.sum())**.5,1))
    print(json.dumps(out,indent=1))
