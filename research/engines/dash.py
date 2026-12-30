import pandas as pd,json
BN=dict(zip([f'b_{i:02d}' for i in range(1,25)],'Strong rises with setbacks|Slow rise|Long fall|Gradual decline|Sideways|False breakouts, each larger|Sudden crashes|Falls with V or W recovery|Crash and recovery cycles|Calm, then a shock|Very wild|No trend for years|Quickly changing markets|Several irregular waves|Decline with violent rallies|Steady rise, then instant crash|Trends with changing swing|Negative and switching funding|Cost jumps and thin markets|Exchange failure|Crowded market, forced closing|Outages and delays in shocks|Three to five bad things at once|Strong rise with sharp crashes'.split('|')))
GN=dict(zip([f'g_{i:02d}' for i in range(1,21)],'Strong rise|Rate and dollar cycles|Long fall, as 2011 to 2015|Slow decline, as 1980 to 2000|Sideways|False breakouts|Rush for cash|V or W recovery|Crash and recovery cycles|Calm, then a shock|Very wild|No trend for years|Quickly changing markets|Irregular waves|Decline with violent rallies|Steady rise, then instant crash|Trends with changing swing|Thin market or outages|Crowded market, forced closing|Several bad things at once'.split('|')))
SN={'hold':'Hold, sized by swing','fast':'Fast trend','slow':'Slow trend','breakout':'Breakout','short':'Short trend','longshort':'Trend both ways','fade':'Fade moves','dips':'Buy dips','range':'Range trade','recovery':'Recovery buying','burst':'Burst after calm','crash':'Crash orders','cash':'T-bills','E1':'Present engine'}
out={}
for a,N in(('btc',BN),('gold',GN)):
    G=pd.read_csv(f'out_exam2_btc_levels.csv' if a=='btc' else 'out_exam_gold_levels.csv'); R=[]
    for w,g in G.groupby('world'):
        if w not in N: continue
        s=g[g.form.str.startswith('only ')].copy(); s.index=s.form.str[5:]; s=s.drop(index=[x for x in('funding',) if x in s.index]); e=s.loc['E1']; b=s.drop(index='E1').ret.idxmax(); R.append(dict(n=N[w],e=round(e.ret,1),f=round(e.fall,1),y=round(e.lossy),c=round(s.ret['cash'],1),b=SN[b],br=round(s.ret[b],1),bf=round(s.fall[b],1)))
    o=G[G.world.str[2]=='o']; out[a]=R; print(a,len(R),'loses vs bills',sum(r['e']<r['c'] for r in R)); print(pd.DataFrame(R).to_string())
json.dump(out,open('out_dash.json','w'))
