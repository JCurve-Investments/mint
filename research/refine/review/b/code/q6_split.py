"""Q6: the split under other beliefs, from the closed form, and simulated with doubt. Swings from my own reading of the halves."""
from lib import *
M=D.real(); p=D.account(M,D.mint(M),parts=True); rf=D.rf(M); b=2*(p.btc+p.btc_cost+p.funding)+0*rf-rf; g=2*(p.gold+p.gold_cost+p.gold_cash)-rf; b,g=b-p.resets*0,g; sB,sG=b.std()*365**.5,g.std()*365**.5; rho=b.corr(g); O=dict(swing_btc=sB,swing_gold=sG,link=rho,record_sharpe=[b.mean()/b.std()*365**.5,g.mean()/g.std()*365**.5])
X=np.linspace(0,1,1001)
def sw(x,r): return np.sqrt((x*sB)**2+((1-x)*sG)**2+2*r*x*(1-x)*sB*sG)
def pts(x,Sb,Sg,r,fin=.005): k=sw(.5,r)/sw(x,r); return 100*(k*(x*sB*Sb+(1-x)*sG*Sg)-np.maximum(k-1,0)*fin)
def best(Sb,Sg,r=rho,fin=.005): y=pts(X,Sb,Sg,r,fin); i=y.argmax(); w=X[y>y[i]-.5]; return dict(share=float(X[i]),lost_by_50=float(y[i]-y[500]),within_half=[float(w.min()),float(w.max())],closed_form_no_borrowing=float((lambda a:a[0]/a.sum())(np.maximum(np.linalg.solve([[1,r],[r,1]],[Sb,Sg]),0)/np.array([sB,sG]))))
yr=b.groupby(b.index.year); ys={int(k):float(v.mean()/v.std()*365**.5) for k,v in yr}; O['Bitcoin half, Sharpe by year']=ys
e=b.values; t=np.arange(len(e))/365.25; z=(e/e.std()); 
# fading: Sharpe(t)=S0*2^(-t/4) fitted to the record by least squares, read forward over the next 5 years; and a straight line
f=2**(-t/4); S0=float((z*f).sum()/(f*f).sum()*365**.5); fw=float(np.mean(S0*2**(-(t[-1]+np.linspace(0,5,60))/4))); O['fading, half-life 4 years: Sharpe at start, now, mean of next 5 years']=[S0,float(S0*f[-1]),fw]
A=np.c_[np.ones(len(t)),t-t.mean()]; c=np.linalg.lstsq(A,z,rcond=None)[0]*365**.5; se=365**.5/((t-t.mean())**2).sum()**.5; O['straight line: change of Sharpe a year, error, level mid 2025']=[float(c[1]),float(se),float(c[0]+c[1]*(t[-1]-t.mean()))]
half=len(z)//2; O['halves of the record']=[float(z[:half].mean()*365**.5),float(z[half:].mean()*365**.5)]
B={'report, middle .85/.39':(.85,.39),'A: Bitcoin .50, gold always-hold .20':(.5,.2),'B: Bitcoin .40, gold .60':(.4,.6),'C: .85/.39, link .3':(.85,.39,.3),'report, outside view .50/.35':(.5,.35),'record at half weight dropped: other coins as decide/ fitted them .29, gold .41':(.29,.41),'D: fading (4-year half-life), gold .39':(fw,.39),'D2: fading x planning haircut .88, gold .34':(fw*.88,.34),'D3: record shrunk by half AND fading, gold .39':(fw/1.63*.85,.39)}
for k,v in B.items(): O[k]=best(*v)|dict(belief=list(v)); print(k,clean(O[k]))
O['ratio of Sharpes at which each share is best']={f'{x:.1f}':float((x*sB+rho*(1-x)*sG)/((1-x)*sG+rho*x*sB)) for x in(.2,.26,.3,.4,.5,.6,.7)}
print(clean({k:v for k,v in O.items() if k not in B})); save('q6_split',O)
