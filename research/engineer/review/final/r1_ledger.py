"""Combined repairs in the SECOND ledger (rebuild/ledger.py, not eng.py): fund fee and sizes changed, every line booked, dollars reconciled each hour."""
import sys,re,warnings; warnings.filterwarnings("ignore"); sys.dont_write_bytecode=True
import numpy as np,pandas as pd
p='/home/user/mint/research/engineer/rebuild/ledger.py'; src=open(p).read()
def mk(fee):
    t=src
    if fee!=.0025: a='a = F * .0025 / 8760'; assert t.count(a)==1; t=t.replace(a,f'a = F * {fee} / 8760')
    t=t.replace('@njit(cache=True)','@njit'); d={'__name__':'led'}; exec(compile(t,'led','exec'),d); return d
A=mk(.0025); C=mk(.0015); W=A['world'](); rows=[]
S=[('5',A,5,{},.1),('+brake',A,6,{},.1),('+coins .30',A,5,dict(coin=.30),.1),('+fund',C,5,{},.1),('all',C,6,dict(coin=.30),.1),('all, coins .375',C,6,{},.1),('all, crash .05',C,6,dict(coin=.30),.05),('GROWTH',A,4,{},.1),('GROWTH all',C,'4e',dict(coin=.30),.1)]
t=W['t']; ia=t.get_loc(pd.Timestamp('2020-01-01')); ib=t.get_loc(pd.Timestamp('2025-06-27')); base=None
for n,L,c,kw,k in S:
    cc=L['CAND']; old=dict(cc); 
    if c=='4e': cc['4e']=('g',.9,.1,1)
    # books() is chosen by id, so give id 6 the wanted size
    if c=='4e': cc[6]=('g',.9,.1,1); c=6
    if k!=.1: cc[6]=('x',1.,k,1)
    o=[]
    for real in(False,True):
        s=L['simulate'](W,c,real=real,**kw); m=L['measure'](W,s); pl=s['pl']; E=s['E']; i0=s['i0']; free=(pl[:,0]+np.minimum(pl[:,1],0))/E
        o.append((m['ret'],m['fall'],m['inside'],100*free[ia:ib+1].min(),100*free[ia:ib+1][::24].min(),int(s['flag'][i0:,1].sum()),float(np.abs((E-1-s['inc'].sum(1))/E)[i0:].max()),float(np.abs(pl[i0:,:].sum(1)/E[i0:]-1).max()),(pl[i0:,2:6]<-1e-12).sum(), 100*((pl[:,5]+.5*0)/E)[ia:ib+1].max()))
        if not real:
            e=E[ia:ib+1:24]; dm=np.diff(s['inc'][ia:ib+1:24],axis=0)/e[:-1,None]; ln=36500*dm.mean(0)
    print(f'{n:16s} ret {o[0][0]:.2f} fall {o[0][1]:.2f} inday {o[0][2]:.2f} free cash lowest hour {o[0][3]:.2f} midnight {o[0][4]:.2f} short uncovered hours {o[0][5]} resid {o[0][6]:.1e} negative places {o[0][8]} | real funding ret {o[1][0]:.2f} fall {o[1][1]:.2f}')
    print('   ',{a:round(b,2) for a,b in zip(L['LINES'],ln) if abs(b)>.004}, 'sum',round(ln.sum(),2)); cc.clear(); cc.update(old)
