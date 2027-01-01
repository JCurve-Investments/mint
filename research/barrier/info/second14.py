"""Second designs of T1 and T4, cause check, gold random sizes. usage: second14.py dev|exam"""
import sys; src=open('/home/user/mint/research/barrier/info/t14.py').read().split("if __name__!='__main__'")[0]; exec(src)
x=prep('leg',('noncomm_positions_long','noncomm_positions_short'))
i=np.searchsorted(I,x.d.values); w=x[i<len(I)].copy(); w['E']=I[i[i<len(I)]]; w=w.sort_values('oi').drop_duplicates(['E','m'],keep='last'); A=win({'a':w.pivot(index='E',columns='m',values='dP')})['a']
for k in(1,5): led('T1d',f'no delay: dP from Tuesday close > {k}',plink(A.values,Y[k].reindex(index=A.index,columns=A.columns).values))
p=prep('dis',('prod_merc_positions_long','prod_merc_positions_short')); D=win(weekly(p,['LP','dP','LF'])); ix,cm=D['LP'].index,D['LP'].columns
for k in(20,5): led('T1s',('MAIN ' if k==20 else '')+f'producers option level > {k}',plink(D['LP'].values,Y[k].reindex(index=ix,columns=cm).values))
led('T1s','same net of their futures level',plink(D['LP'].values,Y[20].reindex(index=ix,columns=cm).values,[D['LF'].values]))
# T4s
q=x.groupby('code'); x['o1']=np.log(x.oi); x['d1']=q['o1'].diff().where(x.dt<15); x['d1']=x.groupby('code')['d1'].transform(z52); x['av']=pd.DatetimeIndex(avail(x.d)).as_unit('us'); x['d']=pd.DatetimeIndex(x.d).as_unit('us')
s=breaks(P,r); e=s.stack(); e=e[e!=0].rename('s').reset_index(); e.columns=['D','m','s']; e.D=pd.DatetimeIndex(e.D).as_unit('us'); e=e[e.D<'2013'] if mode=='dev' else e[e.D>='2013']
u=x.sort_values(['oi']).drop_duplicates(['d','m'],keep='last').sort_values('d'); e=pd.merge_asof(e.sort_values('D'),u[['d','av','m','d1']],left_on='D',right_on='d',by='m',direction='forward',tolerance=pd.Timedelta(days=8)).dropna(subset=['av']); j=np.searchsorted(I.as_unit('us').values,e.av.values); e=e[j<len(I)]; j=j[j<len(I)]; e['E']=I.as_unit('us')[j]
for k in(20,5): t=Y[k].stack().rename(f'y{k}').reset_index(); t.columns=['E','m',f'y{k}']; t.E=pd.DatetimeIndex(t.E).as_unit('us'); e=e.merge(t,on=['E','m'],how='left'); e[f'y{k}']*=e.s
led('T4s','MAIN contracts in the break week > 20',blink(e,'d1','y20')); led('T4s','same > 5',blink(e,'d1','y5')); led('T4s','gold alone',blink(e[e.m=='GC=F'],'d1','y20'))
