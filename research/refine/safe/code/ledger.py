import pandas as pd,csv,json
O='/home/user/mint/research/refine/safe/'; d=pd.read_csv(O+'out/designs.csv'); W=csv.writer(open(O+'LEDGER.csv','w')); W.writerow('id,kind,question,result,error,p,word,reason_it_ended'.split(',')); n=[0]
def r(*a): n[0]+=1; W.writerow([f'S{n[0]:03d}',*a])
for _,x in d.iterrows():
    why='chosen by the rule' if x.chosen else 'forced closing in history or hourly check' if x.out_by_rule else f'score {x.score:.2f} against .79'
    r('arithmetic' if x.design[0] in 'RXOFHS' else 'paired choice',f"round {x['round']}: {x.design}; income over the record, points a year (largest single loss {x.L:.1f})",f'{x.income:.2f}',f'{x.income_error:.2f}','','measured',why)
a=pd.read_csv(O+'out/attack_margin.csv')
for _,x in a.iterrows(): r('arithmetic',f'attack round 2: {x.design}; forced closings since 2015, mean / most over 24 check hours',f'{x.forced_since_2015:.2f} / {x.forced_worst_hour:.0f}','','','measured','stress of the margin rule')
for _,x in pd.concat([pd.read_csv(O+'out/designs_round4.csv'),pd.read_csv(O+'out/designs_round4b.csv')]).iterrows():
    if 'stress' in x.design or 'hair' in x.design: r('arithmetic',f'stress round 4: {x.design}; forced closings, mean / most',f'{x.forced_since_2015:.2f} / {x.forced_worst_hour:.0f}','','','measured','stress of the margin rule')
for _,x in pd.read_csv(O+'out/crash_dollars.csv').iterrows(): r('arithmetic',f'{x.design}; score (largest loss {x.L:.1f})',f'{x.score:.2f}','','','measured','breaks when the dollars are spent in a crash' if 'same dollars' in x.design else 'place of crash dollars')
for x in json.load(open(O+'out/dual.json')): r('arithmetic',f"double use of crash dollars: coins {x['coins_at_exchanges']:.1f}, {x['test']}, {x['dollars']}; forced closings mean / most",f"{x['forced_mean']:.2f} / {x['forced_most']}",'','','measured','attack')
j=json.load(open(O+'out/round3.json'))
for k,x in j['short closed in a crash'].items(): r('arithmetic',f'short closed by the exchange {k}: worst result, all bare / exchange coins sold',f"{x['worst']:.1f} / {x['worst_if_exchange_coins_sold']:.1f}",'','','measured',f"{x['days']} days")
g=json.load(open(O+'out/guard.json'))
for k,x in g.items():
    if isinstance(x,dict) and 'guard, one source' in x:
        for c,v in x.items():
            if isinstance(v,dict): r('arithmetic',f'fault "{k}", {c}: mean gap after 90 days (worst)',f"{v['mean']:.3f} ({v['worst']:.1f})",'','','supported by independent historical evidence' if c=='guard, one source' else 'measured','final guard, third version')
    elif k.startswith('gold future'):
        for c,v in x.items():
            if v: r('arithmetic',f'{k}, {c}: mean gap after 90 days (worst)',f"{v['mean']:.3f} ({v['worst']:.1f})",'','','measured','final guard')
c=g['clean history, Aug 2018 on']; r('paired choice','MINT on the guard minus plain, since Sept 2018',f"{c['MINT_on_guard_minus_plain']:.2f}",f"{c['error']:.2f}",'','cannot tell','path luck'); r('paired choice','the same since 2020',f"{c['since 2020'][0]:.2f}",f"{c['since 2020'][1]:.2f}",'','cannot tell','path luck'); c=g['gold, clean, Sept 2020 on']; r('paired choice','gold on the guard minus plain, since Sept 2020',f"{c['MINT_on_guard_minus_plain']:.2f}",f"{c['error']:.2f}",'','cannot tell','')
r('arithmetic','guard version 1: two sources wrong alike by half, mean gap (worst)','1.54 (-10.0)','','','no','outvotes the third: repaired'); r('arithmetic','guard version 2: false holds on clean history a year','7.4','','','no','lasting offset taken for a fault: repaired')
f=json.load(open(O+'out/final.json'))
for k,x in f.items():
    if k.startswith('gain '): r('arithmetic',k+', since 2020',*( [f'{x[0]:.2f}',f'{x[1]:.2f}'] if isinstance(x,list) else [f'{x:.2f}','']),'','measured','')
    if k.startswith('refined against'): z=x['28-day blocks']; r('paired choice',k+': weeks to twice the error / to 80% certainty (28-day blocks)',f"{z['weeks_t2']:.0f} / {z['weeks_80']:.0f}",'','','measured','')
print(n)
