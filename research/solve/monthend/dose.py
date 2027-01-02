from lib import *
a=pd.read_csv('/tmp/me_dl/auc/all.csv',low_memory=False,parse_dates=['auction_date','issue_date','maturity_date']); a=a[a.type.isin(['Note','Bond'])&(a.test_auction!='yes')]; a['amt']=a.sold_excluding_fed_usd.fillna(a.sold_usd)/1e9
a=a.dropna(subset=['amt','coupon_pct']); a['cpn']=pd.to_numeric(a.coupon_pct)/100
Y=pd.DataFrame({T:fred(f'DGS{T}') for T in(1,2,3,5,7,10,20,30)}).ffill(limit=10)
def pd_(c,T,y):
    k=np.arange(61)[None,:]/2; s=np.maximum(T[:,None]-k,0); on=(T[:,None]-k>1e-9); d=(1+y[:,None]/2)**(-2*s); cf=np.where(on,c[:,None]/2,0); cf[:,0]+=1; P=(cf*d).sum(1); D_=(cf*d*s).sum(1)/P/(1+y/2); return P,D_
def dur(d,Z):
    T=(Z.maturity_date-d).dt.days.values/365.25; yy=Y.loc[d].dropna(); y=np.interp(T,yy.index.values.astype(float),yy.values); P,Du=pd_(Z.cpn.values,T,y); w=Z.amt.values*P; return w,Du,T
bd=Y[10].dropna().index; bd=bd[bd>='1985-11-01']; last=pd.Series(bd,bd).groupby(bd.to_period('M')).last(); O=[]
for p,c in zip(last.index[:-1],last.index[1:]):
    d=last[c]; me=c.end_time.normalize(); pe=p.end_time.normalize()
    B=a[(a.issue_date<=pe)&(a.maturity_date>=pe+pd.DateOffset(years=1))]; N=a[(a.issue_date<=me)&(a.maturity_date>=me+pd.DateOffset(years=1))]; w0,D0,_=dur(d,B); w1,D1,_=dur(d,N); new=a[(a.issue_date>pe)&(a.issue_date<=me)]; wn,Dn,Tn=dur(d,new) if len(new) else (np.zeros(1),np.zeros(1),np.zeros(1))
    dv=(w1@D1); ss=bd[bd.to_period('M')==c]; L=ss[-9] if len(ss)>9 else ss[0]; R=ss[-3]; q=a[(a.auction_date>=L)&(a.auction_date<=R)]; wq,Dq,_=dur(d,q) if len(q) else (np.zeros(1),np.zeros(1),0)
    O.append(dict(m=c,dur=D1@w1/w1.sum(),dose=D1@w1/w1.sum()-D0@w0/w0.sum(),newlen=wn@Dn/dv,newlong=(wn*Dn)[Tn>9].sum()/dv,relief=wq@Dq/dv,size=w1.sum()))
Z=pd.DataFrame(O).set_index('m'); Z.to_csv(H+'dose.csv')
print(Z.groupby(Z.index.year).mean().round(3).to_string()); print('by month',Z.groupby(Z.index.month).dose.mean().round(3).to_dict()); print('dose mean %.3f sd %.3f; links'%(Z.dose.mean(),Z.dose.std())); print(Z.corr().round(2).to_string())
m=pd.read_csv(H+'monthly_rebuild.csv',index_col=0).B; s=m['1986':].std(); n=len(Z); print('power: slope expected if pay is all dose, t = %.2f'%(m['1986':].mean()/Z.dose.mean()*Z.dose.std()/(s/np.sqrt(n))))
