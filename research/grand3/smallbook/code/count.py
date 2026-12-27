"""Which days have the crash gate open, and which coins had a dollar pair. No price outcome."""
import json,numpy as np,glob,os
W='/home/user/w/run/r3/rev_crash/work/';S=set(json.load(open('/home/user/w/data/r3/principle/list_spot.json')));tot={}
import calendar
for f in sorted(glob.glob(W+'br_b_*.npy')):
    m=f[-11:-4]
    if m<'2020-08': continue
    y,q=map(int,m.split('-'));T=calendar.monthrange(y,q)[1];b=np.load(f)[2880:2880+T*1440];d=np.unique(np.flatnonzero(b>=.25)//1440);print(m,len(d),int((b>=.25).sum()),end=' | ')
