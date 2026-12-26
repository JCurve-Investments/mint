from base4 import OUT4; import json,csv
j=lambda n:json.load(open(OUT4+n+'.json')); a1,sh,a3,a4,a5,a6,a7,a8=[j(n) for n in('a1','a2_shapley','a3_rule_bitcoin','a4_markets','a5','a6_inside','a7_compare','a8_checks')]
W=csv.writer(open(OUT4+'../LEDGER.csv','w')); W.writerow('id,kind,question,result,error,p,word,reason_it_ended'.split(',')); n=[0]
def r(*a): n[0]+=1; W.writerow([f'F{n[0]:03d}',*a])
f=lambda x:'' if x is None else f'{x:.2f}'
for k,v in a1.items():
    if isinstance(v,dict) and 'y2020' in v: r('arithmetic',f'{k}: return / worst fall since 2020',f"{v['y2020'][0]:.2f} / {v['y2020'][1]:.2f}",'','','confirmed as arithmetic','ledger')
    elif 'free cash' in k: r('arithmetic',f"{k}: lowest, days under a tenth",f"{v['lowest']:.1f}, {v['days_any_hour_under_10']}",'','','confirmed as arithmetic','suspected fault does not exist')
for w in('Shapley 2020','Shapley 2015'):
    for k,v in sh[w].items():
        if isinstance(v,dict): r('description',f'{w}: {k}, growth / fall',f"{v['growth']:.2f} / {v['fall']:.2f}",'','','measured','512 combinations')
for k,v in a3.items():
    if isinstance(v,dict) and 'timing_points' in v: r('paired choice',f'200-day rule against constant twin, Bitcoin, {k}',f(v['timing_points'][0]),f(v['timing_points'][1]),'','promising but unconfirmed','seen history'); r('paired choice',f'the same at equal swing, {k}',f(v['timing_equal_swing'][0]),f(v['timing_equal_swing'][1]),'','cannot tell','seen history')
    if '|' in k: r('skill-free copies',f'{k}: chance a copy earns as much / saves as much fall',f"{v['chance_copy_as_good_return']:.3f} / {v['chance_copy_as_good_fall']:.3f}",'','','measured','1000 copies')
ho=a4['Holm over 7']; tg={'H1 timing, coins':('H1 coins','timing (rule - twin)'),'H2 timing, old coins':('H2 nine old coins to 2019','timing (rule - twin)'),'H3 timing, other markets':('H3 other markets','timing (rule - twin)'),'M1 smooth, coins':('H1 coins','smooth - hard, equal swing'),'M1 smooth, others':('H3 other markets','smooth - hard, equal swing'),'M3 one brake, coins':('H1 coins','one - hard, equal swing'),'M3 one brake, others':('H3 other markets','one - hard, equal swing')}
for k,(a,b) in tg.items(): v=a4[a][b]; r('new skill, registered',k,f(v['points']),f(v['error']),f'{ho[k][0]:.3f} (Holm {ho[k][1]:.2f})','cannot tell','pass mark missed')
for a,v in a4.items():
    if isinstance(v,dict) and a not in('Holm over 7',):
        for b,x in v.items():
            if isinstance(x,dict) and 'points' in x and (a,b) not in tg.values(): r('method check' if 'made-up' in a else 'beside the registered tests',f'{a}: {b}',f(x['points']),f(x['error']),f"{x['p']:.3f}",'measured','shown, decides nothing')
for k,v in a5['attacks'].items(): r('arithmetic',f'attack: {k}; return / fall, change',f'{v[0]:.2f} / {v[1]:.2f}, {v[3]:+.2f}',f(v[4]),'','measured','stress')
for k,v in a5['neighbours'].items(): r('paired choice',f'neighbour {k}: 2020 on, 2015 on',f'{v[0]:.1f} / {v[1]:.1f}, {v[3]:.1f} / {v[4]:.1f}','','','measured','fall depends on the length')
for k,v in a5['stress'].items(): r('arithmetic',f'stress {k}: average / largest / trend out',f"{v['average']:.1f} / {max(v['largest_Bitcoin'],v['largest_joint']):.1f} / {v['trend out']:.1f}",'','','measured','assumed event')
for k,v in a5.items():
    if k[:2] in('M2','M4'): r('arithmetic' if k[:2]=='M2' else 'paired choice',f'{k}: change a year',f(v['difference'][0]),f(v['difference'][1]),'','measured' if k[:2]=='M2' else 'cannot tell','option' if k[:2]=='M2' else 'under twice its error')
for k,v in a6['inside the day'].items(): r('arithmetic',f'fall inside the day, {k}: closes / all parts by the hour',f"{v['closes']:.1f} / {v['with_crash_orders']:.1f}",'','','measured','')
v=a6['rebuild, the 30 registered days']; r('rebuild','crash orders on 30 days, mine / old, points in total',f"{v['sum_mine']:.2f} / {v['sum_old']:.2f}",'','','supported: 18 of 30 days within .05','')
for k,v in a7.items():
    if isinstance(v,dict) and 'same_swing_gain' in v: r('paired choice',f'candidate against {k}: same swing',f(v['same_swing_gain']),f(v['same_swing_error']),'','cannot tell' if abs(v['same_swing_gain'])<2*v['same_swing_error'] else 'arithmetic of the crash income','')
    if k.startswith('planned'): r('planning',k+': return, fall 5.5 / 10 years',f"{v['ret'][0]:.1f}, {v['fall_5y']:.0f} / {v['fall_10y'][0]:.0f}",'','','assumed levels','')
for k,v in a8.items():
    if k.startswith('same typical'): r('paired choice',k,f(v['gain']),f(v['error']),'','promising but unconfirmed','fall measured on the same history')
    elif 'idle' not in k: r('method check',k,f'{v:.4f}','','','measured','')
print(n[0])
