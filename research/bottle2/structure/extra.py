"""after the exams: S3 timing against a fixed short of coins; S1 hourly gap risk and what the exchange failure must cost"""
import sys; m=sys.argv[1]
if m=='s3':
    from s3 import *
    U=uni(30); s,v=trend((28,84,168)); full=book(s,v,U); st=book(s*0-1.,v,U); dm=book(s-s.where(U).expanding().mean().shift(1).mean(axis=1).values[:,None] if False else s,v,U)
    z=pd.concat([full,st],axis=1); b=np.polyfit(z.iloc[:,1],z.iloc[:,0],1)[0]; print('always short coins long Bitcoin',desc(st)['mean'],desc(st)['sharpe'],st.groupby(st.index.year).sum().mul(100).round(1).to_dict(),cond(st)); print('S3 link with it',round(z.corr().iloc[0,1],2),'left',f(blk(full-b*st)))
    # drift of the relation: next-week ratio move on score, pooled slope by year (in swings)
    y=((L.shift(-8)-L.shift(-1))/(v*7**.5)).where(U); q=pd.concat([s.where(U).iloc[::7].stack(),y.iloc[::7].stack()],axis=1).dropna(); ic=pd.Series({d:t[0].corr(t[1],method='spearman') if len(t)>5 else np.nan for d,t in q.groupby(level=0)}).dropna(); h=q[0]*q[1]; hh=h.groupby(level=0).mean(); print('mean of score x next week (swings) by year',hh.groupby(hh.index.year).mean().round(3).to_dict(),'all',round(hh.mean(),3),f'({hh.std()/len(hh)**.5:.3f})')
    e=(LB.e1-LB.tb).reindex(full.index); print('monthly link with E1',round(pd.concat([full,e],axis=1).resample('ME').sum().corr().iloc[0,1],2)); a=full.std()*365**.5
    for k in(.2,.5): x=e+k*full; print('E1 +',k,'x S3: points',f(blk(x-e)),'sharpe E1',f(sharpe(e),2),'with',f(sharpe(x),2))
else:
    from s1 import *
    a=pd.read_parquet('/tmp/bk/structure/cm1h.parquet').drop_duplicates(['s','t']); a['b']=a.s.astype(str).str.replace('USD_PERP',''); a=a[a.q>0]; u=pd.read_parquet('/tmp/bk/structure/um1h.parquet').drop_duplicates(['s','t']); u['b']=u.s.astype(str).str.replace('USDT',''); u=u[u.q>0]
    z=a.merge(u,on=['b','t'],suffixes=('','u')); z['g']=100*(z.c/z.cu-1); z['w']=100*((z.h/z.hu-1).abs()).combine((z.l/z.lu-1).abs(),max); print('hours',len(z)); q=z.g.abs(); print('gap at the hour close: share over .5% 1% 2% 5%',[round(float((q>x).mean()*100),4) for x in(.5,1,2,5)]); 
    for c in('BTC','ETH'): t=z[z.b==c]; print(c,'largest gap at an hour close',round(t.g.abs().max(),2),'at a high or low',round(t.w.max(),2),str(pd.to_datetime(t.t.iloc[t.w.values.argmax()],unit='s')))
    t=z.sort_values('w',ascending=False).drop_duplicates('b').head(8); print([(r.b,round(r.w,1),str(pd.to_datetime(r.t,unit='s'))[:13]) for r in t.itertuples()]); print('coins by worst extreme gap: median',round(z.groupby('b').w.max().median(),1))
    # swings on convexity: funding is paid on fixed dollars in one contract and on coins in the other
    P_=P['um'].BTC; print('Bitcoin doubled within 60 days on',int((P_/P_.shift(60)>2).sum()),'days: unlevelled, the dollar contract then pays on twice the size')
    O,S=pair(list(C.columns)); b=book(O); y=b.groupby(b.index.year).sum()*100; use=pd.DataFrame({c:(S[c].s!=0).where(ok[c]) for c in S}).mean(axis=1); print('all 49 coins',desc(b),y.round(1).to_dict(),cond(b)); print('in use by year',use.groupby(use.index.year).mean().round(2).to_dict()); print('extra failure chance a year that eats the income: whole life',round(blk(b)[0]/use.mean()/2,1),'% if both margins (half of the money) and gains are lost... at one dollar a leg all money sits there:',round(blk(b)[0]/use.mean(),1),'%')
    b.to_csv('s1a_daily.csv')
