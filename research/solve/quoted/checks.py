"""(d) of the plan and test 3, the learner"""
import sys; sys.path.insert(0,'/home/user/mint/research/solve/quoted'); import main; from main import *
D=load(MAIN|ETH); al,_=pool(D,MAIN,part('always')); ru,_=pool(D,MAIN,part('rule'))
print('(d) last trade instead of mark'); D2=load(MAIN,price='trade'); a2,_=pool(D2,MAIN,part('always')); r2,_=pool(D2,MAIN,part('rule')); show('gain, last trades',r2-a2); show('rule less bills, last trades',r2)
print('dollars a day in the front contract, median by year')
D3={}
for (v,c) in D:
    if c=='ETH': continue
    B,V=panel(v,c)
    if v=='kr': V=V/index(c).resample('D').last().reindex(V.index).ffill().values[:,None]      # Kraken counts contracts of one dollar
    f=pd.Series([next((e for e in B if e>x),None) for x in B.index],B.index); vv=pd.Series([V.at[x,e] if pd.notna(e) else np.nan for x,e in f.items()],B.index); print('  ',v,c,(vv.groupby(vv.index.year).median()/1e6).round(3).to_dict()); D3[v,c]=front(B.where(V>1e5))
a3,_=pool(D3,MAIN,part('always')); r3,_=pool(D3,MAIN,part('rule')); show('gain, only over $100,000 a day',r3-a3); show('rule less bills, same',r3)
NB={c:v for c,v in MAIN.items() if c!='BNB'}; show('gain without BNB',pool(D,NB,part('rule'))[0]-pool(D,NB,part('always'))[0])
print('\nlevels, less bills (description)'); LV=[.04,.06,.08,.10,.12,.15,.20]
S={}
for e in LV: S[e],_=pool(D,MAIN,part('rule',enter=e)); show(f'  enter {e}',S[e])
S['always'],S['never']=al,al*0
print('\nTEST 3 learner'); ix=al.dropna().index; X=pd.DataFrame(S).reindex(ix).fillna(0); lw=np.log(pd.Series({k:.5 if k==.10 else .5/8 for k in X})); W=np.exp((30*X).cumsum().add(lw,axis=1)); W=W.div(W.sum(axis=1),axis=0)
print('weights at year ends',W.groupby(W.index.year).last().round(2).to_string())
def wish(p):
    Z=sum(W[e].reindex(p.index).fillna(0 if e!=.10 else 1)*state(p.yb,p.rf,e) for e in LV)+W['always'].reindex(p.index).fillna(0)*p.yb.notna().astype(float); o=[];c=0.
    for z in Z: 
        if abs(z-c)>.1 or (z<1e-9): c=z
        o.append(c)
    return pd.Series(o,p.index)
le,_=pool(D,MAIN,part('x',want=wish)); show('learner less bills',le); a,e=show('LEARNER less frozen 10%',le-ru); q=(1+le.dropna()).cumprod()/(1+ru.dropna()).cumprod(); print('   lowest wealth against twin %.3f'%q.min()); show('learner less always',le-al); show('learner double cost less twin double cost',pool(D,MAIN,part('x',2.,want=wish))[0]-pool(D,MAIN,part('rule',2.))[0])
