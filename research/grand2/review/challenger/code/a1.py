import pandas as pd,numpy as np
D='/home/user/w/r/research/grand2/'
r=pd.read_csv(D+'reserves/out/daily.csv',index_col=0,parse_dates=True);f=pd.read_csv('/home/user/w/run/review2/first.csv',index_col=0,parse_dates=True);k=pd.read_csv(D+'forced2/out/daily.csv',index_col=0,parse_dates=True).b_coin_pairs_unhedged.reindex(r.index).fillna(0)
t=r.tbill
def st(x,n=''):
    e=(1+x).cumprod();y=len(x)/365;ex=x-t.reindex(x.index)
    pk=np.maximum(e.cummax(),1);print(f"{n:34s} ret {100*(e.iloc[-1]**(1/y)-1):.2f} fall {100*(1-e/pk).max():.2f} at {(1-e/pk).idxmax().date()} sh {ex.mean()/ex.std()*365**.5:.2f} worstday {100*x.min():.2f}")
C=.6*r.mint_regulated_200+.2*r.reserve_funds_50k+.1*r.catastrophe_fund+k; G=.9*f.mint200+k
if __name__=="__main__":
    print(r.shape,f.shape,k.sum()/5.5*100)
    for n,x in dict(CORE=C,CORE22=C['2022':],nocrash_bills=C-k+.1*t,GROWTH=G,G22=G['2022':],mint=f.mint,mint60=f.mint60,cand=f.cand,m200=f.mint200,reg=r.mint_regulated_200,res=r.reserve_funds_50k,cat=r.catastrophe_fund).items():st(x,n)
    S=pd.read_csv(D+'challenger/out/daily.csv',index_col=0,parse_dates=True);print('max diff to stored',(S.CORE-C).abs().max(),(S.GROWTH-G).abs().max())
