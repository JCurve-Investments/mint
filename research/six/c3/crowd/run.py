"""run.py dev | exam : prints links. exam opens 2013 on once."""
import sys,warnings; warnings.filterwarnings('ignore'); from lib import *
mode=sys.argv[1]; x=cot(); G=x.drop_duplicates('m').set_index('m').g; net,T,inc,YG=own(); T=T.rename(columns=lambda m:NM.get(m,m.replace('=F','')))
mm=pd.concat([cot('disagg'),cot('tff')]); mm=mm.drop_duplicates(['d','code'])
tg=aqr(); s=net.rolling(252).std().shift(1)*63**.5; on=pd.DataFrame({'Y2':net.resample('QS').sum()[lambda v:v.index>='2001-04-01']}); iq=[net.index[net.index>=q][0] for q in on.index]; on['Y2']/=s.reindex(iq).values
def dd(u): c=u.cumsum(); return (c-np.maximum(c.cummax(),0)).min()
on['fall']=net.resample('QS').apply(dd).reindex(on.index)/s.reindex(iq).values
z=inc/inc.rolling(252,min_periods=120).std(); al={}
rows=[]
for q in Q:
    u=snap(x,q); r=dict(q=q,n=len(u),C=gmean(u.z.abs(),G),F2=gmean(u.dg,G)); v=snap(mm,q); r['Cmm']=gmean(v.z.abs(),G)
    i=T.index[T.index<q]
    if len(i)>300:
        t=T.loc[i[-1]].dropna(); k=u.z.index.intersection(t.index); k=k[(t[k]!=0)]
        if len(k)>=15 and q>=pd.Timestamp('2001-01-01'): r['F3']=(np.sign(u.z[k])==np.sign(t[k])).mean(); r['str']=t.abs().mean()
        w=z.loc[i[-126:]]; w=w.loc[:,w.notna().sum()>100]
        if w.shape[1]>=15 and q>=pd.Timestamp('2001-01-01'): c=w.corr().values; r['F4']=c[np.triu_indices(len(c),1)].mean()
    rows.append(r)
D=pd.DataFrame(rows).set_index('q').join(tg).join(on); D.to_pickle('/tmp/crowd/D.pkl') if mode=='exam' else None
cut='2012-12-31'; S={'dev':D[:cut]} if mode=='dev' else {'dev':D[:cut],'exam':D['2013':],'all':D}
for k,d in S.items():
    print('##',k,d.index[0].date(),d.index[-1].date(),'markets',d.n.min(),d.n.max())
    f=lambda n,a,b,c=None:print(f'{n:46s} %+.3f (%.3f) n %d'%link(d[a],d[b],ctl=None if c is None else d[c]))
    f('MAIN C > AQR next quarter','C','Y'); f(' less own last year and quarter','C','Y',['y1','yq']); f(' C > my portfolio, net','C','Y2'); f(' C > deepest fall (minus=deeper)','C','fall')
    if d.Cmm.notna().sum()>12: f(' managed+leveraged C > AQR','Cmm','Y'); f(' managed+leveraged C > mine','Cmm','Y2')
    f('F2 money in > AQR','F2','Y'); f(' F2 > mine','F2','Y2'); f('F3 agreement > mine','F3','Y2'); f(' F3 > AQR','F3','Y'); f('F4 alikeness > mine','F4','Y2'); f(' F4 > AQR','F4','Y'); f(' own last year > AQR','y1','Y')
    e=d.dropna(subset=['C','Y']); h=e[e.C>=e.C.quantile(2/3)]; l=e[e.C<=e.C.quantile(1/3)]; w=e.Y.nsmallest(max(4,len(e)//10)).index
    print(f' mean Y high third {h.Y.mean():+.2f} ({h.Y.std()/len(h)**.5:.2f}), low third {l.Y.mean():+.2f} ({l.Y.std()/len(l)**.5:.2f}); worst {len(w)} quarters after high third {w.isin(h.index).sum()}; AQR Sharpe/y {e.Y.mean()/e.Y.std()*2:.2f}, mine {d.Y2.mean()/d.Y2.std()*2:.2f}; link mine-AQR {d.Y.corr(d.Y2):.2f}; C memory {e.C.autocorr(1):.2f}; C past year income {e.C.corr(e.y1,method="spearman"):+.2f}')
