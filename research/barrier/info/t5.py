"""T5 old Bitcoins waking up. usage: t5.py dev|exam"""
from lib import *
mode=sys.argv[1]; O='/tmp/binfo/obm/'; rd=lambda s:pd.read_csv(O+s+'.csv',parse_dates=['date']).set_index('date')
p=pd.read_csv(O+'price.csv',parse_dates=['time']).set_index('time').PriceUSD['2011':]; sp=rd('supply_btc').value.replace(0,np.nan)
def W(x): w=np.log(x.rolling(7).sum()/sp); w=(w-w.rolling(365).mean())/w.rolling(365).std(); return w.clip(-3,3).reindex(p.index).shift(1)
old=W(rd('spent_value_ge365d_btc').value); young=W(rd('spent_value_lt155d_btc').value); cdd=W(rd('cdd_btcxdays').value); b=rd('spent_value_age_band_btc'); five=W(b[[c for c in b if any(k in c for k in('5y_7y','7y_10y','10y_plus'))]].sum(axis=1)); mid=W(b.spent_value_6m_1y_btc)
r=np.log(p).diff().to_frame('B'); Y,past=fwd(r,(1,5,20)); c=r.B.cumsum(); p30=(c-c.shift(30)).values; cut=lambda s:s['2013':'2018'] if mode=='dev' else s['2019':]
f=lambda s:cut(pd.Series(np.asarray(s).ravel(),p.index)).values[:,None]; kw=dict(lo=60)
ctl=[f(p30),f(young)]
if __name__=='__main__':
    led('T5','MAIN old coins > 5 days, net of 30-day move and young coins',plink(f(old),f(Y[5]),ctl,**kw)); led('T5','old coins > 5, raw',plink(f(old),f(Y[5]),**kw)); led('T5','link with past 30 days',plink(f(old),f(p30),**kw))
    for k in(1,20): led('T5',f'old > {k}, net',plink(f(old),f(Y[k]),ctl,**kw))
    for n,x in(('young',young),('coin-days destroyed',cdd),('over 5 years',five),('6 to 12 months',mid)):
        led('T5',f'{n} > 5, net of 30-day move',plink(f(x),f(Y[5]),[f(p30)],**kw))
    led('T5','old > 5, net of 5, 20, 30, 60, 120 day moves and young',plink(f(old),f(Y[5]),ctl+[f((c-c.shift(k)).values) for k in(5,20,60,120)],**kw))
    P=p.to_frame('B'); s=breaks(P,r).B; e=pd.DataFrame(dict(D=p.index,s=s.values,w=old.values,y20=Y[20].B.values,y5=Y[5].B.values,yg=young.values)); e=e[(e.s!=0)&e.D.isin(cut(p).index)]; u=e[e.s>0]; d=e[e.s<0].copy()
    led('T5b','MAIN old coins at up breaks > 20',blink(u,'w','y20')); led('T5b','up breaks > 5',blink(u,'w','y5')); led('T5b','down breaks > 20 (raw move)',blink(d,'w','y20')); led('T5b','young coins at up breaks > 20',blink(u,'yg','y20'))
