import sys; from m1 import *
W,K=250,.5; R=refs(); L=[]
def line(nm,x,c,**kw):
    n=x.gross-x.turn*c; a,e=st(n); b=st(n-x.turn*c)[0]; yr=(100*n.groupby(n.index.year).sum()).round(1).to_dict(); print(f'{nm}: gross {st(x.gross)[0]:+.2f} NET {a:+.2f} ({e:.2f}) double {b:+.2f} | in {x.h.mean():.2f} switches/yr {252*x.turn.mean():.1f} | {yr}'); return n
if __name__=='__main__':
    g0=pd.read_csv(R2+'base_gold.csv',index_col=0,parse_dates=True); E=g0.held.shift(1)   # held on the return day (row t holds t to t+1)
    for lag in(1,0):
        print('=== trading at','next close (main)' if lag else 'same close (side)')
        x=switch('PHYS',R['PHYS'],W,K,.0005,lag,'2018-01-01'); line('PHYS switch, holding 1, exam',x,.0005)
        y=x.copy(); h=E.reindex(x.index).ffill().fillna(0); y['gross']*=h; y['turn']=(x.turn*h)+x.h*h.diff().abs().fillna(0)*.6
        n=line('M1a on E1 gold, exam',y,.0005)
        if lag: n.rename('gain').to_csv('m1a_daily.csv'); print('  always PHYS instead of GLD on E1:',st((gap('PHYS',R['PHYS']).diff().reindex(x.index)*h)),'yearly gap change',(100*gap('PHYS',R['PHYS'])['2017-12-29':].groupby(lambda i:i.year).last().diff()).round(2).to_dict())
        for nm,s,c in(('M1c PSLV all years','PSLV',.001),('M1c SPPP all years','SPPP',.003)):
            z=switch(s,R[s],W,K,c,lag); line(nm,z,c); line(nm[:8]+' 2018 on',z['2018':],c)
        z=switch('CEF',R['CEF'],W,K,.0008,lag); line('CEF to 2017 (old form)',z[:'2017'],.0008); line('CEF 2018 on',z['2018':],.0008)
    # M1b hedged pair, equal money, borrow .5%, T-bills lost on the long money
    tb=g0.tb
    o=[]
    for s,c in(('PHYS',.0005),('CEF',.0008)):
        x=switch(s,R[s],W,K,c,1,'2018-01-01'); t=tb.reindex(x.index).ffill(); o.append((x.gross-x.turn*c-x.h*(.005/252+t)).rename(s)); o.append((x.gross-x.turn*c*2-x.h*(.005/252+t)).rename(s+'2'))
    b=pd.concat(o,axis=1).fillna(0); m=b[['PHYS','CEF']].mean(axis=1); print('M1b fund short',st(m),'double',st(b[['PHYS2','CEF2']].mean(axis=1)),(100*m.groupby(m.index.year).sum()).round(1).to_dict())
