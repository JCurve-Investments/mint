import sys; sys.path.insert(0,'/home/user/mint/research/doors/options'); sys.dont_write_bytecode=True
from pack import *
M=pickle.load(open('/tmp/optfull/surf_2008.pkl','rb')); S,r=under('spy'); gap=pd.Series(S.index,S.index).diff().dt.days.fillna(1); ex=(r-bills(S.index)*gap/365).fillna(0)[:'2016-12-31']; X=sf.state(ex); rows=[]
for L in(30,91,365):
    for f in FORMS:
        R=real('spy',f,L,2008,2016); m=model(ex,M,f,L,X)
        a={30:'2008-04',91:'2008-07',365:'2009-07'}[L]; q=R[a:]; z=m.loc[q.index]; gp=gap.reindex(q.index); e,h=engine(q.ex+q.o,q.ohs,gp); e2,h2=engine(q.ex+z.o,z.ohs,gp); f1,_=engine(q.ex,q.ohs*0,gp); rows.append(dict(form=f,L=L,real_cost=-25200*q.o.mean(),model_cost=-25200*z.o.mean(),link=q.o.corr(z.o),spread_real=25200*0+q.ohs.mean()*1e4,spread_model=z.ohs.mean()*1e4,cover=q.cover.mean(),miss=R.attrs['miss'],swing=100*(q.ex+q.o).std()*252**.5,R_real=SR(e),R_model=SR(e2),R_F1=SR(f1),paired_link=(e-f1).corr(e2-f1)))
        print(pd.Series(rows[-1]).to_frame().T.to_string(header=len(rows)==1,index=False,float_format=lambda v:'%.3f'%v if isinstance(v,float) else v),flush=True)
pd.DataFrame(rows).to_csv('/home/user/mint/research/doors/options/step1.csv',index=False)
