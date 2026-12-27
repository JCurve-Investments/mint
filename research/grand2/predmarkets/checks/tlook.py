"""Look inside rule T on design data"""
import sys;sys.path.insert(0,__file__.rsplit('/',2)[0])
from sim import *
t=cached('design');T=ruleT(t);z=pick(T,35,0,24).copy();z['net']=z.g-tfee(z.c2);z['r']=z.net/z.stake*100;z.to_parquet('/home/user/w/run/r2/predmarkets/T35.parquet')
def show(z,by):
    R=[]
    for k,x in z.groupby(by,observed=True):
        if len(x)<150: continue
        m,s,d=cl(x.r,np.ones(len(x)),x.day); w=np.minimum(x['size'],300); mw,sw,_=cl(x.r,w*x.stake,x.day);R.append((k,len(x),d,round(m,2),round(s,2),round(mw,2),round(sw,2),round(x.c2.mean(),1),round(x.g.mean(),2),float(x['size'].median())))
    print(pd.DataFrame(R,columns=[str(by) if not hasattr(by,'name') else by.name,'bets','days','ret','se','ret_sizew','se','price','gross_c','med size']).to_string(index=False))
f=z[z.cat=='Financials']
for lab,q in(('ALL',z),('Financials',f)):
    print('==',lab);show(q,q.close.dt.year.rename('year'));show(q,pd.cut(q.c2,[0,65,80,90,95,99.5]).rename('price'));show(q,'yes');show(q,pd.cut(q.hrs,[0,.25,1,3,6,12,24]).rename('hours'))
show(f,'series')
show(z,'cat')
m=f.r.groupby(f.day).agg(['sum','size']);print('days with most bets',m['size'].describe().round(1).to_dict())
