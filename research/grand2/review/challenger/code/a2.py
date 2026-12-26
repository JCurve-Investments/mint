from eng import *;import a1
R=reserve();print('real BITI from',R.rb.first_valid_index());j=R.rb.notna();print('model-real: diff pts/yr',yr((R.rb-R['mod'])[j]),'sd',100*(R.rb-R['mod'])[j].std(),'corr',R.rb[j].corr(R['mod'][j]))
for a,b in (('2017','2025'),('2018','2025'),('2020','2025'),('2020','2021'),('2020','2022-06-20'),('2022','2025'),('2022-06-21','2025'),('2023','2025')):
    x=R[a:b];print(a,b,'extra with drift %.2f (%.2f) | pure less cost %.2f (%.2f) | cost %.2f on %.2f'%(yr(x.ex),blk(x.ex),yr(x.pure),blk(x.pure),yr(x.cost),x.want.mean()))
st=a1.r;res=(st.reserve_funds_50k-st.tbill);p=R.pure.reindex(CAL).fillna(0);print('theirs',yr(res),yr(res['2022':]),'mine',yr(p['2020':]),yr(p['2022':]),'corr',res.corr(p.reindex(res.index)))
for n,kw in dict(lag2=dict(lag=2),lag0=dict(lag=0),x2=dict(k=2),m8000=dict(money=8000.),m2000=dict(money=2000.),m10k=dict(money=10000.),ck15=dict(clock=15),ck17=dict(clock=17),e08=dict(enter=.08),e12=dict(enter=.12)).items():
    q=reserve(**kw);print(n,[round(f(q[a:][c_]),2) for a in ('2020','2022') for c_ in ('pure','ex') for f in (yr,)])
tr=pd.Series(1,SES).reindex(CAL).notna().values;wg=gold();
f_=p+bill
out={}
for ma in (0,200):
    w=book(at(15),at(16),tr,ma)
    for ib in (False,True):
        a=account(w,wg,f_,at(16),ibit=ib);out[ma,ib]=a;print('reg MINT',ma,'IBIT' if ib else 'coin',stats(a),'bills idle',stats(account(w,wg,bill,at(16),ibit=ib)))
k=pd.read_csv('/home/user/w/r/research/grand2/reserves/out/daily.csv',index_col=0,parse_dates=True).mint_regulated_200;x=out[200,False].reindex(k.index);print('daily link',k.corr(x),'max diff',(k-x).abs().max(), (k-x).abs().nlargest(5).to_dict())
# early-close days with 13:00 close
E13=[d for d in SES if (d.month==12 and d.day==24) or (d.month==7 and d.day==3) or (d.month==11 and d.weekday()==4 and 23<=d.day<=29)];E13=pd.DatetimeIndex(E13)
sg=at(15).copy();fl=at(16).copy();sg[E13]=at(12)[E13];fl[E13]=at(13)[E13];w=book(sg,fl,tr,200);print('half days at 13:00',stats(account(w,wg,f_,fl)))
# delay variants: decide 15:00 fill 16:00 next session
s2=at(15).shift(1).bfill();print('signal a day old',stats(account(book(s2,at(16),tr,200),wg,f_,at(16))));print('double cost',stats(account(book(at(15),at(16),tr,200),wg,reserve(k=2.).pure.reindex(CAL).fillna(0)+bill,at(16),mult=2.)))
for h in (10,11,12,13,14):print('fill hour',h,stats(account(book(at(h-1),at(h),tr,200),wg,f_,at(h))))
S=pd.read_csv(DD+'SHRIX.csv',index_col=0,parse_dates=True);rs=((S.close+S['div'])/S.close.shift(1)-1).reindex(CAL).fillna(0);tc=a1.r.catastrophe_fund;print('SHRIX total mine',stats(rs),'theirs',stats(tc),'adj',stats(S.adj.pct_change().reindex(CAL).fillna(0)),'corr',tc.corr(rs.reindex(tc.index)))
cr=a1.k.reindex(CAL).fillna(0)
core=.6*out[200,False]+.2*f_+.1*rs+cr;coreI=.6*out[200,True]+.2*f_+.1*rs+cr;print('OWN CORE',stats(core),'with IBIT closes',stats(coreI));print('CORE with their SHRIX',stats(core-.1*rs+.1*tc.reindex(CAL).fillna(0)))
pd.DataFrame(dict(reg200=out[200,False],reg200_ibit=out[200,True],reserve=f_,shrix=rs,crash=cr,bill=bill,core=core,core_ibit=coreI))['2020':].to_csv('own.csv',float_format='%.8f');w.to_csv('w.csv');wg.to_csv('wg.csv')
