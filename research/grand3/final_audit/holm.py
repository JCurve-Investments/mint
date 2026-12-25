"""Holm over Round III (44 registered tests) and over both rounds (82). p one-sided. team = as reported; rev = reviewer's where it differs."""
import json
from math import erf,sqrt
P=lambda z:.5*(1-erf(z/sqrt(2))) if z<6 else 1e-10
T=[ # id, reported p, reviewer p or None, note
('crash A over base',.000135,None),('crash B over base',.0072,None),('crash C over base',6.3e-5,.0026,'fills never seen in spent sets: .53 (.19)'),
('bids B1',P(3.92),P(4.4),'size line, both halves 7.6 (1.7)'),('bids B2',3e-5,P(11.5/5.2),'11.5 (5.2)'),('bids B3',.0017,None),('bids B4',.008,None),('bids B5',1e-10,None),
('P1',.046,None),('P2',.18,None),('P3',.98,None),('P4',.33,None),('P5',1e-10,P(.4),'.22 (.55) with UST'),('P6',1e-10,1e-10),('P7',.44,None),('P8',1e-10,P(.4),'.22 (.55) with UST'),('P9',.0037,.044,'errors by month'),
('learner T1',4e-5,P(.95/.35),'at equal swing .95 (.35)'),('learner T2',.0085,None),('learner T3',.0445,.5,'.00 (.27) without the gap'),
('macro A1',.173,None),('macro A2',.067,None),('macro A3',.15,None),('macro A4 closed',1,None),('macro A5 closed',1,None),('macro A6f',.00014,None),('macro A6m',.70,None),('macro C3a',.033,None),('macro C3b',.96,None),('macro C3c',.038,None),('macro MIX3',.046,None),('macro OLD',.14,None),('macro NEWB',.0006,None),('macro C3d',.089,None),
('portfolio D1',.34,None),('portfolio D2',.985,None),('portfolio D3',.48,None),('portfolio D4',.0105,None),('portfolio D5',.47,None),
('thin H1',1e-10,1e-10),('thin H2',.0016,.84,'-.9 (.9) after changing coins'),('thin H3',1e-10,None),
('small X1',.00107,None),('small X2',.0044,None)]
R2=[('II T1',1e-6),('II R3b',1e-10),('II N',1.0e-4),('II T2',1.5e-4),('II R3',7.8e-4),('II T3',.007),('II S',.008),('II F',.012),('II C1',.017)]+[('II other',.05+.02*i) for i in range(29)]
def holm(L,n=None):
    L=sorted(L,key=lambda x:x[1]); n=len(L); m=0; o=[]
    for i,(k,p) in enumerate(L): m=max(m,min(1,(n-i)*p)); o.append((k,m))
    return o
if __name__=='__main__':
    print(len(T),len(R2))
    a=[(t[0],t[1]) for t in T]; b=[(t[0],t[1] if t[2] is None else t[2]) for t in T]
    out={}
    for nm,L in (('III reported',a),('III reviewers',b),('II+III reported',a+R2),('II+III reviewers',b+R2)):
        h=holm(L); out[nm]={k:round(p,4) for k,p in h if p<.2}; print(nm,len(L),'STAND:',[(k,round(p,4)) for k,p in h if p<.05],'\n   next',[(k,round(p,3)) for k,p in h if .05<=p][:5])
    json.dump(out,open('final_audit/holm.json','w'),indent=1)
