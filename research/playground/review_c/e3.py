from d import *
import exam,sys
D=pd.read_pickle('/tmp/pg_revc_d_exam.pkl'); print(D[(D.world=='wide_range')&(D.h==33)][['name','ret','fall','cash']].round(1).to_string())
V={'6':{},'6 F1':F1,'6 C2':C2,'6 shield':F1|C2}
for w,h in(('wide_range',33),('crash_and_failure',47)):
    for nm,s in V.items():
        for rf in(0,1):
            M,x=exam.make(w,h+2000); r,q=ex(M,x,{},'6',s|(dict(refill=1) if rf else {})); L=LAST['L'][S0:]; c=np.diff(L[:,G_COL['closed']]); print(w,h,nm,'reopening rule' if rf else 'as is','fall',np.round(fall(r[S0:]),1),'closings',c.sum(),'most in a day',c.max(),'first day',int(np.argmax(c>=6)) if c.max()>=6 else None)
# how often, across all exam worlds: spirals = 12+ forced closings in a day
cnt={k:0 for k in V}; cl={k:0. for k in V}; n=0; who=[]
for w in exam.WORLDS:
    for h in range(100):
        M,x=exam.make(w,h+3000); c_={}; n+=1
        for nm,s in V.items():
            ex(M,x,c_,'6',s); c=np.diff(LAST['L'][S0:,G_COL['closed']]); cl[nm]+=c.sum()
            if c.max()>=12: cnt[nm]+=1; who.append((w,h,nm))
print('fresh exam histories',n,'spirals',cnt,'forced closings per history',{k:round(v/n,3) for k,v in cl.items()},who)
