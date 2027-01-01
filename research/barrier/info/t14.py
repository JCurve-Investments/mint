"""T1 option positions, T4 open contracts over all months. usage: t14.py dev|exam"""
from lib import *
mode=sys.argv[1]; P,r=prices(); Y,past=fwd(r,(1,5,20)); I=r.index
def weekly(x,cols):
    """table of clue values by entry day; entry = first trading day on or after avail"""
    x=x.copy(); i=np.searchsorted(I,avail(x.d).values); x=x[i<len(I)]; x['E']=I[i[i<len(I)]]; x=x[x.E-x.d<pd.Timedelta(days=60)].sort_values('oi').drop_duplicates(['E','m'],keep='last'); return {c:x.pivot(index='E',columns='m',values=c) for c in cols}
def prep(f,g):
    x=cot(f,g); G=x.groupby('code'); x['dt']=G.d.diff().dt.days; 
    for c in 'PF': x['d'+c]=x.groupby('code')[c].diff().where(x.dt<15); x['d'+c]=x.groupby('code')['d'+c].transform(z52); q=x.groupby('code')[c]; x['L'+c]=((x[c]-q.transform(lambda v:v.rolling(156,min_periods=52).mean()))/q.transform(lambda v:v.rolling(156,min_periods=52).std())).clip(-3,3)
    for c,v in(('O',np.log(x.oi)),('S',x.os)): x['_']=v; x['d'+c]=x.groupby('code')['_'].diff(4); x['d'+c]=x.groupby('code')['d'+c].transform(z52)
    return x
def win(D): return {k:v.loc[:'2012-12-31'] if mode=='dev' else v.loc['2013':] for k,v in D.items()}
def go(id,f,g,main):
    x=prep(f,g); D=win(weekly(x,['dP','dF','LP','LF','dO','dS'])); ix=D['dP'].index; cm=D['dP'].columns; y={k:v.reindex(index=ix,columns=cm).values for k,v in Y.items()}; ps=[v.reindex(index=ix,columns=cm).values for v in past.values()]; A=D['dP'].values
    print('##',id,main,ix[0].date(),ix[-1].date(),'markets',int(np.isfinite(A).any(0).sum()),'mean |P|',round(float(x.P.abs().mean()),4))
    led(id,'MAIN dP > 5 days' if id=='T1' else 'dP > 5',plink(A,y[5]))
    for k in(1,20): led(id,f'dP > {k}',plink(A,y[k]))
    led(id,'dP > 5 net of past moves and dF',plink(A,y[5],ps+[D['dF'].values])); led(id,'dF (known, futures) > 5',plink(D['dF'].values,y[5])); led(id,'same-week past move with dP',plink(A,ps[0]))
    for k in(5,20): led(id,f'level P > {k}',plink(D['LP'].values,y[k]))
    j=list(cm).index('GC=F') if 'GC=F' in cm else None
    if j is not None:
        for k in(5,20): led(id,f'gold alone dP > {k}',plink(A[:,[j]],y[k][:,[j]]))
    return x
def atbreaks(id,x,cols,outs=(20,5)):
    s=breaks(P,r); e=s.stack(); e=e[e!=0]; e=e.rename('s').reset_index(); e.columns=['D','m','s']; e=e[(e.D<'2013')] if mode=='dev' else e[e.D>='2013']; x=x.copy(); x['av']=pd.DatetimeIndex(avail(x.d)).as_unit('us'); e.D=pd.DatetimeIndex(e.D).as_unit('us'); e=pd.merge_asof(e.sort_values('D'),x.sort_values(['av','oi'])[['av','m']+cols],left_on='D',right_on='av',by='m',tolerance=pd.Timedelta(days=12))
    for k in outs: 
        q=Y[k].stack().rename(f'y{k}').reset_index(); q.columns=['D','m',f'y{k}']; e=e.merge(q,on=['D','m'],how='left'); e[f'y{k}']*=e.s
    sw=r.rolling(60,min_periods=40).std(); print('## breaks',id,len(e),'true share',round(float((e.y20>0).mean()),3),'mean',round(float(e.y20.mean()),3)); return e
if __name__!='__main__': raise SystemExit
x=go('T1','leg',('noncomm_positions_long','noncomm_positions_short'),'large speculators, legacy')
e=atbreaks('T1',x,['dP','LP','dO','dS','dF']); e['sdP']=e.s*e.dP; e['sLP']=e.s*e.LP; e['sdF']=e.s*e.dF
led('T1b','MAIN signed dP at breaks > 20',blink(e,'sdP','y20')); led('T1b','signed level P > 20',blink(e,'sLP','y20')); led('T1b','signed dP > 5',blink(e,'sdP','y5'))
led('T4','MAIN change of open contracts at breaks > 20',blink(e,'dO','y20')); led('T4','same > 5',blink(e,'dO','y5')); led('T4','ups only > 20',blink(e[e.s>0],'dO','y20')); led('T4','downs only > 20',blink(e[e.s<0],'dO','y20')); led('T4','options share change > 20',blink(e,'dS','y20')); led('T4','gold alone > 20',blink(e[e.m=='GC=F'],'dO','y20'))
e.to_pickle(f'/tmp/binfo/e_{mode}.pkl')
go('T1mm','dis',('m_money_positions_long','m_money_positions_short'),'managed money'); go('T1lf','tff',('lev_money_positions_long','lev_money_positions_short'),'leveraged funds')
