"""S: brake and 200-day rule halving the same position twice, against halving once"""
from h3 import *
import eng
src=inspect.getsource(eng.book.py_func); src=src[src.index('def book'):]; old='*(.5 if b else 1.)*(.5 if l else 1.)'; assert src.count(old)==1
n_=dict(np=np); exec(src.replace('def book','def once').replace(old,'*(.5 if (b or l) else 1.)'),n_); once=njit(n_['once'])
I=allin(M); b0=eng.book; r0=ret(v2(M,I['e'])); eng.book=once; I1=inputs(M,True,True); eng.book=b0; r1=ret(v2(M,I1)); 
for a in (LG,A): x,y_=r0[a:Z],r1[a:Z]; k=x.std()/y_.std(); ir=pd.Series(M.ir,DAYS)[a:Z]; z=ir+k*(y_-ir); df=np.log1p(z.values)-np.log1p(x.values); ix=cb(len(df)); e=36500*df[ix].mean(1).std(); print(a,'twice',cagr(x),fall(x),'once',cagr(y_),fall(y_),'at equal swing gain',36500*df.mean(),e,'swing',x.std()*1910,y_.std()*1910)
i0=DAYS.get_loc(T(LG)); 
wq=(I1.wb-I['e'].wb).reshape(-1,4).mean(1); on=pd.Series(np.abs(wq)>.01,DAYS); on.iloc[:i0]=False; sp=spells(pd.Series(on.values).rolling(21,center=True,min_periods=1).max().values>0); df=(r1-r0).values; EV=pd.DataFrame([dict(start=str(DAYS[a].date()),days=b-a,points=100*df[a:b].sum()) for a,b in sp]); print(EV.round(2).to_string())
def sh(q,coin,f):
    v=evol(q); s=np.zeros(len(q)); s[30:]=q[30:]>q[:-30]; m=pd.Series(q).rolling(200).mean().values; lo=np.where(m==m,q<m,False); ann=365. if coin else 252.; H=f(q,s,v,lo,.4 if coin else .12,ann,True,True,.15,False)[0]; r=q[1:]/q[:-1]-1; h=H[:-1]; c=(.0008 if coin else .0003)+.02*v[1:]*0; x=(h*r-np.abs(np.diff(H,prepend=0))[:-1]*c)[200:]; return x
def shp(x,ann): return x.mean()/x.std()*ann**.5 if x.std()>0 else np.nan
rows=[]
for k,s in MK.items():
    if k=='BTC' or len(s)<700: continue
    coin=k[:5]!='other'; an=365 if coin else 252; q=s.values/s.values[0]; g=shp(sh(q,coin,once),an)-shp(sh(q,coin,b0),an); lr=np.diff(np.log(q)); sg=[]
    for _ in range(40 if not coin else 200): z=np.exp(np.r_[0,np.cumsum(rng.permutation(lr))]); sg.append(shp(sh(z,coin,once),an)-shp(sh(z,coin,b0),an))
    rows.append(dict(market=k,real=g,shuffled=np.mean(sg),luck=np.std(sg)))
X=pd.DataFrame(rows); X['net']=X.real-X.shuffled; X.round(4).to_csv(HO+'halve_once.csv',index=False)
for g in('coin','other'): u=X[X.market.str.startswith(g)]; print(g,len(u),u[['real','shuffled','net']].mean().round(4).to_dict(),'error if markets independent',u.net.std()/len(u)**.5,'share better',(u.net>0).mean())
