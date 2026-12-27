"""What it would take to join CORE's fall with GROWTH's return: smooth, unlinked income needed on top of a smaller GROWTH."""
from designs import *; import json
a='2020'; t=BL.reindex(D20); g=GROWTH.reindex(D20); O={}
for F,Rt in((5.4,23.0),(5.7,22.7)):
    k=scale_to_fall(g.values,t.values,F); x=t+k*(g-t); lo,hi=0.,.3
    for _ in range(30):
        m=(lo+hi)/2; y=x+m/365; kk=scale_to_fall(g.values,t.values,F) ; lo,hi=(m,hi) if cagr(y.values)<Rt else (lo,m)
    O[f'fall {F}, return {Rt}']=dict(size_of_growth=k,return_at_that_size=float(cagr(x.values)),points_missing=100*lo,fall_with_income=float(fall((x+lo/365).values)))
for n,b in {'MINT + 200-day':M2,'GROWTH':GROWTH}.items():
    b=b.reindex(D20).values
    for F in (5.7,8.6): k=scale_to_fall(b,t.values,F); O[f'{n} held smaller to a fall of {F}']=dict(size=k,ret=float(cagr(t.values+k*(b-t.values))))
O['D1 against CORE since 2022']=versus(build()['D1 shrunk weights']['2022':],CORE['2022':],falls=False)
def joint(F,Rt):
    for k in np.arange(1,.3,-.005):
        lo,hi=0.,.3
        for _ in range(25):
            m=(lo+hi)/2; lo,hi=(m,hi) if cagr((t+k*(g-t)+m/365).values)<Rt else (lo,m)
        if fall((t+k*(g-t)+lo/365).values)<=F: return dict(size=k,points_missing=100*lo)
O['smallest smooth income that gives GROWTH return with CORE fall (22.7 and 5.7)']=joint(5.7,22.7); O['same for 23.0 and 5.4']=joint(5.4,23.0)
print(json.dumps(O,indent=0,default=float)); json.dump(O,open('../out/gap.json','w'),indent=1,default=float)
