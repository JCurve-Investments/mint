"""Choice of the rule: NO side, hours before the cut-off known in advance. distance, activity, look-back, cut-off, exit, cap."""
from eng import *
pd.set_option('display.width',250,'display.max_rows',500,'display.max_columns',40)
YR=dict(A=2.97,B=184/365,C=97/365)
if __name__=='__main__':
    X=[Data('design'),Data('late')];R=[]
    for look in(24,72):
        for D,sh in((15,False),(20,False),(25,False),(30,False),(35,False),(40,False),(50,False),(.4,True),(.5,True),(.6,True)):
            f=pd.concat([x.fills(D,sh,mn=True,look=look) for x in X],ignore_index=True)
            f=f[(f['cat'].astype(str)!='Financials')&(f.Y==0)]
            for c in('event','cat','series','ticker'): f[c]=f[c].astype(str).astype('category')
            f=early(f); f.to_parquet(S+f'p_{D}_{look}.parquet')
            for act in(1,3,8):
                for cut in(1,7,-5):
                    v=f[(f.nsw>=act)&f.dated&(f.tocut>=cut)]; r=dict(look=look,d=D,act=act,cut=cut)
                    for p,z in v.groupby('per'):
                        w=np.minimum(z['size'],100); m,s=se(z.g,np.ones(len(z)),z); mw,sw=se(z.g,w,z); ms,ss=se(z.gs,w,z); r|={'n'+p:len(z),'ev'+p:z.event.nunique(),'g'+p:m,'t'+p:m/s,'w'+p:mw,'tw'+p:mw/sw,'usd'+p:(z.g*w).sum()/100/YR[p],'low'+p:(ms-ss)*w.sum()/100/YR[p]}
                        for e in('gm','gh','gt'): r[e+p]=(z[e]*w).sum()/100/YR[p]
                    R.append(r)
    R=pd.DataFrame(R); R['score']=(R.lowB+R.lowC)/2+R.lowA; R.to_csv(H+'/out/pick.csv',index=False,float_format='%.3f')
    print(R.sort_values('score',ascending=False).head(45).round(1).to_string(index=False))
    print(R[(R.look==24)&(R.act==3)&(R.cut==1)].round(1).to_string(index=False))
