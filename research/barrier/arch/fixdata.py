"""repairs the futures-and-currencies kind: futures returns are already above T-bills (the panel took T-bills off twice); currency pairs earn and pay interest; bond and currency costs .02% (two- and five-year .01%). writes /tmp/arch3.pkl"""
import sys; sys.argv=['b2why.py']
src=open('b2why.py').read().split("if __name__=='__main__'")[0]; src=src.replace("exec(open('b2.py').read()","exec(open('b2.py').read().replace('/tmp/arch3.pkl','/tmp/arch2.pkl')"); exec(src)
n={}
for m in list(P):
    if K[m]!='fut': continue
    D=P[m]; s=D.c/.0005
    if m=='DX-Y.NYB' or (m.endswith('=X') and fix(m,D) is None): del P[m]; n[m]='dropped'; continue
    if m.endswith('=X'): E=fix(m,D); k=.4
    else:
        dt=pd.Series(D.index,D.index).diff().dt.days.shift(-1).fillna(1); ir=TBX.reindex(D.index,method='ffill').fillna(.03)*dt/365; E=D.copy(); E['u']=D.u+ir*s; E['xE']=D.xE+D.E1*ir*s; k=.2 if m[:2] in('ZT','ZF') else .4 if m[:2] in('ZN','ZB','6A','6B','6C','6E','6J','6M','6N','6S') else 1.
    t=E.E1.diff().abs().fillna(0); E['xE']=E.xE+E.c*t*(1-k); E['c']=E.c*k; P[m]=E; n[m]=round(float(E.xE.mean()/E.xE.std()*252**.5),2)
assert not any(P[m][['u','xE']].isna().any().any() for m in P); print(n); K={m:K[m] for m in P}; pickle.dump((P,K,S,C,M,F),open('/tmp/arch3.pkl','wb'))
