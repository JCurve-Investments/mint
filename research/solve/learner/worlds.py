"""planted worlds on real storms: every day's move of a market keeps its size, its sign is drawn anew (same draw for all markets, so links stay); while the trend signal is on a pay is added:
pay a day = S x own normal daily swing x (true swing / normal swing)^a. a=0 storms unpaid, 1 paid in proportion, 2 overpaid. S = reward a year at normal swing"""
from learner2 import *; from d2a import clones,C,I0,stats; from d2c import learn2,gain,est
import warnings; warnings.filterwarnings('ignore')
D=dev(); OUT=[]
kd=sys.argv[1]; Ms0=[prep(M) for M in D.values() if M['kind']==kd][::2 if kd=='share' else 1]; ppy=Ms0[0]['ppy']
Ms0=[M for M in Ms0 if len(M['p'])>ppy*3]; cal,X,Y,DN=stack2(Ms0,5,0 if kd in('share','coin') else 1); X=X.astype(float);Y=Y.astype(float)
Ws,FF=learn(X,Y,DN,TW2,.5**(1/(5*ppy)),60.,10.,5,np.ones(len(N2)))      # learns only from sizes of moves: the same in every world
# holdings do not depend on the drawn signs (signals are the real ones), so they are made once
HT=[{f:hold(M,f,size(M,M['v'])) for f in 'BG'} for M in Ms0]; HL=[{f:hold(M,f,size(M,swing(M,cal,FF,j))) for f in 'BG'} for j,M in enumerate(Ms0)]
on=[{f:(M['F'][f].mean(0)>0) for f in 'BG'} for M in Ms0]; days=pd.bdate_range('1960-01-01','2025-12-31') if ppy!=365 else pd.date_range('2015-01-01','2025-12-31')
Q=[days.searchsorted(M['ix'].normalize()).clip(0,len(days)-1) for M in Ms0]; TS=[]
for M in Ms0: # true swing around the day of the move: mean of the squared moves t+1-3..t+1+3 without that day
    r2=pd.Series(np.r_[M['r'][1:]**2,np.nan]); s=(r2.rolling(7,center=True,min_periods=3).sum()-r2)/6; TS.append(np.sqrt(s.fillna(r2.mean()).values)*ppy**.5/(M['tg']/.7))
Y_=[years(M) for M in Ms0]
for a in(0,1,2):
    for S in(.7,):
        G={k:[] for k in('D1 B','D1 G','D2 B','D2 G','D2 money B','D2 money G')}
        for d in range(6):
            sg=np.random.default_rng(100+d).choice([-1.,1.],len(days)+1); R={f:[] for f in 'BG'}; U=[]
            for j,M in enumerate(Ms0):
                nd=1/ (.7*ppy**.5)                                       # normal daily swing in target units
                for f in 'BG':
                    u=M['u']*sg[Q[j]]+np.where(on[j][f],S/ppy**.5*nd*np.nan_to_num(TS[j],nan=1.).clip(0,5)**a,0.); m=dict(M,u=u); R[f].append((kd,Y_[j],compare(m,HL[j][f],HT[j][f])))
                    if d<2: U.append((f,j,u))
            for f in 'BG': G['D1 '+f].append(pool(R[f],'n',(kd,))[0])
            if d<2:
                for f in 'BG': Z=np.array([clones(dict(Ms0[j],u=u),f) for ff,j,u in U if ff==f]).astype(float); pp=np.full(len(Z),ppy); [G[f'D2 {"money " if mo=="money" else ""}{f}'].append(est(*gain(Z,pp,learn2(Z,pp,mo)))[0]) for mo in('free','money')]
        print(kd,'pay ~ swing^%d'%a,'S',S,{k:f'{np.mean(v):+.3f} ({np.std(v)/max(len(v)-1,1)**.5:.3f})' for k,v in G.items()},flush=True)
