"""Reviewer b, part 1: independent recount of zones, size cut, Holm/FDR, shrinkage; block lengths; Newey-West; calibration."""
import json,glob,os,numpy as np,pandas as pd
from scipy import stats as st, optimize as so
R='/home/user/mint/research/p226';RAW='/tmp/e8/raw'
V=json.load(open(f'{R}/out/verdicts.json'));T=pd.DataFrame(V['rows']).set_index('code')
E={};[E.__setitem__((e:=json.load(open(f)))['code'],e) for f in glob.glob(f'{R}/teams/*/entries/*.json')]
M=pd.read_parquet(f'{RAW}/t3/best.parquet').fillna(0)['2015-07-20':'2025-06-30'].best
def eq(b,n): return 36500*(n.mean()/n.std()*b.std()-b.mean())
def boot(b,n,L,B=3000,seed=5,circ=False):
    g=np.random.default_rng(seed);N=len(b);L=min(L,N//4);k=max(1,round(N/L));X=np.c_[b,b*b,n,n*n]
    a=g.integers(0,N if circ else N-L+1,(B,k));C=np.r_[np.zeros((1,4)),np.cumsum(np.r_[X,X[:L]],0)]
    m=(C[a+L]-C[a]).sum(1)/(k*L);s=36500*(m[:,2]/np.sqrt(m[:,3]-m[:,2]**2)*np.sqrt(m[:,1]-m[:,0]**2)-m[:,0]);v=eq(b,n);c=s-s.mean()
    return v,s.std(),v-np.quantile(c,.95),v-np.quantile(c,.05)
def nw(b,n,L=60):
    # influence function of the equal-risk gain, Newey-West
    sb,sn=b.std(),n.std();mn=n.mean();i=(n-mn)*sb/sn-(b-b.mean())+mn/sn*(((b-b.mean())**2-sb**2)/(2*sb))-mn*sb*((n-mn)**2-sn**2)/(2*sn**3)
    N=len(i);v=i@i/N
    for l in range(1,L+1): v+=2*(1-l/(L+1))*(i[l:]@i[:-l])/N
    return 36500*(v/N)**.5
rows=[]
for c,e in E.items():
    p=f'{RAW}/p226/{c}.parquet';r=e.get('real') or {};f=e.get('forecast') or {}
    o=dict(code=c,has=os.path.exists(p),v=None,cut=False,ent=r.get('eq_pp'),ese=r.get('se'))
    if o['has'] and r.get('window'):
        s=pd.read_parquet(p).r[r['window'][0]:r['window'][1]].dropna();b=M.reindex(s.index).fillna(0).values;n=s.values
        o['file_v']=eq(b,n) if n.std()>0 else None;q=(n-b).std()/b.std();o['ratio']=q
        if r.get('over_twin') is None and q>.25: n=b+(n-b)*.2/q;o['cut']=True
        o['v'],o['se'],o['lo'],o['hi']=boot(b,n,91)
        for L in (30,182): _,o[f'se{L}'],o[f'lo{L}'],o[f'hi{L}']=boot(b,n,L)
        o['nw']=nw(b,n);o['days']=len(b)
    rows.append(o)
A=pd.DataFrame(rows).set_index('code');J=T.join(A,rsuffix='_me');J.to_pickle('/tmp/work/revb/J.pkl')
print('entries',len(E),'series',A.has.sum(),'cuts',A.cut.sum())
J['dv']=J.gain-J.v
print('first gain differs from my recompute >.05 :');print(J[(J.dv.abs()>.05)][['zone','gain','v','file_v','ent','se','se_me','inside','cut','note']].round(2).to_string(max_colwidth=60))
print('missing series');print(J[~J.has][['zone','gain','forecast_p','note']].to_string(max_colwidth=70))
q=J[J.v.notna()&~J.inside&J.traded];print('se ratio vs mine 30/91/182/nw',[(q[k]/q.se).median().round(3) for k in ('se30','se_me','se182','nw')],[(q[k]/q.se).quantile([.1,.9]).round(2).tolist() for k in ('se30','se_me','se182','nw')])
z7=q[q.zone.str[0]=='7'];print('zone7 with hi>0 at L30/91/182/nw',[(z7[k]>0).sum() for k in('hi30','hi_me','hi182')],((z7.v+1.645*z7.nw)>0).sum(),len(z7),z7.index[(z7.hi_me>0)|(z7.hi182>0)|(z7.hi30>0)].tolist())
z2=q[q.zone.str[0]=='2'];print(z2[['gain','lo','lo30','lo_me','lo182','nw','p','rob']].to_string())
