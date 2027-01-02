"""Century panel: monthly spot prices, trend reward by market, group and pool. No row after June 2025."""
import numpy as np,pandas as pd,os
R='/tmp/panel_raw/'; T3='/tmp/third_raw/'
def g(i):
    f=R+i+'.csv'; f=f if os.path.exists(f) else T3+'f_'+i+'.csv'
    if not os.path.exists(f): return pd.Series(dtype=float,index=pd.PeriodIndex([],freq='M'))
    d=pd.read_csv(f,index_col=0,parse_dates=True).iloc[:,0]; d=pd.to_numeric(d,errors='coerce').dropna(); d=d[d>0][:'2025-06-30']; d.index=d.index.to_period('M'); return d
def jump(*p):
    """list of pieces (id, first, last): log changes inside each piece only, chained; so no change of source is a price move"""
    r=[]; last=None
    for i,a,b in p:
        s=g(i)[a:b] if isinstance(i,str) else i[a:b]
        if len(s)<30: continue
        s=s.reindex(pd.period_range(s.index[0],s.index[-1],freq='M')); d=np.log(s).diff()
        if last is not None: d=d[d.index>last]
        r.append(d); last=s.index[-1]
    return pd.concat(r) if r else pd.Series(dtype=float)
A='1800-01'; Z='2025-06'
COM=dict(wheat_us=(('M04F1AUS16980M260NNBR',A,'1937-12'),('M04F1BUS16980M260NNBR',A,Z),('WPU0121',A,Z)),wheat_gb=(('M04002GBM523NNBR',A,Z),),wheat_de=(('M04003DE00BERM372NNBR',A,'1914-07'),('M04003DE00BERM372NNBR','1924-06',Z)),wheat_fr=(('M04004FR00PARM305NNBR',A,Z),),
 corn=(('M04005US16980M280NNBR',A,Z),('WPU01220205',A,Z)),oats=(('M04074US16980M261NNBR',A,Z),('WPU012203',A,Z)),cattle=(('M04007US16980M287NNBR',A,Z),('WPU0131',A,Z)),hogs=(('M04008US16980M275NNBR',A,Z),('WPU0132',A,Z)),sheep=(('M0409AUS16980M287NNBR',A,'1900-12'),('M0409BUS16980M287NNBR',A,Z)),
 cotton=(('WPU0151',A,Z),),wool=(('M0487AUS14460M267NNBR',A,'1916-12'),('M0487BUS14460M267NNBR',A,'1937-12'),('M0487CUS14460M267NNBR',A,'1946-12'),('M0487DUS14460M267NNBR',A,Z),('WPU0152',A,Z)),yarn_de=(('M04115DE00AGBM371NNBR',A,'1914-07'),('M04115DE00AGBM371NNBR','1924-06',Z)),yarn_us=(('M0400AUSM267NNBR',A,'1940-12'),('M0400BUSM267NNBR',A,'1946-12'),('M0400CUSM267NNBR',A,Z)),
 sugar=(('M0430AUS000NYM267NNBR',A,'1937-12'),('M0430BUS000NYM267NNBR',A,Z),('PSUGAISAUSDM',A,Z)),copper=(('M0415AUS35620M267NNBR',A,'1910-12'),('M0415BUS000NYM267NNBR',A,Z),('PCOPPUSDM',A,Z)),tin=(('M04161US000NYM267NNBR',A,Z),('PTINUSDM',A,Z)),lead=(('M04017US000NYM267NNBR',A,Z),('PLEADUSDM',A,Z)),zinc=(('M0492AUS000NYM267NNBR',A,Z),('M0492BUS000NYM267NNBR',A,Z),('PZINCUSDM',A,Z)),
 rubber=(('M0477AUS000NYM267NNBR',A,'1912-12'),('M0477BUS000NYM267NNBR',A,Z),('WPU071101',A,'1989-12'),('PRUBBUSDM',A,Z)),silk=(('M0426AUS000NYM292NNBR',A,'1916-12'),('M0426BUS000NYM292NNBR',A,Z)),coffee=(('M04034US000NYM267NNBR',A,Z),('PCOFFOTMUSDM',A,Z)),oil=(('M04079US000PAM053NNBR',A,Z),('WTISPLC',A,Z)),
 scrap=(('M0442AUS37980M290NNBR',A,Z),('M0442DUS16980M288NNBR',A,Z),('WPU1012',A,Z)),pig_us=(('M0411AUS37980M300NNBR',A,Z),('M0411BUS000PAM300NNBR',A,Z)),pig_gb=(('M0412AGBM524NNBR',A,Z),('M0412BGBM524NNBR',A,Z)),tallow=(('M04119US16980M267NNBR',A,Z),),cotoil=(('M041AAUS000NYM267NNBR',A,Z),),turp=(('M0421AUS42340M264NNBR',A,Z),),rosin=(('M0420AUS42340M278NNBR',A,Z),),
 hides=(('M0482AUS16980M267NNBR',A,'1946-12'),('M0482BUS16980M267NNBR',A,Z),('WPU0411',A,Z)),hides_de=(('M049AADEM370NNBR',A,'1914-07'),('M049AADEM370NNBR','1924-06',Z)),tea=(('M04129US000NYM267NNBR',A,Z),),linseed=(('M0481AUS000NYM264NNBR',A,Z),),soy=(('WPU01830131',A,Z),),nonfer=(('WPU10230102',A,Z),),lumber=(('WPU0811',A,Z),),
 alum=(('PALUMUSDM',A,Z),),nickel=(('PNICKUSDM',A,Z),),cocoa=(('PCOCOUSDM',A,Z),),beef=(('PBEEFUSDM',A,Z),),pork=(('PPORKUSDM',A,Z),),ironore=(('PIORECRUSDM',A,Z),),palm=(('PPOILUSDM',A,Z),),natgas=(('PNGASUSUSDM',A,Z),))
SP='SPASTT01%sM661N'
def shiller(): d=pd.read_csv(T3+'shiller.csv',index_col=0,parse_dates=True).SP500; d.index=d.index.to_period('M'); return d[d>0][:'2025-06']
SHA=dict(us=((shiller,A,Z),),rails=(('M11005USM293NNBR',A,Z),('M1105BUSM343NNBR',A,Z)),uk=(('M11018GB00LONM324NNBR',A,Z),(SP%'GB',A,Z)),uk2=(('M11022GB00LONM324NNBR',A,Z),),uk3=(('M11014GB00LONM324NNBR',A,Z),),de=(('M1123ADEM324NNBR',A,Z),('M1123BDEM334NNBR',A,Z),(SP%'DE',A,Z)),fr=(('M11024FRM324NNBR',A,Z),(SP%'FR',A,Z)),**{c.lower():((SP%c,A,Z),) for c in 'IT JP CA AU SE CH NL BE DK FI ES NO IN AT IE NZ ZA KR IL MX BR'.split()})
def yld(i,mat):
    """log price change of a bond kept at `mat` years when its yield moves; coupons left out"""
    y=g(i)/100; y=y.reindex(pd.period_range(y.index[0],y.index[-1],freq='M')) if len(y) else y; dur=(1-(1+y.shift(1)/2)**(-2*mat))/y.shift(1); return -dur*y.diff()
BON=dict(consol=(('M1117AGBM522NNBR',A,Z),('M1117BGBM522NNBR',A,Z)),rente=(('M11021FRM304NNBR',A,Z),),reich=(('M11020DEM502SNBR',A,'1914-07'),))
YL=dict(usrail=('M13019USM156NNBR',20),aaa=('AAA',20),baa=('BAA',20),g3=('GS3',3),g10=('GS10',10),lt=('LTGOVTBD',15),**{c.lower():(f'IRLTLT01{c}M156N',10) for c in 'GB DE FR CA AU IT SE CH NL BE JP NZ ES NO DK FI'.split()})
FX={c:('EX'+c,inv) for c,inv in dict(USUK=1,JPUS=-1,GEUS=-1,FRUS=-1,ITUS=-1,SZUS=-1,CAUS=-1,USAL=1,USNZ=1,SDUS=-1,NOUS=-1,DNUS=-1,USEU=1,MXUS=-1,INUS=-1,KOUS=-1,SFUS=-1,THUS=-1,BZUS=-1,NEUS=-1,BEUS=-1,SPUS=-1).items()}
def returns():
    O={}
    for G,D in(('com',COM),('sha',SHA),('bon',BON)):
        for k,p in D.items(): O[G,k]=jump(*[(i() if callable(i) else i,a,b) for i,a,b in p])
    for k,(i,m) in YL.items(): O['bon',k]=yld(i,m)
    for k,(i,s) in FX.items():
        d=s*np.log(g(i)); d=d.reindex(pd.period_range(d.index[0],d.index[-1],freq='M')).diff(); 
        if k in('GEUS','FRUS','ITUS','NEUS','BEUS','SPUS'): d=d[:'1998-12']
        O['fx',k]=d
    for k in(('sha','br'),('sha','mx'),('sha','il')): O.pop(k,None)            # years of 100% inflation
    for k in O: lim=.3 if k[0]=='bon' else .6; O[k]=O[k].where(~(O[k].abs()>lim),0.)   # unit slips, closures, new bases: no move
    O={k:v for k,v in O.items() if v.notna().sum()>=60}; X=pd.DataFrame(O); return X.reindex(pd.period_range(X.index.min(),'2025-06',freq='M'))
def reward(X,looks=(3,6,12),skip=1):
    """x[t] = position known `skip` full months before month t begins x move of month t in its own past swings (1 a year = reward 1 after x root 12)"""
    r=X; live=r.notna(); s=(r**2).ewm(halflife=24,min_periods=24,ignore_na=True).mean()**.5; s=s.where(s>1e-4); c=r.fillna(0).cumsum(); k=1+skip
    Zs=sum(((c-c.shift(L))/(s*L**.5)).clip(-1,1).where(live.rolling(L).sum()==L) for L in looks)/len(looks)
    mov=((r.abs()>1e-9)&live).astype(float).rolling(12).sum(); p=Zs.where(mov>=9).shift(k); return (p*(r/s.shift(k))).clip(-4,4),p
def pool(x,ming=3):
    """groups equal; each group and the pool brought to the same swing by their own past"""
    def nz(v): return v/(v**2).ewm(halflife=60,min_periods=24,ignore_na=True).mean().shift(1)**.5
    G=pd.DataFrame({k:nz(x[k].mean(axis=1).where(x[k].notna().sum(axis=1)>=ming)) for k in x.columns.get_level_values(0).unique()}); return nz(G.mean(axis=1)),G
if __name__=='__main__':                     # coverage only
    X=returns(); x,p=reward(X); n=x.notna().T.groupby(level=0).sum().T; print(len(X.columns),'markets'); print(n[n.index.month==6].iloc[::10].to_string()); miss=[k for G in(COM,SHA,BON) for k in G if not any(c[1]==k for c in X.columns)]; print('empty',miss)
    for c in X: 
        d=X[c].dropna(); 
        if d.abs().max()>.7: print('large move',c,d.abs().idxmax(),round(d[d.abs().idxmax()],2))
