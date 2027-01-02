from test import *
h=np.load('/tmp/who/hist.npz'); V=lambda a,lo,hi,j=1:np.log(pd.Series(h[a][:,lo:hi,j].sum(1),DD).rolling(7).sum()+1); C=ctl(lp,sw); Y=fwd(lp,sw,5)
m=pd.read_parquet('/tmp/core/mind/cm.parquet'); m.index=pd.to_datetime(m.index); m.index=m.index.tz_localize(None) if m.index.tz is not None else m.index
ac=lambda c:std(np.log(m[c].astype(float).rolling(7).sum())).reindex(P.index).shift(1); E=C.assign(a=ac('AdrActCnt'),t=ac('TxCnt'))
s=std(V('D',0,6)).reindex(P.index); sc=std(V('D',0,6,0)).reindex(P.index)
for nm in('early','late','all'):
    z=Zs[nm]; show(nm+' small deliveries',link(s.shift(1),Y,C,z)); show(nm+'  after addresses and payments',link(s.shift(1),Y,E,z)); show(nm+'  addresses alone',link(E.a,Y,C,z)); show(nm+'  a week late',link(s.shift(8),Y,C,z)); show(nm+'  size 20-90 small+mid',link(std(V('D',0,10)).reindex(P.index).shift(1),Y,C,z)); breaks(s.shift(1),1,lp,sw,z,nm,nr=300)
    if nm!='all': worth((1+.5*s).clip(0,2).shift(2),'btc',slice('2015-10','2018') if nm=='early' else z,nm)
print({y:round(float(s.shift(1)[str(y)].corr(Y[str(y)],method='spearman')),2) for y in range(2012,2026)})
pd.DataFrame(dict(small_deliveries=s))['2012':].to_csv('small_deliveries_daily.csv',float_format='%.4f')
from scipy.stats import norm
T=dict(W1=(.078,.045),W2=(-.145,.112),W3=(-3.25,5.5),U1=(.005,.042),U2=(-.065,.107),U3=(-4.26,3.47),U4=(.031,.036),U5=(.032,.043),G1=(.054,.038),G2=(.066,.118),G3=(-.4,1.69),G4=(.021,.025)); p={k:2*norm.sf(abs(a/b)) for k,(a,b) in T.items()}; r=0
for i,k in enumerate(sorted(p,key=p.get)): r=max(r,min(1,(len(p)-i)*p[k])); print(k,round(p[k],3),'Holm',round(r,2),end='; ')
