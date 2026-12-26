import pandas as pd
D='/home/user/mint/research/academy/out/'
for f in('hidden_1.csv','dev_8001.csv'):
    d=pd.read_csv(D+f); d['name']=d.name.astype(str); t=d.pivot_table(index=['family','world'],columns='name',values='eq',sort=False)[['N2','T1','E1','EN','OP','GC','G1','G2','G3']]; print(f);print(t.round(2).to_string())
