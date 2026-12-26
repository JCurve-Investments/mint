import json,os,urllib.request,numpy as np,pandas as pd,sys
C=1751328000000;O='/tmp/e8/raw/r4_income_crypto/'
V={'HLP':'0xdfc24b077bc1425ad1dea75bcb6f8158e10df303','A':'0x010461c14e146ac35fe42271bdc1134ee31c703a','Liq':'0x2e3d94f0562703b25c83308a05046ddaf9a8dd14','B':'0x31ca8395cf837de08b24da3f660e77761dfb974b','Liq2':'0xb0a55f13d22f66e6d495ac98113841b2326e9540'}
def post(q): return json.loads(urllib.request.urlopen(urllib.request.Request('https://api.hyperliquid.xyz/info',json.dumps(q).encode(),{'Content-Type':'application/json'}),timeout=60).read())
f=O+'hlp.json'
if not os.path.exists(f):
    D={}
    for k,a in V.items():
        j=post(dict(type='vaultDetails',vaultAddress=a));p=dict(j['portfolio']);D[k]=dict(name=j['name'],**{q:dict(pnl=[x for x in p[q]['pnlHistory'] if x[0]<C],av=[x for x in p[q]['accountValueHistory'] if x[0]<C]) for q in('allTime','perpAllTime')})
    json.dump(D,open(f,'w'))
D=json.load(open(f))
def ser(k,q='allTime'):
    a=pd.DataFrame(D[k][q]['pnl'],columns=['t','pnl']).astype(float).merge(pd.DataFrame(D[k][q]['av'],columns=['t','av']).astype(float),on='t');assert a.t.max()<C;a.index=pd.to_datetime(a.t,unit='ms');return a
if __name__=='__main__':
    for k in D: a=ser(k);print(k,D[k]['name'],len(a),a.index[0],a.index[-1],(a.index[1:]-a.index[:-1]).days.value_counts().to_dict());print(a.iloc[::8][['pnl','av']].round(0).to_string())
