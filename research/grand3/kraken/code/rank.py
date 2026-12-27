"""Dollars traded in 15-day bars of every USD pair that still answers. Only dollars and trade counts are kept, no price. Bars ending after 30 June 2025 are dropped."""
import json
from kr import get
D='/home/user/w/data/r3/kraken/'
P=get('AssetPairs');O={}
L=[(k,p) for k,p in P.items() if p.get('wsname','').endswith('/USD') and p.get('aclass_base')=='currency'];print(len(L),'USD pairs',flush=True)
for k,p in L:
    r=get(f'OHLC?pair={k}&interval=21600')
    if not r: O[k]=dict(ws=p['wsname'],bars=None);continue
    x=r[[q for q in r if q!='last'][0]];O[k]=dict(ws=p['wsname'],status=p.get('status'),bars=[[b[0],round(float(b[5])*float(b[6])),b[7]] for b in x if b[0]+21600*60<=1751328000 and b[0]>=1590000000])
    if len(O)%100==0: json.dump(O,open(D+'rank_raw.json','w'));print(len(O),flush=True)
json.dump(O,open(D+'rank_raw.json','w'));print('done',sum(bool(v['bars']) for v in O.values()))
