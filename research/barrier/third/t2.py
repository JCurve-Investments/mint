from joint import *
O=[]
S=share(); print('bear days share %.2f; number of bears %d; share swing %.3f; formula ratio s/m: 14%% world %.3f, 10%% world %.3f'%(S['b'].mean(),(np.diff(S['b'].astype(int))==1).sum(),S['sw'],size(.85,.26),size(.657,.26)),flush=True)
def block(lab,M,R,ratio,grid=(.05,.1,.2,.3,.4,.6),F=None,**k):
    E,Fr=join(M,S,R,**k); base=.52; tg=med(T/365+base*E); b=meas(T/365+base*E); print(f"{lab}: fused .52 return {b['ret']:.1f} fall {b['fall']:.1f}/{b['fall20']:.1f} losing {b['lose']:.1f}",flush=True); best=None
    # formula size: s = ratio*m, solved together
    s=ratio*base
    for _ in range(3): m=solve(E,Fr,s,tg); s=ratio*m
    for tag,s in [('formula',s)]+[('grid',g) for g in grid]:
        m=solve(E,Fr,s,tg)
        if m is None: continue
        x=meas(T/365+m*E+s*Fr); d=dict(world=lab,size=tag,mint=round(m,3),shares=round(s,3),**{a:round(v,2) for a,v in x.items()},fall_chg=round(100*(x['fall']/b['fall']-1),1),fall20_chg=round(100*(x['fall20']/b['fall20']-1),1),lose_chg=round(x['lose']-b['lose'],2)); O.append(d); print('   ',tag,{a:d[a] for a in('mint','shares','fall','fall_chg','fall20_chg','lose_chg')},flush=True)
M14=MINT(.14); M10=MINT(.10); r14,r10=size(.85,.26),size(.657,.26)
block('14% plan, main',M14,.26,r14); block('10% plan, main',M10,.26,r10)
for R in(.2,.3,.4): block(f'14% plan, reward {R}',M14,R,size(.85,R),grid=(.1,.2,.3,.4)); block(f'10% plan, reward {R}',M10,R,size(.657,R),grid=(.1,.2,.3,.4))
for q in(.3,.6): block(f'14% plan, bear link {q}',M14,.26,r14,bear=q,grid=(.1,.2,.3)); block(f'10% plan, bear link {q}',M10,.26,r10,bear=q,grid=(.1,.2,.3))
block('14% plan, bears on top',M14,.26,r14,ontop=True,grid=(.1,.2,.3)); block('10% plan, bears on top',M10,.26,r10,ontop=True,grid=(.1,.2,.3))
block('14% plan, no links at all',M14,.26,r14,bear=0,calm=0,zero=False,grid=(.1,.2,.3,.4)); block('14% plan, no links, reward .4',M14,.4,r14,bear=0,calm=0,zero=False,grid=(.1,.2,.3,.4))
pd.DataFrame(O).to_csv(HERE+'out_t2.csv',index=False)
