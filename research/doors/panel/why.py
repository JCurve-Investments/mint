"""why the gentler start saves false rises but earns nothing; and the parts on Bitcoin and gold"""
from parts import *; import pan
A=pickle.load(open('/tmp/panel_O.pkl','rb')); FAM=('share','fund','futfx','coin'); Q={f:[] for f in FAM}; B=[-1,0,.25,.5,1,9]
SP={f:np.zeros(6) for f in FAM}
for m,(fam,ppy,idx,p,ex,c) in A.items():
    tg,v,P=paths(p,ppy); vv=np.nan_to_num(v,nan=.02); u=np.clip(ex,-8*vv,8*vv)/np.fmax(vv,1e-5); k=ppy/365; y=np.mean([raw(p,v,max(2,int(round(L*k)))) for L in L5],0); s0=int(ppy)+20; z=u[s0:-1]; y=y[s0:-1]; per=(idx.year*2+(idx.month>6)).values[s0:-1]
    Q[fam].append(pd.DataFrame(dict(u=z,b=np.digitize(y,B[1:-1]),h=per)).groupby(['h','b']).u.agg(['sum','count']))
    H,H0=P['P1 gentler start']; U=u*vv/np.nan_to_num(tg,nan=9.); a=(H*U)[s0:-1]; b=(H0*U)[s0:-1]; sa,sb=a.std(),b.std()
    if sa>0 and sb>0:
        sp,ns=spells(H0[s0:-1]); q=sp>=0; zb=np.bincount(sp[q],b[q],minlength=ns)/sb; za=np.bincount(sp[q],a[q],minlength=ns)/sa; top=np.zeros(ns,bool); top[np.argsort(-zb)[:10]]=True; f=10*ppy**.5/len(a); SP[fam]+=[*(np.array([zb[zb<0].sum(),za[zb<0].sum(),zb[(zb>=0)&~top].sum(),za[(zb>=0)&~top].sum(),zb[top].sum(),za[top].sum()])*f),]
print('next day\'s move in own swings x 100, by strength of the rise (mean of five lengths): out, 0-.25, .25-.5, .5-1, over 1; error by half-years')
for f in FAM:
    t=pd.concat(Q[f]).groupby(level=[0,1]).sum(); o=[]
    for b in range(5): d=t.xs(b,level=1); g=d['sum'].sum()/d['count'].sum(); e=((d['sum']-g*d['count'])/d['count'].sum()); o.append(f'{100*g:+.1f} ({100*(e**2).sum()**.5:.1f})')
    w=t.reset_index(); w['c']=np.where(w.b==4,1,np.where(w.b>0,0,-1)); w=w[w.c>=0].groupby(['h','c'])[['sum','count']].sum().unstack(fill_value=0); n1,n0=w['count'][1],w['count'][0]; g1=w['sum'][1].sum()/n1.sum(); g0=w['sum'][0].sum()/n0.sum(); e=(w['sum'][1]-g1*n1)/n1.sum()-(w['sum'][0]-g0*n0)/n0.sum(); print(f'{f:6s}',o,f'strong less weak {100*(g1-g0):+.1f} ({100*(e**2).sum()**.5:.1f})')
print('points a year at 10% swing from: false spells (without, with), middling winners, ten best')
for f in FAM: n=len(Q[f]); print(f'{f:6s}',(SP[f]/n).round(2),'total',(SP[f][::2].sum()/n).round(2),(SP[f][1::2].sum()/n).round(2))
# MINT's two markets
TB=pan.TB; b=pd.read_csv('/tmp/ext/coinbase_btcusd_1h.csv'); print(b.columns.tolist()[:7],len(b))
