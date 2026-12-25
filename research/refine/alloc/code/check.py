"""Checks: no future data in moving splits, simulator against plain numpy, S-A rebuilt with a plain daily money ledger, daily file adds up."""
import p2; from base2 import *; from sim import paths; O={}
b,g,r,_=halves(M3); b,g=b[START:],g[START:]
def ad(b,g):
    d=b.index; x=pd.Series(np.nan,d)
    for t0 in d[d.day==1]:
        i=d.get_loc(t0)
        if i>=365: u,v=b.values[i-365:i],g.values[i-365:i]; x.iloc[i]=v.std()/(u.std()+v.std())
    return x.ffill()
x0=ad(b,g); b2=b.copy(); b2['2022-03-15':]*=3; x1=ad(b2,g); d=(x0-x1).abs(); O['split first moves after a change on 2022-03-15']=str(d[d>1e-12].index[0].date())
z=(TB+1.*(K.ledger(M3,m2['wb'],m2['wg'],'best').total.reindex(TB.index)-TB)).values; J=cboot(len(z),20,seed=3); J=np.c_[J,cboot(len(z),20,seed=4)][:,:3650]; q=paths(J,z,np.full(20,1e-5)); v=z[J]+1e-5; O['simulator against numpy, largest gap']=[float(np.abs(q[:,0]-100*cagr(v[:,:2008])).max()),float(np.abs(q[:,1]-100*mdd(v[:,:2008])).max()),float(np.abs(q[:,3]-100*mdd(v)).max())]
# S-A by a plain loop: gold future P&L, cash interest, jobs
L=K.ledger(M3,m2['wb'],m2['wg'],K.VARIANTS['best']|dict(gold_side=.0002,gold_vol_slip=0.,gold_fee=0.)).reindex(TB.index); gn=pd.Series(.5*np.r_[0,m2['wg'][:-1]],M3.days).reindex(TB.index); o=[]
irn=pd.Series(np.maximum(M3.ir,0),M3.days).reindex(TB.index)
kk,rr=level(xK,.5),level(xR,.5)
for d in TB.index:
    a=L.loc[d]; bitcoin=a.btc-a.btc_cost+a.funding; gold=a.gold-a.gold_cost; interest=a.interest+gn[d]*irn[d]; fin=gn[d]*(irn[d]+.0055/365); o.append(bitcoin+gold+interest-fin+kk[d]+.35*rr[d]+a.fees)
o=pd.Series(o,TB.index); s=p2.build('S-A no insurance fund',M3); O['S-A plain loop against the program, points a year, largest day']=[36500*float((o-s).mean()),100*float((o-s).abs().max())]
c=pd.read_csv(OUT+'candidates_daily.csv',index_col=0,parse_dates=True); O['daily file']=dict(rows=len(c),last=str(c.index.max().date()),MINT=100*float(cagr(c['MINT original']['2020':'2025-06-26'])))
save('check',O); print(json.dumps(clean(O),indent=1))
f=pd.read_csv(OUT+'frontier.csv'); print(f[f.insurance_fund==False][['target','sized_by','Bitcoin -50% in a day','Bitcoin -40%, gold -15%','exchange fails, quiet day','points_missing_to_30','sharpe_of_mix_planned','extra_unlinked_sharpe_for_30_1','chance_loss_5y','bad_fall_5y_1in20']].to_string())
