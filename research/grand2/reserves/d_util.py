from real import DD,OUT,RUN,stat; import numpy as np, pandas as pd, json; from scipy.stats import norm
T=pd.Timestamp; tb0=pd.read_csv("/tmp/e8/raw/t3/dtb3.csv",index_col=0,parse_dates=True).iloc[:,0]; tb0=pd.to_numeric(tb0,errors="coerce").ffill()/100
def get(s): d=pd.read_csv(DD+s.replace("^","_")+".csv",index_col=0,parse_dates=True); d["r"]=(d.close+d["div"])/d.close.shift(1)-1; return d
def bill(ix): d=np.r_[0,np.diff(ix.values).astype("timedelta64[D]").astype(int)]; return pd.Series(tb0.reindex(ix,method="ffill").shift(1).fillna(0).values*d/365,ix)
