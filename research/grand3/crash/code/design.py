"""Design on spent data (b, o): fixed, shock-adaptive depth, ladder, prediction inside the slots, age. Strict money rule."""
from port import *
from strict import prep,book
import warnings;warnings.filterwarnings('ignore')
D=(.08,.12,.16);H=(('2018','2020-12-31'),('2021','2022-12-31'),('2023','2025-06-30'))
def rows_(k):
    X=[]
    for dep in D: r=prep(k,dep);e=L(k,dep)[['sym','ts','med15','br5','dbr','btc60','own15','own5','own1440','dist','vr15','qv24','btc15','btc1440','through']];r=r.merge(e,on=['sym','ts']);r['dep']=dep;X.append(r)
    r=pd.concat(X,ignore_index=True).sort_values('ts',kind='stable').reset_index(drop=True);cp,op,bp,brp=paths(r);ref=(r.ref/r.e-1).values;c=np.asarray(cost(r,k))
    for n,kw in(('half',{}),('full',dict(frac=1.))): J,px=exit_rule(cp,op,brp,ref,**kw);r['y_'+n]=px-c;r['ex_'+n]=r.ts.values+J*60000
    r['low']=np.nanmin(cp,1);return r.drop(columns=['cp','op','bp','brp'])
def ev(lab,r,w,ex='half',key='nears',cap=.10,mult=None):
    r=r.reset_index(drop=True);z=book(r,r['ex_'+ex].values,w,cap=cap,key=key);y=r['y_'+ex].values[z];ww=w*(mult[z] if mult is not None else 1);x=ser(r.ts[z],ww*y);q=st(x);show(f"{lab} {ex} {100*w:.1f}% n {z.sum()} net {100*y.mean():.2f} win {(y>0).mean():.2f} low {100*r.low[z].mean():.1f} "+'/'.join(f"{st(x,a,b)['pts']:.1f}" for a,b in H),q);return z
if __name__=='__main__':
    for k in sys.argv[1]:
        r=rows_(k);print('\n==',k)
        for w in(.005,.01):
            for ex in('half','full'):
                for dep in D: ev(f'fixed {dep}',r[r.dep==dep],w,ex)
                q=np.select([r.med15<-.05,r.med15<-.03],[.16,.12],.08);ev('adaptive to median 15 min fall',r[r.dep==q],w,ex)
                q=np.select([r.br5>=.5,r.br5>=.2],[.16,.12],.08);ev('adaptive to share down 5%',r[r.dep==q],w,ex)
                q=np.select([r.vol60 if 0 else r.vol>=.004],[.12],.08);ev('adaptive to own volatility',r[r.dep==q],w,ex)
                a,b=r[r.dep==.08],r[r.dep==.16];za=book(a,a['ex_'+ex].values,w,cap=.05,key='nears');zb=book(b,b['ex_'+ex].values,w,cap=.05,key='nears');x=ser(a.ts[za],w*a['y_'+ex][za])+ser(b.ts[zb],w*b['y_'+ex][zb]);show(f'ladder half 8, half 16 {ex} {w}',st(x))
        # when to stay out: by age, and by walk-forward expected net
        from sklearn.linear_model import Ridge
        V=['br','dbr','br5','med15','btc15','btc60','btc1440','own15','own5','own60','own1440','dist','vol','vr15','qv24','age']
        for dep in(.08,.12):
            q=r[r.dep==dep].dropna(subset=V).reset_index(drop=True)
            for a in(5,15,30): ev(f'{dep} only after {a} min of gate',q[q.age>=a],.01)
            yr=pd.to_datetime(q.ts,unit='ms').dt.year.values;p=np.full(len(q),np.nan);m=np.full(len(q),np.nan)
            for y in range(2021 if k=='b' else 2022,2026):
                tr=q.ts.values<pd.Timestamp(f'{y}-01-01').value//10**6-2*86400000;te=yr==y
                if te.sum()==0: continue
                rk=lambda M:np.stack([np.searchsorted(np.sort(q[v].values[tr]),q[v].values[M])/tr.sum()-.5 for v in V],1);w8=1/q.groupby(q.ts//86400000).ts.transform('size').values[tr]**.5;f=Ridge(alpha=30).fit(rk(tr),np.clip(q.y_half.values[tr],-.15,.15),sample_weight=w8);p[te]=f.predict(rk(te));ptr=np.sort(f.predict(rk(tr)));m[te]=np.searchsorted(ptr,p[te])/len(ptr)
            o=q[np.isfinite(m)];mm=m[np.isfinite(m)];print('   walk forward from',o.m.min());ev(f'{dep} same span, no prediction',o,.01);ev(f'{dep} leave out lowest quarter by expected net',o[mm>=.25],.01);ev(f'{dep} size .5 to 1.5 by expected net',o,.01,mult=.5+mm)
