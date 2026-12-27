"""Claim 4: free cash of full trend + crash orders in an own hourly ledger of SPEC_V2 (24 h moves), and the comparison at equal swing"""
from eng import *
import sys
O={}
def ledger(start,end,crash=.10,fund=.03,rule=.5,ma=200,goldk='gld',crashret=None,credit=False):
    D=build(rule,ma=ma,goldk=goldk,fund=fund); H=D['H']; h0=int((pd.Timestamp(start)-H.index[0])/pd.Timedelta('1h')); h1=int((pd.Timestamp(end)-H.index[0])/pd.Timedelta('1h'))+24; c=H.c.values; days=D['days']; w6=D['wb']; pw=D['inforce']; g=np.r_[1,np.cumprod(1+D['rg'])[1:]]; sb=D['sb']; d0=int((pd.Timestamp(start)-days[0]).days)
    P=c[h0-1]; E=1.; Cx=.24; Ck=.135; Dx=0.; Tb=None; w=w6[4*d0-1]; G=.5*pw[d0-1]; Q=.5*w-.375; Tb=1-Cx-Ck-G; order=None; rec=np.zeros((h1-h0,6)); gp=g[d0-1]; ser=[]; Eday=1.; moves=0
    for h in range(h0,h1):
        t=h-h0; hod=t%24; d=d0+t//24
        # signals act at the start of 00,06,12,18 on prices known then
        if hod==0:
            # gold: size in force after the finished session (previous day), done at 00:00
            if t>0:
                dd=d-1
                want=.5*pw[dd]*E
                if D['ses'][dd] and (abs(pw[dd]-(pw[dd-1]))>1e-9 or abs(want-G)>.02*E): k=abs(want-G)*.0005; Tb-=want-G+k; G=want
            E=Tb+Dx+Cx+Ck+G; S=Cx+Ck
            if abs(S-.375*E)>.0375*E:
                x=.375*E-S; k=abs(x)*.0012
                if x<0: Cx+=x; Dx-=x+k; Q-=x
                else: y=min(x,max(Dx,0)); Cx+=y; Dx-=y+k; Ck+=x-y; Tb-=(x-y); Q-=x
            if order is None and (Cx<.168*E or Cx>.312*E or abs(Dx)>.05*E): order=h+24; moves+=1
        if order is not None and h>=order:
            if abs(Dx)>.05*E: Tb+=Dx; Dx=0.
            if Cx<.168*E or Cx>.312*E: y=.24*E-Cx; Cx+=y; Ck-=y; k=abs(y)*.0015; Tb-=k
            order=None
        if hod%6==0:
            nw=w6[4*d+hod//6]; X=.5*nw*E; S=Cx+Ck; tr=abs(nw-w)>1e-9
            if tr or (hod==0 and abs(S+Q-X)>.02*E): q=X-S-Q; Dx-=abs(q)*(.0008+.02*sb[4*d+hod//6]); Q+=q
            w=nw
        r=c[h]/P-1; P=c[h]; f=D['F'][d]/8760; Dx+=Q*r-Q*f; Q*=1+r; Cx*=1+r; Ck*=1+r-.0025/8760; cd=crash*E
        T=D['T'][d]/24; Tb+=max(Tb-cd,0)*(T-.0025/8760)-G*.001/8760+min(Dx,0)*0; Dx+=min(Dx,0)*(T+.05/8760)
        if hod==23: G*=1+D['rg'][d]
        if crashret is not None and hod==23: Tb+=crashret[d]*E
        E=Tb+Dx+Cx+Ck+G; free=Tb+min(Dx,0); rec[t]=free/E,Tb/E,Dx/E,(Cx+Ck)/E,G/E,E
    R=pd.DataFrame(rec,pd.date_range(start,periods=len(rec),freq='h'),columns=['free','tb','dx','coin','gold','E']); e=R.E.values[23::24]; return R,pd.Series(np.r_[e[0],e[1:]/e[:-1]]-1,pd.date_range(start,periods=len(e))),moves
s=cut(pd.read_csv('/home/user/mint/research/grand3/portfolio/out/daily.csv',index_col=0,parse_dates=True)); al=pd.date_range('2015-07-21','2025-06-30'); cr=(s['crash orders cautious']).reindex(al).fillna(0).values
A,B='2020-01-01','2025-06-26'; S={}
for nm,k in {'refined MINT':dict(rule=1.,crash=0.),'MINT+200 no crash':dict(crash=0.),'full trend + crash':dict(crashret=cr),'real funding':dict(crashret=cr,fund='real'),'MA150':dict(crashret=cr,ma=150),'MA250':dict(crashret=cr,ma=250),'MA100':dict(crashret=cr,ma=100),'MA300':dict(crashret=cr,ma=300)}.items():
    R,x,m=ledger(A,B,**k); S[nm]=x; dm=R.free.resample('D').min(); O[nm]=dict(ret=cagr(x),fall=mdd(x),free_mean=float(R.free.mean()),free_min=float(R.free.min()),when=str(R.free.idxmin()),days_under_10=int((dm<.10).sum()),tb_min=float(R.tb.min()),moves=m,intraday_close_fall=100*float((1-R.E/R.E.cummax()).max())); print(nm,O[nm],flush=True)
R,x,m=ledger('2015-10-01',B,crash=.1); dm=R.free.resample('D').min(); O['since 2015']=dict(ret=cagr(x),fall=mdd(x),free_min=float(R.free.min()),when=str(R.free.idxmin()),days_under_10=int((dm<.1).sum())); print(O['since 2015'])
T=pd.Series(bill(S['refined MINT'].index),S['refined MINT'].index); a=S['full trend + crash']
def epi(r):
    e=(1+r).cumprod(); pk=e.cummax().clip(lower=1); u=e/pk-1; o=[]; g=(u==0).cumsum()
    for _,z in u.groupby(g): o.append((round(-100*z.min(),1),str(z.index[0].date()),str(z.idxmin().date())))
    return sorted(o,reverse=True)[:6]
for k in('refined MINT','MINT+200 no crash','full trend + crash'): O['falls '+k]=epi(S[k]); print(k,O['falls '+k])
def eq(a,b,nm):
    xa,xb=a-T,b-T; k=xb.std()/xa.std(); d=(k*xa-xb).values; o=dict(points=float(d.mean()*36500),se=bse(d)*36500,sharpe=[float(z.mean()/z.std()*365**.5) for z in(xa,xb)]); O['equal swing against '+nm]=o; print(nm,o)
c=pd.read_csv('/home/user/mint/research/refine/final/out/candidates_daily.csv',index_col=0,parse_dates=True); c=cut(c)
for k in('refined MINT','MINT+200 no crash'): eq(a,S[k],k)
for k in('Original Best MINT','Original CORE','Refined CORE','Original GROWTH','Refined GROWTH','60% refined MINT + 200-day'): eq(a,c[k].reindex(a.index),k)
cross=float(np.corrcoef(a,c['Full trend + crash orders'].reindex(a.index))[0,1]); O['link with saved series']=cross; print(cross)
a.to_csv(OUT+'d1_series.csv'); json.dump(O,open(OUT+'d1_ledger.json','w'),indent=1,default=float)
