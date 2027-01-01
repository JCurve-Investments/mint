"""where does the futures-and-currencies gain of b2 come from? TRAIN only"""
import sys; sys.argv=['b2.py','none']
exec(open("b2.py").read().replace("/tmp/arch3.pkl","/tmp/arch2.pkl").split("if __name__")[0])
RT={'USDCAD':'IR3TIB01CAM156N','USDCHF':'IR3TIB01CHM156N','USDINR':'IRSTCI01INM156N','USDKRW':'IR3TIB01KRM156N','USDMXN':'IR3TIB01MXM156N','USDNOK':'IR3TIB01NOM156N','USDSEK':'IR3TIB01SEM156N','USDZAR':'IR3TIB01ZAM156N','NZDUSD':'IR3TIB01NZM156N','JPY':'IR3TIB01JPM156N','EUR':'IR3TIB01EZM156N','GBP':'IR3TIB01GBM156N','AUD':None,'USD':'IR3TIB01USM156N'}
def rate(c): s=pd.to_numeric(pd.read_csv(f'/tmp/core/income/fred_{c}.csv',index_col=0,parse_dates=True).iloc[:,0],errors='coerce').dropna()/100; s.index=s.index+pd.DateOffset(months=2); return s[:'2025-06-30']
TBX=pd.to_numeric(pd.read_csv('/tmp/ext/dtb3.csv',index_col=0,parse_dates=True).iloc[:,0],errors='coerce')[:'2025-06-30'].dropna()/100
CU={'CAD':'USDCAD','CHF':'USDCHF','INR':'USDINR','KRW':'USDKRW','MXN':'USDMXN','NOK':'USDNOK','SEK':'USDSEK','ZAR':'USDZAR','NZD':'NZDUSD','JPY':'JPY','EUR':'EUR','GBP':'GBP','USD':'USD'}
def fix(m,D):
    """currency pair: long base, short quote: add base rate, take quote rate (spot already has the dollar T-bill taken off by mk: put it back)"""
    a,b=m[:3],m[3:6]
    if a not in CU or b not in CU: return None
    ra,rb,us=[rate(RT[CU[z]]).reindex(D.index,method='ffill') for z in(a,b,'USD')]; s=(D.c/.0005); dt=pd.Series(D.index,D.index).diff().dt.days.shift(-1).fillna(1)/365; E=D.copy(); tb=TBX.reindex(D.index,method='ffill').fillna(.03); ad=((ra-rb).fillna(0)+tb)*dt*s; E['u']=D.u+ad.fillna(0); E['xE']=D.xE+D.E1*ad.fillna(0); return E
if __name__=='__main__':
    fut=[m for m in A_ if K[m]=='fut']; print('TRAIN futures and currencies:',fut); P1=[m for m in fut if m.endswith('=X')]; CMD=[m for m in fut if m.endswith('=F') and m[:2] not in('6A','6B','6C','6E','6J','6M','6N','6S','ZB','ZN','ZF','ZT')]; FIN=[m for m in fut if m not in P1 and m not in CMD]
    Q,B=beliefs(A_,A_,'beyond holding','2010-12')
    def go(X,lab,Q=Q):
        H=sizes(X,Q,K,2.); 
        for a,b in((T('2011'),T('2017')),(T('2017'),T('2025-07-01'))): print(f'{lab:55s} {a.year}-{b.year} n {len(X)} {se(book(X,K,H,a,b)[0])}',flush=True)
        return H
    H=go({m:A_[m] for m in fut},'all'); go({m:A_[m] for m in P1},'currency pairs as on file'); go({m:A_[m] for m in P1 if 'TRY' not in m},' without the lira'); 
    FX_={m:fix(m,A_[m]) for m in P1}; FX_={m:D for m,D in FX_.items() if D is not None}; A2={**{m:D for m,D in A_.items() if m not in P1},**FX_}; Q2,_=beliefs(FX_,A2,'beyond holding','2010-12'); go(FX_,' interest paid and earned (no lira, no Singapore)',Q2)
    go({m:A_[m] for m in CMD},'raw materials (rolls not corrected)'); go({m:A_[m] for m in FIN},'bond and currency futures'); print({m:round(float(A_[m]['2011':].xE.mean()/A_[m]['2011':].xE.std()*252**.5),2) for m in fut})
