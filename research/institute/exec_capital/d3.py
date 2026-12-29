from lib import *
M=real(); c={}; I=targets(M,XR,'E1',c); base=ex(M,I); ir=M.ir; Q=np.load('/tmp/bn1m/adv.npz'); rows=[]
def add(n,t): 
    for a in WINS: rows.append(judge(t[0],base[0],ir,n,a,t[2],base[2]))
def show(k0=0): d=pd.DataFrame(rows[k0:]).set_index(['name','start']).round(2); print(d.to_string())
add('E1',base)
for h in (1,2,3,6,12,18,24): add(f'late {h} h',ex(M,I,dl=h))
n=24*len(RD); g=np.random.default_rng(3)
def miss(p,s): g=np.random.default_rng(s); return np.repeat(g.random(n//6)<p,6)
for p in (.05,.10,.25):
    T=[ex(M,I,sk=miss(p,s)) for s in range(20)]; 
    for a in WINS: J=pd.DataFrame([judge(t[0],base[0],ir,'',a,t[2],base[2]) for t in T]); m=J.drop(columns=['name','start']).mean().to_dict(); m['err']=J['eq'].std(); rows.append(dict(name=f'missed {p:.0%}, err=between draws',start=a[:4])|m)
hr=np.abs(M.p[1:]/M.p[:-1]-1); hr[:24*70]=0; w=[]
for i in np.argsort(-hr):
    if all(abs(i-j)>72 for j in w): w.append(i)
    if len(w)==20: break
for L_ in (6,24,48):
    sk=np.zeros(n,bool)
    for i in w: sk[i:i+L_]=True
    add(f'exchange down {L_} h from the 20 wildest hours',ex(M,I,sk=sk))
print('wild hours',sorted(str(RD[i//24].date()) for i in w))
RULES={}
for b in (.02,.05,.10):
    for e,nm in ((0.,'centre'),(1.,'edge')): RULES[f'band {b:.2f} {nm}']=dict(band=b,edge=e)
for s in (2,3,6): RULES[f'slice {s} h']=dict(ns=s)
RULES['confirm 1 day']=dict(wb=conf(I.wb,4)); RULES['confirm 1 day, buys only']=dict(wb=conf(I.wb,4,False)); RULES['confirm 12 h']=dict(wb=conf(I.wb,2))
if __name__=='__main__':
    for k,v in RULES.items(): add(k,ex(M,I,**v))
    show(); D=pd.DataFrame(rows); D.to_csv('out_d3.csv',index=False,float_format='%.3f')
    print('orders and turnover'); on=won('2015-10-01')
    for k,v in ({'E1':{}}|RULES).items(): O=ex(M,I,**v)[4]; O=O[(O[:,1]==0)&(np.abs(O[:,2])>1e-6)]; H=ex(M,I,**v)[3]; x=(H[:,3]+H[:,4]+H[:,5]); y=(lambda H:H[:,3]+H[:,4]+H[:,5])(base[3]); print(f'{k:28s} orders/yr {len(O)/len(RD)*365:.0f} turnover {np.abs(O[:,2]).sum()/len(RD)*365:.2f} mean BTC {x.mean():.4f} tracking gap mean {np.abs(x-y).mean():.4f} max {np.abs(x-y).max():.3f}')
    # impact inside the ledger
    print('with square-root impact'); k0=[]
    for A in (1e4,1e6,1e8):
        kw=dict(A=A,adv=Q['adv'],gadv=Q['gadv']); b1=ex(M,I,**kw)
        for nm in ('E1','band 0.02 edge','band 0.05 edge','band 0.05 centre','slice 6 h'):
            t=ex(M,I,**(RULES|{'E1':{}})[nm],**kw); k0+=[dict(A=A)|judge(t[0],b1[0],ir,nm,a,t[2],b1[2]) for a in WINS]
    print(pd.DataFrame(k0).round(2).to_string()); pd.DataFrame(k0).to_csv('out_impact.csv',index=False,float_format='%.3f')
    print('costs x1 x2 x4'); k0=[]
    for m in (1.,2.,4.,8.):
        x=dict(XR,mult=m); 
        for f in FORMS:
            J=targets(M,x,f,{}); t=ex(M,J,mult=m)
            for a in WINS: on=won(a); y=t[0][on]; k0.append(dict(mult=m,form=f,start=a[:4],ret=cagr(y),fall=float(fall(y)),sharpe=(y-ir[on]).mean()/(y-ir[on]).std()*365**.5))
        b1=ex(M,I,mult=m)
        for nm in ('band 0.02 centre','band 0.02 edge','band 0.05 centre','band 0.05 edge','confirm 1 day'):
            t=ex(M,I,mult=m,**RULES[nm]); 
            for a in WINS: j=judge(t[0],b1[0],ir,nm,a,t[2],b1[2]); k0.append(dict(mult=m,form=nm)|{k:j[k] for k in('start','ret','fall','eq','err','saved')})
    d=pd.DataFrame(k0); print(d.round(2).to_string()); d.to_csv('out_costs.csv',index=False,float_format='%.3f')
