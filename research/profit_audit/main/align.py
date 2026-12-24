from acct import *
for f,a in (("replay_btc","btc"),("replay_hybrid_btc","btc"),("replay_gold","gold"),("replay_hybrid_gold","gold")):
    d=json.load(open(f"{TM}/{f}.json"))["days"]; i=pd.to_datetime([x[0] for x in d]); e=pd.Series([x[2] for x in d],i).pct_change(); p=pd.Series([x[1] for x in d],i).pct_change(); w=pd.Series([x[6] for x in d],i)
    print(f,{k:round(float(np.corrcoef((w.shift(k)*p.shift(j)).fillna(0)[5:-5],e.fillna(0)[5:-5])[0,1]),3) for k in (-1,0,1,2) for j in (0,)},'price shifted -1:',{k:round(float(np.corrcoef((w.shift(k)*p.shift(-1)).fillna(0)[5:-5],e.fillna(0)[5:-5])[0,1]),3) for k in (-1,0,1,2)}, 'days', d[0][:2], d[1][:2])
print(GPX.tail(3), PX.tail(2)); print(H1.reindex(PX.index)['2020':].sub(PX['2020':]).abs().max())
