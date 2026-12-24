"""Reviewer b, part 4: own walk-forward engine, causal sizes, hindsight figure and luck on the same terms, duplicates, money used."""
import json,glob,os,numpy as np,pandas as pd
R='/home/user/mint/research/p226';RAW='/tmp/e8/raw'
V={r['code']:r for r in json.load(open(f'{R}/out/verdicts.json'))['rows']};C0=json.load(open(f'{R}/out/combined.json'))
Mx=pd.read_parquet(f'{RAW}/t3/best.parquet').fillna(0)['2015-07-20':'2025-06-30'].best;ix=Mx.index;b=Mx.values;yr=ix.year.values
X={};XC={}
for c,r in V.items():
    p=f'{RAW}/p226/{c}.parquet'
    if r['inside'] or not r['traded'] or not os.path.exists(p): continue
    w=r['real']['window'];s=pd.read_parquet(p).r[w[0]:w[1]].dropna();d=s-Mx.reindex(s.index);d=d.dropna();a=r['real'].get('added_risk')
    X[c]=(d*(.2/a if a else 1)).reindex(ix)
    # causal: cut to 20% using only risk seen up to two days before (expanding, 60 days at least); applied to every stream, not only the ones found too big in hindsight
    if r['real'].get('over_twin') is None:
        q=(d.expanding(60).std()/Mx.reindex(d.index).expanding(60).std()).shift(2);k=(.2/q).clip(upper=1).where(q>.25,1.).fillna(0);XC[c]=(d*k).reindex(ix)
    else: XC[c]=d.reindex(ix)
C=list(X);A=pd.DataFrame(X)[C];AC=pd.DataFrame(XC)[C];S=A.notna().values;Z=A.fillna(0).values;ZC=AC.fillna(0).values;fam=[V[c]['family'] for c in C]
def eqs(x,y): return 36500*(y.mean()*x.std()/y.std()-x.mean())
def single(b,d,m):
    x=b[m];y=x+d[m];e=36500*(y*x.std()/y.std()-x);n=len(e)//91;return e.mean(),e[:n*91].reshape(n,91).mean(1).std(ddof=1)/n**.5
def engine(b,Z,S,fam=fam,use=None):
    out=np.zeros(len(b));P={}
    for y in range(2019,2026):
        p=yr<y;best={}
        for j in range(Z.shape[1]):
            m=p&S[:,j]
            if m.sum()<730 or Z[m,j].std()<1e-9 or (use is not None and not use[j]): continue
            g,s=single(b,Z[:,j],m);h=g/(1+s*s)
            if h>0 and h>best.get(fam[j],(0,))[0]: best[fam[j]]=(h,j)
        J=[v[1] for v in best.values()];P[y]=J
        if J:
            d=Z[:,J].mean(1);m=p&S[:,J].any(1);out[yr==y]=d[yr==y]*min(len(J),.3*b[m].std()/d[m].std())
    return out,P
t=yr>=2019;t20=np.asarray(ix>='2020-07-01')
def show(n,o): print(n,'eq gain 2019-25 %.2f'%eqs(b[t],(b+o)[t]),'raw %.2f'%(36500*o[t].mean()),flush=True)
o,P=engine(b,Z,S);show('engine as theirs',o);print({y:[C[j] for j in J]==C0['honest']['picks'][str(y)] for y,J in P.items()})
oc,PC=engine(b,ZC,S);show('engine, sizes known at the time',oc)
o,_=engine(b,Z,S,list(range(len(C))));show('engine without the one-per-family rule',o)
cl=A.corr(min_periods=300).fillna(0).values;pairs=[(C[i],C[j],round(cl[i,j],2)) for i in range(len(C)) for j in range(i) if cl[i,j]>.7]
print('pairs with link >.7:',len(pairs));pos=[c for c in C if V[c]['zone'][0] in '23'];print('among zone 2-3',[(a,c,r) for a,c,r in sorted(((C[i],C[j],round(cl[i,j],2)) for i in range(len(C)) for j in range(i) if C[i] in pos and C[j] in pos and cl[i,j]>.4),key=lambda q:-q[2])])
def joint(codes,Zz,cap=.3,b=b):
    d=Zz[:,[C.index(c) for c in codes]].sum(1);k=min(1,cap*b[t20].std()/d[t20].std());return eqs(b[t20],(b+k*d)[t20]),k
print('hindsight as theirs',joint(pos,Z),'causal sizes',joint(pos,ZC))
dd=[];
for c in sorted(pos,key=lambda c:-V[c]['shrunk']):
    if all(cl[C.index(c),C.index(e)]<.4 for e in dd): dd.append(c)
print('without near-copies (link>=.4)',len(dd),joint(dd,Z),'dropped',set(pos)-set(dd))
def pick(b,Zz,S): return [j for j in range(Zz.shape[1]) if Zz[S[:,j],j].std()>1e-9 and 0<single(b,Zz[:,j],S[:,j])[0]<=3]
def hind(b,Zz,S,J=None):
    J=pick(b,Zz,S) if J is None else J;d=Zz[:,J].sum(1);k=min(1,.3*b[t20].std()/d[t20].std());return eqs(b[t20],(b+k*d)[t20]),len(J)
print('REAL entries, picked by the luck rule (0<gain<=3, no cost test)',hind(b,Z,S))
E={c:json.load(open(glob.glob(f'{R}/teams/*/entries/{c}.json')[0])) for c in C};cap={c:(E[c]['real'] or {}).get('capital_share') or 0 for c in pos};print('money the 30 use at full size (sum of shares)',round(sum(cap.values()),2),'at capped scale',round(sum(cap.values())*C0['hindsight_all_positive']['scale_used'],2),'no capital figure:',[c for c in pos if (E[c]['real'] or {}).get('capital_share') is None])
# luck, two makers
Z0=Z.copy()
for j in range(len(C)):
    m=S[:,j]
    if Z[m,j].std()>1e-9: be=np.cov(Z[m,j],b[m]);Z0[m,j]-=Z[m,j].mean()-be[0,1]/be[1,1]*b[m].mean()
print('luck rule on alpha-free, not redrawn',hind(b,Z0,S))
g=np.random.default_rng(77);W=[];W2=[];F=[];F2=[]
for it in range(120):
    q=np.concatenate([np.arange(a,a+91) for a in g.integers(0,len(b)-91,len(b)//91+1)])[:len(b)];bb=b[q];Q=np.where(S&S[q],Z0[q],0.);W.append(hind(bb,Q,S));F.append(eqs(bb[t],(bb+engine(bb,Q,S)[0])[t]))
    Q2=Q.copy()
    for j in np.flatnonzero((S&~S[q]).any(0)): # fill missing days with other real days of the same entry, not zeros
        ok=np.flatnonzero(S[:,j]);h=np.flatnonzero(S[:,j]&~S[q,j]);s0=g.integers(0,len(ok));Q2[h,j]=Z0[ok[(s0+np.arange(len(h)))%len(ok)],j]
    W2.append(hind(bb,Q2,S));F2.append(eqs(bb[t],(bb+engine(bb,Q2,S)[0])[t]))
for n,w in(('luck, gaps as zero (theirs)',W),('luck, gaps filled',W2)): w=np.array(w);print(n,'mean',w[:,0].mean().round(2),'sd',w[:,0].std().round(2),'q95',np.quantile(w[:,0],.95).round(2),'picked',w[:,1].mean())
for n,w in(('engine no-skill, gaps zero',F),('engine no-skill, gaps filled',F2)): print(n,np.mean(w).round(2),np.std(w).round(2),'share >= -0.19',np.mean(np.array(w)>=-.19).round(2))
