"""Part 2: stacked capital, three designs fixed in PLAN.md."""
from base2 import *; O={}; D=TB.index
def cme():                                                                               # from cost/p1b.py: gap of the CME front future to the coin, 5-session median, known the day before
    b=pd.read_csv(f"{RAW}/b1/BTCF.csv",parse_dates=["date"]).set_index("date").close; b=b[b.index<END]; h=pd.read_csv("/tmp/ext/coinbase_btcusd_1h.csv",parse_dates=["open_time"]).set_index("open_time").close; h=h[h.index<END]; t=(b.index+pd.Timedelta("16h")).tz_localize("America/New_York").tz_convert("UTC").tz_localize(None)-pd.Timedelta("1h"); s=h.reindex(t).values
    lf=lambda y,m:(lambda e:e-pd.Timedelta(days=(e.dayofweek-4)%7))(pd.Timestamp(y,m,1)+pd.offsets.MonthEnd(0)); ex=[]
    for d in b.index:
        e=lf(d.year,d.month)
        if d>=e: n=d+pd.offsets.MonthBegin(1); e=lf(n.year,n.month)
        ex.append((e-d).days)
    ex=np.array(ex); g=pd.Series((b.values/s-1)*365/ex,b.index); g[ex<5]=np.nan; return g.dropna().rolling(5).median().shift(1)
GF=dict(gold_side=.0002,gold_fee=.003-.0025,gold_vol_slip=0.)                              # futures: the ledger's gold cash is lent back below at T-bills - .25%, so fee = spread - .25
def trend(M,btc,spread=.003):
    """trend account with gold in futures: gold's money stays in T-bills (-.25%), financing T-bills + spread on the notional"""
    v=(K.VARIANTS['best'] if btc=='coins' else dict(design='C',margin=0.,reset=.02))|dict(gold_side=.0002,gold_vol_slip=0.,gold_fee=0.)
    L=K.ledger(M,m2['wb'],m2['wg'],v); gn=.5*pd.Series(np.r_[0,m2['wg'][:-1]],M.days); r=pd.Series(np.maximum(M.ir,0),M.days); return L.total+gn*(r-(r+.0025/365)-spread/365),L
JOBS={'S-A no insurance fund':('coins',.35,0.),'S-B with insurance fund':('coins',.15,.20),'S-C no trend on an exchange':('cme',.25,.20)}
MC=real('actual'); MC.fund=(cme().reindex(MC.days).ffill(limit=10)+.006).fillna(.03).values
def build(nm,M,cr=.5,re=.5,ca=3.,spread=.003):
    btc,a,c=JOBS[nm]; x,L=trend(MC if btc=='cme' else M,btc,spread); return (x.reindex(D)+level(xK,cr)+a*level(xR,re)+c*level(xC,ca))
if __name__=='__main__':
    for F,M in(('funding 3%',M3),('real funding',MA)):
        base=K.ledger(M,m2['wb'],m2['wg'],'best').total.reindex(D); rec=account(M,m2).reindex(D); o=O[F]={}; o['MINT + 200-day as recorded']=metrics(rec,TB); o['MINT + 200-day, best costs']=metrics(base,TB); o['best costs against recorded']=versus(base,rec,fall=False); ps=[]
        for nm in JOBS:
            x=build(nm,M); q=o[nm]=dict(m=metrics(x,TB),vs_same_costs=versus(x,base),since2022=versus(x['2022':],base['2022':],fall=False),vs_recorded=versus(x,rec,fall=False),by_job={}); ps.append(q['vs_same_costs']['p'])
            z=dict(crash=0.,reserve=0.,insurance=0.); f=lambda **k:36500*float((build(nm,M,**k)-base).mean())
            q['points if']={'all at planning':f(),'all incomes 0':f(cr=0,re=0,ca=0),'crash 0':f(cr=0),'reserve 0':f(re=0),'insurance 0':f(ca=0),'all at the top':f(cr=1,re=1,ca=6),'gold spread 0':f(spread=0.),'gold spread .8':f(spread=.008)}
        for nm,h in zip(JOBS,holm(ps)): o[nm]['holm']=float(h)
        G_=(.9*base+KC).reindex(D); o['GROWTH, best costs (.9 trend + crash)']=metrics(G_,TB)
        for nm,s in o.items(): print(F,nm,clean(s) if 'm' not in s else (clean({k:s['m'][k] for k in('cagr','maxdd','vol','sharpe_over_cash')}),clean({k:s[k] for k in s if k not in('m','by_job')})))
    # crash dollars also back the short: how often does the short's bill eat them?  (loss of the short since the pair was last resized, against the .025 margin cash)
    L=K.ledger(M3,m2['wb'],m2['wg'],'best'); h=FB.hourly(); day=h.index.normalize(); ref=None; P=L.perp.reindex(M3.days); t=(L.pair_traded>1e-6)|(L.btc_traded>1e-6); op=h.o.resample('D').first().reindex(M3.days).ffill(); hi=h.h.resample('D').max().reindex(M3.days); rf_=op.where(t).ffill(); bill_=(-P.clip(upper=0)*(hi/rf_-1)).clip(lower=0)['2020':]
    kd=xK[level(xK,0).abs()>1e-5]; O['crash dollars used by the short']=dict(days_over_margin_cash=float((bill_>.025).mean()),days_all_crash_dollars_gone=float((bill_>.125).mean()),most=float(bill_.max()),on_days_the_crash_book_earned=float((bill_.shift(1).reindex(KC.index[KC.abs()>5e-4])>.025).mean()),crash_days=int((KC.abs()>5e-4).sum())); print(clean(O['crash dollars used by the short']))
    # ---------- the insurance fund's own bad times; shared bad days
    e=(1+dly['SHRIX cautious']).cumprod(); O['insurance fund worst fall in the record']=100*float((1-e/e.cummax()).max()); O['links of daily / monthly excess with the trend']={n:[float(x.corr(base-TB)),float(x.resample('ME').sum().corr((base-TB).resample('ME').sum()))] for n,x in dict(crash=xK,reserve=xR,insurance=xC).items()}; print(O['insurance fund worst fall in the record'],O['links of daily / monthly excess with the trend'])
    save('p2',O)
