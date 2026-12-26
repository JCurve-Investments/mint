import json,sys
def f(v,d=0):
    if isinstance(v,float): return round(v,3)
    if isinstance(v,dict):
        if 'eq_pp' in v and 'days' in v: return dict(eq=round(v['eq_pp'],2),se=round(v['se'],2),lo=round(v['lo'],2),hi=round(v['hi'],2),x2=v.get('x2cost_pp'),late=v.get('late_pp'),nobest=v.get('without_best_year_pp'),twin=(v.get('over_twin') or {}).get('gain'),avg=v.get('average_multiple'),raw=v.get('raw_pp'),turn=v.get('turnover_per_year'),w=v['window'][0],mkt=v['by_market'],alone=v.get('alone'),poker=v.get('poker'),cap=v.get('capital_share'))
        return {k:f(x,d+1) for k,x in v.items() if k not in ('by_market','over_twin_pp','by_year') or d>3}
    if isinstance(v,list): return [f(x,d+1) for x in v]
    return v
for n in sys.argv[1:]:
    j=json.load(open(f'/tmp/work/early/res/{n}.json')); print('##',n)
    for k,v in j.items(): print('  ',k,json.dumps(f(f(v)))[:900])
