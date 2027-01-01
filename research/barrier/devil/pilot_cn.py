"""Readability pilot: one day file -> signed volume (trade against previous mid), open interest, all contracts of a product summed. No returns used."""
import pandas as pd,numpy as np,sys
d=pd.read_parquet(sys.argv[1],columns=['venue','contract','seq','ms','last','volume','oi','bid1','ask1']); assert len(d)
d=d.sort_values(['venue','contract','seq']); g=d.groupby(['venue','contract'],sort=False)
d['dv']=g.volume.diff().clip(lower=0).fillna(0); d['mid']=((d.bid1+d.ask1)/2); d['pm']=g.mid.shift(); pb,pa=g.bid1.shift(),g.ask1.shift()
d['sg']=np.where(d['last']>=pa,1,np.where(d['last']<=pb,-1,np.sign(d['last']-d.pm))); d['sv']=d.sg*d.dv
e=g.agg(v=('volume','max'),oi=('oi','last'),oi0=('oi','first'),sv=('sv','sum'),dv=('dv','sum'),n=('seq','size')).reset_index(); e['prod']=e.contract.str.extract(r'^([A-Z]+?)\d')[0]
p=e.groupby(['venue','prod']).agg(v=('v','sum'),signed=('sv','sum'),seen=('dv','sum'),oi=('oi','sum'),oi0=('oi0','sum'),contracts=('n','size'),front=('v','max')).reset_index(); p['imb']=p.signed/p.seen; p['front_share']=p.front/p.v; p['dOI']=p.oi/p.oi0-1
print(len(d),'rows',len(p),'products'); print(p[p.v>5000].round(3).to_string())
