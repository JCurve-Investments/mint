"""python3 score.py minutes.parquet days.txt START END ; prints the frozen numbers only. minutes: index UTC open time, column o. Refuses protected days unless OWNER_YES_35=1 is set after the owner's written yes."""
import sys,os,numpy as np,pandas as pd
def pay(o,D):
    u=lambda d,h,m:pd.Timestamp(d.year,d.month,d.day,h,m,tz='America/New_York').tz_convert('UTC').tz_localize(None); R={}; p=None
    for d in D:
        try: a,s,e,x=(o[u(d,*q)] for q in((16,0),(15,55),(16,1),(17,0)))
        except KeyError: p=None; continue
        if p: R[d]=-np.sign(np.log(s/p))*np.log(x/e)*1e4
        p=a
    return pd.Series(R)
def main(f,g,a,b):
    if pd.Timestamp(b)>pd.Timestamp('2025-06-30') and os.environ.get('OWNER_YES_35')!='1': sys.exit('Protected days: needs decision 35.')
    D=pd.to_datetime([l.strip() for l in open(g) if l.strip()]); r=pay(pd.read_parquet(f).o,D)[a:b]; e1=r.std()/len(r)**.5; k=(r-r.mean()).groupby(r.index.to_period('M')).sum(); e=max(e1,(k**2).sum()**.5/len(r)); print(f'days {len(r)} mean {r.mean():+.2f} bp error {e:.2f}:', 'CONFIRMED before costs' if r.mean()>2*e else 'DEAD' if r.mean()<2 else 'CANNOT TELL')
if __name__=='__main__': main(*sys.argv[1:5])
