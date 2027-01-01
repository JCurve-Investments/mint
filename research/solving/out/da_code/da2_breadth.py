"""Independent markets among the 26. Own estimators: (1) noise-corrected participation ratio from split-free pair products, (2) variance of the average of one rule's outcomes."""
from da_common import *
rng=np.random.default_rng(11)
F='6AF 6BF 6EF 6JF CLF CTF GCF HGF HOF KCF LEF NGF SBF SIF ZBF ZNF ZCF ZSF ZWF ESF NQF AXJO FTSE GDAXI HSI N225'.split()
p=pd.DataFrame({k:yf(k) for k in F});p=p.where(p>0).ffill(limit=5)
def W(day,n=1,s='2010-01-01'):
    r=np.log(p).resample(day).last().diff(n).iloc[::n];r=r[r.index>=s].replace([np.inf,-np.inf],np.nan).dropna();m=8*1.4826*(r-r.median()).abs().median();return r.clip(-m,m,axis=1)
def pr(r):
    Z=((r-r.mean())/r.std()).values;T,N=Z.shape;C=Z.T@Z/T
    a,b=Z[::2],Z[1::2];z=lambda x:(x-x.mean(0))/x.std(0);Ca,Cb=z(a).T@z(a)/len(a),z(b).T@z(b)/len(b)  # odd/even weeks: noise independent
    o=~np.eye(N,dtype=bool);return N*N/(C**2).sum(),N*N/(N+(Ca*Cb)[o].sum()),N*N/C.sum()
def rule(r,look):  # sign of past look weeks x next scaled move; outcome centred, only its variance used
    s=np.sign(r.rolling(look).sum()).shift(1);v=r.rolling(26).std().shift(1);x=(s*r/v).dropna().clip(-8,8);z=(x-x.mean())/x.std();return 1/z.mean(axis=1).var(),z
print('26 markets: week-end | naive PR | noise-corrected PR | long-only count | one trend rule, 4/13/26/52 weeks')
for d in('W-MON','W-TUE','W-WED','W-THU','W-FRI'):
    r=W(d);print(d,len(r),*[round(x,1) for x in pr(r)],'|',*[round(rule(r,k)[0],1) for k in(4,13,26,52)])
r=W('W-WED',4);print('4-week moves',len(r),*[round(x,1) for x in pr(r)]);r=W('W-WED')
for s in(2010,2013,2016,2019,2022):
    q=r[(r.index.year>=s)&(r.index.year<s+3)];print(s,*[round(x,1) for x in pr(q)])
_,z=rule(r,4);b=[]
for _ in range(1000):
    i=((rng.integers(0,len(z),len(z)//8+1)[:,None]+np.arange(8))%len(z)).ravel()[:len(z)];b.append(1/z.iloc[i].mean(axis=1).var())
print('4-week rule range',np.quantile(b,[.05,.95]).round(1))
# does "neutral = 50" survive a harder question: neutral outcomes still need trading of 416 names with links of the residual rule; check futures only
print('dedupe (one of ZB/ZN, CL/HO, ES/NQ, GC/SI dropped):',[round(x,1) for x in pr(r.drop(columns=['ZNF','HOF','NQF','SIF']))])
