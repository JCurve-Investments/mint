from skill_hold import *
H=pd.read_parquet('H.parquet');T=pd.read_parquet('T.parquet'); start=dict(coin=2021,other=2008)
P=pd.read_parquet('/tmp/e8/raw/t3/pool.parquet'); print('pool',len(P),'mine',len(T)); q=P.merge(T,left_on=['m','t0'],right_on=['m','t']); print('matched',len(q),'y corr',q.y_x.corr(q.y_y),'dif',(q.y_x-q.y_y).abs().max())
print('other: non-trading decision days share',(~H[H.kind=='other'].real).mean())
def go(D,y,cols,rival=RV,pen=300,lab='',yt=None):
    p=walk(D,y,cols,pen,start); r=walk(D,y,rival,pen,start); yy=D[yt or y]; o=link(D,p,r,yy); print(lab,o); return p,r
HC=BASE+['age','open','give']
p,r=go(H,'y',HC,lab='P1 as registered (next calendar close)')
for k in('coin','other'): m=H.kind==k; print('  ',k,link(H[m],p[m],r[m],H.y[m]))
print('  scored on honest fill',link(H,p,r,H.yh)); m=(H.kind=='other'); print('  other honest',link(H[m],p[m],r[m],H.yh[m]))
m=(H.kind=='coin')|(H.real); print('  real days only, honest fill',link(H[m],p[m],r[m],H.yh[m]))
m=(H.kind=='other')&H.real&(H.dow==4); print('  Fridays only calendar',link(H[m],p[m],r[m],H.y[m]),' honest',link(H[m],p[m],r[m],H.yh[m]))
go(H,'yh',HC,lab='trained+scored honest')
for pen in (30,3000,30000): go(H,'y',HC,pen=pen,lab=f'pen {pen}')
go(H,'y',HC,rival=RV+['r7'],lab='rival + 7d'); go(H,'y',RV+['age','open','give'],lab='only trade state')
go(H,'y',HC,rival=BASE,lab='state beyond all price clues')
# power: planted extra link .02/.03 beyond rival using a hidden clue -> just use se
se=link(H,p,r,H.y)['se']; from scipy.stats import norm
print('power at mark .02 & p<.0125:',{e:round(float(norm.sf(norm.isf(.0125)-e/se)),2) for e in(.02,.03,.04,.05)},'mark hit prob',{e:round(float(norm.sf((max(.02,norm.isf(.0125)*se)-e)/se)),2) for e in(.02,.03,.04,.05)})
T=T[np.isfinite(T.y)].reset_index(drop=True)
T['cut']=np.nan
T['loss']=(T.y<=T.groupby('kind').y.transform(lambda x:x.quantile(.1))).astype(float); T['big']=(T.y>=T.groupby('kind').y.transform(lambda x:x.quantile(.9))).astype(float)
for y in('loss','big','y'):
    p,r=go(T,y,BASE,lab='trades '+y); 
    if y=='loss': 
        for k in('coin','other'): m=T.kind==k; print('  ',k,link(T[m],p[m],r[m],T.loss[m]))
        print('  vs realised y',link(T,p,r,T.y)); go(T,y,BASE,rival=RV+['r7','r200','hi','a200'],lab='  loss, rival + all own price clues')
        for c in BASE: go(T,y,RV+[c],lab='   add '+c) if c not in RV else 0

# what the big-loss forecast consists of
def go3(cols,riv,S=None,l=''):
    p=walk(T,'loss',cols,300,start);r=walk(T,'loss',riv,300,start);m=np.ones(len(T),bool) if S is None else S;print(l,link(T[m],p[m],r[m],T.loss[m]))
fri=(T.kind=='other')&T.t.dt.dayofweek.isin([4,5,6]); go3(BASE,RV,~fri,'no Friday/weekend fund signals')
go3(BASE,RV+['r7'],None,'rival+r7');go3(BASE,RV+['r7','v'],None,'rival+r7+volume'); go3(RV+['r7','v'],RV,None,'only r7+volume added'); go3(RV+['r7','r200','hi','a200'],RV,None,'own price only added')
