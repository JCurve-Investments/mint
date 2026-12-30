"""frozen forms on the real past; the two engines together; frontiers"""
import sys; sys.argv=['x','exam','btc','1']; from spec import *; import real,runw,pickle,importlib,exam
pd.set_option('display.width',220); rng=np.random.default_rng(2); OUT={}
def st(r,yr): return cagr(r,yr),fall(r)
def eqs(r,e,c,yr,B=600,L=91):
    x,z=r-c,e-c; f=lambda i:(lambda k:100*yr*(x[i].mean()-k*z[i].mean())/1)(x[i].std()/z[i].std()); n=len(r); m=f(np.arange(n)); b=[f(((rng.integers(0,n,n//L+1)[:,None]+np.arange(L))%n).ravel()[:n]) for _ in range(B)]; return m,np.std(b)
S={}
for a,W,starts in(('btc',real.btc(),('2015-10-01','2020-01-01')),('gold',real.gold(),('2002-01-01','2015-10-01','2020-01-01')),('gld',real.gld(),('2006-01-01','2015-10-01','2020-01-01'))):
    A='btc' if a=='btc' else 'gold'; sys.argv=['x','exam',A,'1']; importlib.reload(exam); Y,X,ws,q=runw.pack(W); F=exam.forms(Y,X); d=W['days']; S[a]=(F,d,Y)
    for s in starts:
        i=np.asarray(d>=s)&np.asarray(d<='2025-06-26'); print('\n',a,s,'form: return / fall / gain at equal swing (error)')
        for f in('only E1','S1','S2','H25','H50','T3','only hold','only breakout','only slow','only fast','only crash','only funding','k70','k40'):
            if f not in F: continue
            r=F[f][i]; g=eqs(r,F['only E1'][i],Y[i,0],YR[A]) if f not in('only E1','k70','k40') else (0,0); print(f'  {f:14s} {st(r,YR[A])[0]:6.1f} {st(r,YR[A])[1]:6.1f}  {g[0]:6.2f} ({g[1]:.2f})')
# together, on calendar days, gold holds its value when the market is shut
b=S['btc'][0]['only E1']; db=S['btc'][1]; g=pd.Series(S['gld'][0]['only E1'],S['gld'][1]).reindex(db).fillna(0.).values; i=np.asarray(db>='2015-10-01')&np.asarray(db<='2025-06-26'); j=i&np.asarray(db>='2020-01-01'); cb=S['btc'][2][:,0]
print('\nlink of daily profit',np.corrcoef(b[i],g[i])[0,1].round(3)); mb=pd.Series(b,db)[i].resample('QE').apply(lambda x:np.prod(1+x)-1); mg=pd.Series(g,db)[i].resample('QE').apply(lambda x:np.prod(1+x)-1); print('quarters',len(mb),'both lose',((mb<0)&(mg<0)).sum(),'Bitcoin loses',(mb<0).sum(),'gold loses',(mg<0).sum(),'link',np.corrcoef(mb,mg)[0,1].round(2))
def mix(s,ix): r=s*b+(1-s)*g; return st(r[ix],365)
for s in(1,.75,.6,.5,.4,.3,.25,.2,.1,0): print(f'Bitcoin share {s:.2f}: since 2015 %.1f / %.1f, since 2020 %.1f / %.1f'%(*mix(s,i),*mix(s,j)))
r=.5*b+.5*g; print('years of the mix',{y:round(100*float(np.prod(1+r[(db.year==y)&i])-1),1) for y in range(2016,2026)}); print('worst year Bitcoin/gold',{y:(round(100*float(np.prod(1+b[(db.year==y)&i])-1),1),round(100*float(np.prod(1+g[(db.year==y)&i])-1),1)) for y in range(2016,2026)})
import sys as _; sys.path.insert(0,'/home/user/mint/research/institute')
# made-up pairs: hidden bank, Bitcoin family with a gold family; crash-together is covered by earlier banks
for bank in('exam','adv'):
    B,G=[pickle.load(open(f'/tmp/in/{bank}_{a}_e1.pkl','rb')) for a in('btc','gold')]; T=1095; ses=(np.arange(T)*756//T); new=np.r_[True,np.diff(ses)>0]
    for kind in(('hard','ordinary') if bank=='exam' else ('hard',)):
        kb=[k for k in B if (k[0][2]=='o')==(kind=='ordinary')]; kg=[k for k in G if (k[0][2]=='o')==(kind=='ordinary')]; g_=np.random.default_rng(1); pr=[(kb[g_.integers(len(kb))],kg[g_.integers(len(kg))]) for _ in range(3000)]; O={}
        for s in(1.,.75,.5,.25,0.):
            z=[]
            for x,y in pr: gg=np.where(new,G[y][:756][ses],0.); r=s*B[x][:T]+(1-s)*gg; L=np.log1p(np.clip(r,-.95,None)); z.append((100*L.mean()*365,fall(r),100*np.mean([L[365*q:365*q+365].sum()<0 for q in range(3)])))
            z=np.array(z); O[s]=(z[:,0].mean(),np.median(z[:,1]),np.quantile(z[:,1],.95),z[:,2].mean(),100*(z[:,0]<0).mean())
        print(bank,kind,'Bitcoin share: return, middle fall, bad fall (1 in 20), losing years %, loses over 3 years %'); [print('  ',s,np.round(v,1)) for s,v in O.items()]
