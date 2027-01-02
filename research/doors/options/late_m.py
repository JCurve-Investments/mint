import sys; sys.path.insert(0,'/home/user/mint/research/doors/options'); sys.dont_write_bytecode=True
from pack import *
def boot(a,b,B=63,n=4000):
    g=np.random.default_rng(3); T=len(a); s=g.integers(0,T,(n,T//B+1)); i=((s[:,:,None]+np.arange(B)).reshape(n,-1)[:,:T])%T; f=lambda x:x[i].mean(1)/x[i].std(1)*252**.5; return (f(a)-f(b)).std(),f(a).std(),f(b).std()
def fall(x): w=(1+x).cumprod(); return 100*(1-w/w.cummax()).max()
def compare(form,L,a,b,start,markets=('spy','qqq','iwm'),legs=None,M=None,show=True):
    Es={}; 
    for mult in(1.,2.):
        for m in markets:
            R=real(m,form,L,a,b,mult,legs); e,h=engine(R.ex+R.o,R.ohs,R.gap); f,_=engine(R.ex,R.ohs*0,R.gap); raw=R.ex+R.o; e,f,raw,ex=e[start:],f[start:],raw[start:],R.ex[start:]; Es[m,mult]=(e,f); k=e.std()/f.std(); kf=fall(e)/fall(f); er=boot(e.values,f.values); q=lambda x,u,v:100*x[u:v].sum()
            print(f'{m} x{mult:.0f} cost of options {-25200*R.o[start:].mean():.2f}/y cover {R.cover[start:].mean():.2f} | reward {SR(e):.2f} ({er[1]:.2f}) plain {SR(f):.2f} ({er[2]:.2f}) gap {SR(e)-SR(f):+.2f} ({er[0]:.2f}) | swing {100*e.std()*252**.5:.1f} v {100*f.std()*252**.5:.1f} | points/y {25200*e.mean():.2f}, plain same swing {25200*f.mean()*k:.2f}, same fall {25200*f.mean()*kf:.2f} | fall {fall(e):.1f} v {fall(k*f):.1f} | mar20 {q(e,"2020-02-20","2020-03-23"):.1f} v {k*q(f,"2020-02-20","2020-03-23"):.1f} | 2022 {q(e,"2022-01-04","2022-10-12"):.1f} v {k*q(f,"2022-01-04","2022-10-12"):.1f} | worst day {100*e.min():.1f} v {100*k*f.min():.1f} | held all the time: reward {SR(raw):.2f} v {SR(ex):.2f}',flush=True)
            if M is not None and m=='spy' and mult==1: S,r=under(m); gp=pd.Series(S.index,S.index).diff().dt.days.fillna(1); xx=(r-bills(S.index)*gp/365).fillna(0); z=model(xx,M,form,L).loc[e.index]; e2=engine((xx+0).loc[R.index]+model(xx,M,form,L).o.loc[R.index],model(xx,M,form,L).ohs.loc[R.index],R.gap)[0][start:]; d=(R.o[start:]-z.o); B=63; g=np.random.default_rng(3); T=len(d); s=g.integers(0,T,(3000,T//B+1)); i=((s[:,:,None]+np.arange(B)).reshape(3000,-1)[:,:T])%T; print(f'   modelled with early prices: cost {-25200*z.o.mean():.2f}, reward {SR(e2):.2f}; real less modelled {25200*d.mean():+.2f} ({25200*d.values[i].mean(1).std():.2f}) points, link {R.o[start:].corr(z.o):.2f}')
    return Es
if __name__=='__main__':
    M=pickle.load(open('/tmp/optfull/surf_2008.pkl','rb')); E=compare('PUT0',365,2016,2025,'2017-01-03',M=M); pd.DataFrame({f'{m}_{n}':x for m in('spy','qqq','iwm') for n,x in zip(('pkg','plain'),E[m,1.])}).to_csv('/home/user/mint/research/doors/options/daily_M.csv')
