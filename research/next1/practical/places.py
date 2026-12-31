"""Task 4: loss from each kind of company, alone and with a 35% fall of Bitcoin in the same hours (no rebound; crash orders 8% below fill and are down 29%)"""
import pandas as pd,numpy as np
D=pd.read_csv('/home/user/mint/research/institute/exec_capital/daily_ledger.csv',index_col=0,parse_dates=True); 
for s in('2015-10-01','2020-01-01'):
    X=D[(D.index>=s)&(D.index<='2025-06-26')]; ce=X.coins_exchange; ck=X.coins_keepers; sh=X.short+X.long_contract; ed=X.exch_dollars_plus+X.exch_owed; K=X.crash_dollars; T=X.tbills.clip(lower=0); G=X.gold_fund; f=.35; cr=K*(1-.65/.92)
    base=((ce+ck+sh)*f+cr); q=lambda x:f'{100*x.mean():.1f} / {100*x.max():.1f}'
    print('\n',s,'35% crash alone',q(base))
    def row(n,held,rest): print(f'{n:45s} held {q(held):14s} with crash {q(held+rest)}')
    # winnings of the short on a failed exchange are lost as well: hedge gone for the share there
    for n,a,kk in(('all on ONE exchange',1.,1.),('two exchanges, crash money on a third',.5,0.),('two exchanges, crash money split over both',.5,.5)):
        held=a*(ce+ed.clip(lower=0))+kk*K; rest=(ce*(1-a)+ck+sh*(1-a))*f+cr*(1-kk); row(n,held,rest)
    for n,a in(('two homes (half): one of two exchanges',.25),): 
        w=X.net_bitcoin; held=a*(ce+ed.clip(lower=0)); rest=(.5*(ce+ck+sh)-a*(ce+sh)+.5*w)*f+cr; row(n,held,rest); row(' same, crash money at the same exchange',held+.5*K,rest-cr*.5)
    w=X.net_bitcoin; row('all in funds, no exchange: worst fund, 2 funds',.5*w,.5*w*f); row(' one Bitcoin fund',w,0*w)
    row('Bitcoin fund keeper: E1, one keeper',ck,(ce+sh)*f+cr); row(' two keepers',.5*ck,(ce+sh+.5*ck)*f+cr); row('two homes: Bitcoin funds, two keepers',.5*(.5*ck+.5*w),(w-.5*(.5*ck+.5*w))*f+cr)
    for k in(1,2,3,5): row(f'gold funds: {k}',G/k,base)
    B=ck+G+T; row('broker, ALL of it lost',B,((ce+sh)*f+cr)); row('broker, a tenth missing',.1*B,base); row('broker two homes, tenth',.1*(B+.5*ce+.5*K*0),base); row('two brokers all lost',.5*B,base); row('T-bills at the broker / bank or stablecoin',T,base); row('crash money (stablecoin or exchange)',K,(ce+ck+sh)*f); row('dollars at the exchange',ed.clip(lower=0),base)
