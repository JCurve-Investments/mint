"""Frozen rule F over any months, all stresses. usage: final.py build FROM TO | final.py report"""
import sys;from port import *;from sweep import *;from an import HALF
from t4 import extra,book2,show
RK={(m,u[0]):u[2] for m in U for u in U[m]};P=RUN+'final/';os.makedirs(P,exist_ok=True)
def build(a,b):
    for m in sorted(U):
        if not(a<=m<=b) or os.path.exists(P+m+'.parquet') or not os.path.exists(D+m+'.npy'): continue
        d=load(m);B=ctx(d);M=market(d);R=[]
        for i in range(d['n']):
            p=prep(d,i);F=cache(d,i,p,B,M);J=[]
            for k in(.03,.05,.08):
                for s in(1,-1):
                    for g in('br25live','none','lone'):
                        q=~gate(d,i,p,F,M,[('br',.1)],s) if g=='lone' else gate(d,i,p,F,M,[('br',.25),('dead',-.4)] if g=='br25live' else [],s)
                        L=gated(level(p,'A',k,s),q);J+=[(f'A{k}|{g}',s,ex,L) for ex in('m15','h1','h4','h24','half4h')]
            r=fills(d,i,p,B,J)
            if r is not None: R.append(feats(F,M,p,r))
        if R: r=pd.concat(R);r['rk']=[RK[(m,s)] for s in r.sym];r.to_parquet(P+m+'.parquet')
        print(m,'done',flush=True)
def get(v='A0.05|br25live',ex='half4h',s=1.,a='2020-02',b='2025-06'):
    r=pd.concat([pd.read_parquet(P+m+'.parquet',filters=[('v','==',v),('ex','==',ex),('s','==',s)]) for m in sorted(U) if a<=m<=b and os.path.exists(P+m+'.parquet')],ignore_index=True)
    r['name']=r.sym;r['sym']=r.rk;return r
def taker(g,mu=1,h='btc'): return g.late-(0 if h is None else g[h])-mu*(2*(.0005+HALF)+(0 if h is None else .0012))
def rest(g,mu=1): return g.raw-g.btc-mu*(np.where(g.g>0,.0005+HALF,.0002)+.0005+HALF+.0012)
PARTS=[('design','2020-02','2022-12'),('2023','2023-01','2023-12'),('FINAL','2024-01','2025-06')]
if __name__=='__main__':
    if sys.argv[1]=='build': build(*sys.argv[2:4])
    else:
        res={}
        if sys.argv[1]=='dry': PARTS=PARTS[:2]
        for lab,a,b in PARTS:
            S0,E0=pd.Timestamp(a+'-01'),pd.Period(b).end_time.floor('D');print('\n==',lab);g=get(a=a,b=b);res[lab]={}
            def go(n,r,x,w=.005,cap=.10):
                k,s=book(r,x,w=w,cap=cap,start=S0,end=E0);show(n,s,k);res[lab][n]=stat(s,k);return k,s
            k0,s0=go('F',g,taker(g));go('F double cost',g,taker(g,2));go('F cap 5%',g,taker(g),cap=.05);go('F no hedge',g,taker(g,1,None));go('F hedge 5 min late',g,taker(g,1,'btc5'));go('F own index hedge',g,taker(g,1,'own'))
            rng=np.random.default_rng(5);S=[]
            for j in range(20): z=g[(taker(g)<0)|(rng.random(len(g))>.3)];S.append(book(z,taker(z),start=S0,end=E0)[1])
            show('F 30% of winners missed',sum(S)/20,None);res[lab]['F 30% of winners missed']=stat(sum(S)/20)
            go('resting orders, exact cap',g,rest(g));go('resting, double cost',g,rest(g,2));k,s,mx=book2(g,rest(g),.005,.10,S0,E0);show(f'resting, no cancel inside minute, peak {mx:.2f}',s,k)
            e=extra(k0.assign(sym=k0.name));dly=lambda n:(pd.Series(np.asarray(n)*.005).groupby(pd.to_datetime(e.tx,unit='ms').dt.floor('D').values).sum()).reindex(s0.index,fill_value=0.)
            for n,x in(('control: BTC alone same moments',e.b_alone-.0012),('control: ETH alone',e.e_alone-.0012),('control: whole universe less BTC',e.ew-e.b_alone-.0052),('coin less universe, no cost',e.late-e.ew),('control: random times',sum(e[f'rnd{j}'] for j in range(10))/10-.0052)): s=dly(x);show(n,s,None);res[lab][n]=stat(s)
            for q in(2,5): s=dly(np.where(e[f'dl{q}'].notna(),e[f'dl{q}'].fillna(e.late-e.btc)-.0052,0));show(f'F entered {q} minutes after the fill minute starts',s,None);res[lab][f'F delay {q}']=stat(s)
            for v in('A0.03|br25live','A0.05|br25live','A0.08|br25live','A0.05|none','A0.05|lone'):
                for ex in('m15','h1','h4','h24','half4h'): q=get(v,ex,a=a,b=b);go(f'map {v} {ex}',q,taker(q))
            for v in('A0.05|br25live','A0.08|br25live'): q=get(v,'half4h',-1.,a,b);go(f'mirror {v}',q,taker(q))
            k0.assign(sym=k0.name,net=taker(k0)).drop(columns=['v','ex']).to_parquet(P+f'kept_{lab}.parquet')
        g=get();k,s=book(g,taker(g),start=pd.Timestamp('2020-01-01'),end=pd.Timestamp('2025-06-30'))
        x=pd.DataFrame(dict(net=s,fills=k.groupby(pd.to_datetime(k.ts,unit='ms').dt.floor('D')).size().reindex(s.index,fill_value=0)));x.index.name='date';x.to_csv(OUT+'daily.csv',float_format='%.8f')
        json.dump(res,open(OUT+'final.json','w'),indent=1,default=float)
