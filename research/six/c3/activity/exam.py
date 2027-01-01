from act import *; from money import money; import sys
if sys.argv[1]=='gold':
    w=world(duk('XAUUSD')); e=events(w); e.to_pickle('/tmp/g7/tk/ev_XAUUSD.pkl'); print(len(w['D']),e.groupby(e.D.dt.year).size().to_dict()); table('exam','gold Dukascopy 2016-25',e)
    for c in(2,4,'real'): money(e,'gold Dukascopy 2016-25',c)
    x=old(); o=events(world(x[x.index>='2015-06-01'])); o=o[o.D>='2016']; led('support','MAIN bA net of V, 5d','gold old file 2016-25',slope(o,['qA','qV'],'y5')); m=e.merge(o,on='D',suffixes=('','o')); print('clue A same in both sources',m[['A','Ao']].corr().iloc[0,1])
else:
    P=[]
    for s in 'XAGUSD EURUSD GBPUSD USDJPY USDCHF AUDUSD'.split(): e=events(world(duk(s))); e['m']=s; P.append(e); led('repl','MAIN bA net of V, 5d',s,slope(e,['qA','qV'],'y5'))
    e=pd.concat(P); e.to_pickle('/tmp/g7/tk/ev_rep.pkl'); table('repl','six others pooled',e)
