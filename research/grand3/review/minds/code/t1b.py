"""Attacks on T1/T3: cost gap in the stop, factor momentum, sharing ACROSS families (what MINT would need), all 20 families, month clusters."""
from t1 import *
def ols(y,X,L=12):
    x=np.c_[np.ones(len(y)),X.values];q=np.linalg.inv(x.T@x);b=q@x.T@y.values;e=y.values-x@b;u=x*e[:,None];S=u.T@u
    for l in range(1,L+1): g=u[l:].T@u[:-l];S+=(1-l/(L+1))*(g+g.T)
    s=np.sqrt(np.diag(q@S@q));return b,s,1-e.var()/y.values.var()
O={};I,B,h,H=pickle.load(open('/home/user/w/run/r3/rev_minds/t1.pkl','rb'));bk=lambda P:P.mean(axis=1).dropna()
sl={'all':slice(None),'to 1989':slice(None,'1989'),'1990-2002':slice('1990','2002'),'2003 on':slice('2003',None),'2015 on':slice('2015',None)}
def gapstop(I,mult=1.,gap=1.,h0=0.,lag=2):       # stop with a gap of gap x (open+close cost a year in Sharpe)
    out={}
    for x in I:
        c=(2*x['k']/x['A']**.5).values*gap;e=x['e'];w=np.ones(len(e));on=True
        for t in range(len(e)):
            if on and e[t]<h0-c[t]/2: on=False
            elif not on and e[t]>h0+c[t]/2: on=True
            w[t]=on
        w=pd.Series(w,x['z'].index).shift(lag).fillna(1);d=w.diff().abs().fillna(0);a=x['a'];y=10/x['A']**.5*(w*x['z']-mult*d*x['k']);out[x['n']]=y.iloc[a:].resample('MS').sum(),x['f'],float(d.iloc[a:].sum())/(len(y)-a)*x['A']
    P=pd.DataFrame({k:v[0] for k,v in out.items()});f=pd.Series({k:v[1] for k,v in out.items()});return pd.DataFrame({q:P[f.index[f==q]].mean(axis=1) for q in f.unique()}),float(np.mean([v[2] for v in out.values()]))
for g in (0,.5,1,2,4):
    P,t=gapstop(I,gap=g);d=(bk(P)-h).dropna();O[f'stop filter, gap x{g}']=dict({s:se(d[v]) for s,v in sl.items()},switches=round(t,1));print(g,O[f'stop filter, gap x{g}'],flush=True)
for hh in(-.2,.2): P,t=gapstop(I,h0=hh);O[f'stop filter, threshold {hh}']={s:se((bk(P)-h).dropna()[v]) for s,v in sl.items()};print(hh,O[f'stop filter, threshold {hh}'])
# is it factor momentum? each month hold equal-weight standardised incomes above / below the family-neutral rank of their last 12 months (skip none), long-short
AN=set(TH);Z=pd.DataFrame({x['n']:x['z'].iloc[x['a']:]*10/x['A']**.5 for x in I});M=Z.resample('MS').sum(min_count=10);fam=pd.Series({x['n']:x['f'] for x in I});cols=[c for c in M if fam[c] in AN]
r12=M[cols].rolling(12,min_periods=12).mean().shift(1);med=r12.median(axis=1);fm=M[cols][r12.gt(med,axis=0)].mean(axis=1)-M[cols][r12.lt(med,axis=0)].mean(axis=1);ts=(M[cols]*np.sign(r12)).mean(axis=1)-M[cols].mean(axis=1);r36=M[cols].rolling(36,min_periods=36).mean().shift(1);fm36=M[cols][r36.gt(r36.median(axis=1),axis=0)].mean(axis=1)-M[cols][r36.lt(r36.median(axis=1),axis=0)].mean(axis=1)
umd=M[[c for c in cols if fam[c]=='Momentum']].mean(axis=1)
for s,v in {'all':slice(None),'to 2002':slice(None,'2002'),'2003 on':slice('2003',None)}.items():
    O[f'factor momentum 12m, points before costs, {s}']=se(fm[v]);O[f'factor momentum 36m, {s}']=se(fm36[v])
for k in('share filter','share 3y'):
    for s,v in {'all':slice(None),'2003 on':slice('2003',None)}.items():
        d=(B[k]-h)[v];X=pd.DataFrame(dict(hold=h,fm12=fm,ts12=ts,umd=umd)).reindex(d.index).dropna();bb,ss,r2=ols(d[X.index],X);O[f'{k} less HOLD after HOLD, factor momentum (12m, across and own sign) and share momentum, {s}']=dict(points=[round(bb[0]*12,2),round(ss[0]*12,2)],before=se(d),r2=round(r2,2),t={c:round(bb[i+1]/ss[i+1],1) for i,c in enumerate(X)})
        print(k,s,O[f'{k} less HOLD after HOLD, factor momentum (12m, across and own sign) and share momentum, {s}'],flush=True)
print({k:v for k,v in O.items() if k.startswith('factor')})
# errors by month over all families, no blocks; share anomalies as one single family
for k in('share filter','share 3y'):
    d=(B[k]-h).dropna();O[k+': error from single months']=[round(d.mean()*12,2),round(d.std()/len(d)**.5*12,2)]
one=[dict(x,f='shares' if x['f'] in AN else x['f']) for x in I];h1=bk(monthly(one,None or (lambda x:x['e']),mode='hold')[0])
for k,sc in {'filter':lambda x:x['e'],'3y':lambda x:lastavg(x['z'].values,x['A'],3)}.items(): b=bk(monthly(one,sc)[0]);O[f'all share anomalies as ONE family, share {k}']={s:se((b-h1).dropna()[v]) for s,v in sl.items()};print('one',k,O[f'all share anomalies as ONE family, share {k}'])
# development families too, then sharing ACROSS families: a family's equal book is one income
D_=prep(raw(DEV)+[(x['name'],x['fam'],x['r'],x['open'],x['A'],None) for x in pickle.load(open('/home/user/w/run/r3/learner/dev.pkl','rb')) if x['fam'] not in DEV])
for x in D_: x['e']=belief(x['z'].values,x['A'])[0]
hd=bk(monthly(D_,None or (lambda x:x['e']),mode='hold')[0])
for k,sc in {'filter':lambda x:x['e'],'3y':lambda x:lastavg(x['z'].values,x['A'],3)}.items(): b=bk(monthly(D_,sc)[0]);O[f'development families, share {k}']={s:se((b-hd).dropna()[v]) for s,v in sl.items()};print('dev',k,O[f'development families, share {k}'])
def across(J,label,mult=1.):
    F=[]
    for f in sorted({x['f'] for x in J}):
        X=[x for x in J if x['f']==f];A=X[0]['A'];z=pd.DataFrame({x['n']:x['z'].iloc[x['a']:] for x in X}).mean(axis=1);k=pd.DataFrame({x['n']:x['k'].iloc[x['a']:] for x in X}).mean(axis=1);s=z.rolling(250,min_periods=120).std().shift(2);zz=(z/s).dropna()
        if len(zz)<4*A: continue
        F.append(dict(n=f,f='all',z=zz,k=(k/s)[zz.index],a=min(len(zz)-10,2*A),A=252,y=None))     # score starts two years after the first member
    for x in F: x['e']=belief(x['z'].values,252)[0]
    hh=monthly(F,lambda x:x['e'],mode='hold')[0]['all'].dropna()
    for k,sc in {'filter':lambda x:x['e'],'3y':lambda x:lastavg(x['z'].values,252,3)}.items():
        b=monthly(F,sc)[0]['all'].dropna();d=(b-hh).dropna();O[f'{label}: share ACROSS {len(F)} families by {k}']=dict({s:se(d[v]) for s,v in sl.items()},sharpe=[sr(b),sr(hh)],at_HOLD_swing=se((b*hh.std()/b.std()-hh).dropna()),at_HOLD_swing_2003=se((b*hh.std()/b.std()-hh).dropna()['2003':]));print(label,k,O[f'{label}: share ACROSS {len(F)} families by {k}'],flush=True)
across(I,'confirmation');across(D_,'development');across(D_+I,'both')
no=lambda J:[x for x in J if x['f'] not in AN|set(DEV)];across(no(D_+I),'non-share families')
json.dump(O,open('../out/t1b.json','w'),indent=1)
