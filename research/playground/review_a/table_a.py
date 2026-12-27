"""python3 -B table_a.py -> results.csv and printed tables"""
import pickle,numpy as np,pandas as pd,glob
O=sum([pickle.load(open(f,'rb')) for f in glob.glob('/tmp/pg_a/part_*.pkl')],[]); er=lambda v:np.std(v,ddof=1)/len(v)**.5
D=pd.DataFrame([dict(job=o['job'],kind=o['kind'],world=o['world'],name=o['name'],ret=o['ret'].mean(),fall=np.median(o['fall']),fall90=o['fall90'],worst=o['worst'],eq=o['eq'].mean(),eq_err=er(o['eq']),dn=o['dn'].mean(),dn_err=er(o['dn']),kept=o['kept'],samefall=o['sf'],sf_err=o['sf_err'],tbill=o['tb']) for o in O]); D.to_csv('results.csv',index=False,float_format='%.3g')
if __name__=='__main__':
    pd.set_option('display.width',250,'display.max_columns',40); A=D[D.job=='six']; ws=list(dict.fromkeys(D.world)); nm=list(dict.fromkeys(A.name)); H=D[D.job=='four']; nv=list(dict.fromkeys(H.name))
    grp={'all attacks':[w for w in ws if D[D.world==w].kind.iloc[0]!='fair'],'realistic attacks':[w for w in ws if D[D.world==w].kind.iloc[0]!='fair' and w not in('book_hunter','decision_hour_pusher')],'fair':[w for w in ws if D[D.world==w].kind.iloc[0]=='fair']}
    for T,N in((A,nm),(H,nv)):
        for c in('ret','fall','fall90','worst','eq','dn','kept','samefall'):
            t=T.pivot(index='world',columns='name',values=c).loc[ws,N]
            for g,l in grp.items(): t.loc[g]=t.loc[l].mean() if c!='worst' else t.loc[l].max()
            print('==',c); print(t.round(2 if c in('eq','dn','samefall') else 1).to_string())
        for c in('eq_err','dn_err','sf_err'):
            t=T.pivot(index='world',columns='name',values=c).loc[ws,N]
            for g,l in grp.items(): t.loc[g]=(t.loc[l]**2).sum()**.5/len(l)
            print('==',c); print(t.round(2).to_string())
