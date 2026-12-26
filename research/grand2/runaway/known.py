from eng import *
pd.set_option('display.width',250,'display.max_rows',500,'display.max_columns',40)
R=[]
for D in(10,15,20,30,40,50,.33,.5,.67):
    f=early(pd.read_parquet(S+f'm_{D}_24.parquet')); f['open']=np.where(f.tocut>=1,'before cut','after cut')
    f['grp']=np.where(~f.dated,'undated',f.open); f['side']=np.where(f.Y==1,'YES','NO')
    f['act']=(f.nsw>=3)
    for lab,v in(('all',f),('active',f[f.act]),('active, not leaky',f[f.act&f['cat'].isin(['Climate and Weather','Crypto','Economics'])])):
        r=table(v,['grp','side','per'],minn=25); r.insert(0,'d',D); r.insert(0,'part',lab); R.append(r)
R=pd.concat(R);R.to_csv(H+'/out/known.csv',index=False,float_format='%.3f')
P=R.pivot_table(index=['part','grp','side','d'],columns='per',values=['n','g','g_se','g_w','g_wse','usds'],sort=False).swaplevel(axis=1).sort_index(axis=1,level=0,sort_remaining=False); print(P.round(1).to_string())
