"""How often would the pot move to the crash orders and back, what would the change of quote coin cost, and how far did the quote coins themselves fall?"""
import json; from confirm import *
O={}; n=0; d=0; g=0
for m in CON:
    f=f"{D}state_{m}.npz"
    if not os.path.exists(f): continue
    b=np.load(f)["breadth"]>=.25; k=np.flatnonzero(b); n+=int((np.diff(k)>60).sum()+1) if len(k) else 0; g+=int(b.sum()); d+=len(b)/1440
O["gate"]=dict(episodes_a_year=round(n/d*365.25),share_of_minutes=round(g/d/1440,4),cost_points_a_year_if_all_money_changes_coin_twice_at_10bp=round(n/d*365.25*.002*.1*100,2))
for q in("FDUSD","USDC","TUSD"):
    try: a=np.load(f"/home/user/w/data/r3/principle/{q}USDT.npy",allow_pickle=True); O[q+" array"]=str(a.shape)+str(a[-1])[:120]
    except Exception as e: O[q]=str(e)
print(json.dumps(O,indent=1)); json.dump(O,open("../out/gate.json","w"),indent=1)
for q in("FDUSD","USDC","TUSD"):
    a=np.load(f"/home/user/w/data/r3/principle/{q}USDT.npy",allow_pickle=True); a=a[(a[:,0]>=pd.Timestamp("2023-08-01").timestamp())&(a[:,0]<pd.Timestamp("2025-07-01").timestamp())]; s=pd.Series(a[:,4],pd.to_datetime(a[:,0],unit="s")); dly=s.resample("1D").last(); i=int(np.argmin(a[:,3])); O[q+" against USDT since August 2023"]=dict(lowest=float(a[i,3]),when=str(pd.to_datetime(a[i,0],unit="s")),worst_day_close=round(float(100*(dly/dly.shift()-1).min()),2),lowest_day_close=float(dly.min()),lowest_day=str(dly.idxmin().date())); O.pop(q+" array",None)
json.dump(O,open("../out/gate.json","w"),indent=1); print(json.dumps(O,indent=1))
