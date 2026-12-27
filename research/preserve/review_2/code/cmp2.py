import pickle,pandas as pd
a,b=[pd.DataFrame(pickle.load(open(f'/tmp/rv2/r2_{v}.pkl','rb'))) for v in('old','new')]
a.columns=['J','after','vol','delay']+[x+y for x in('o_','ac_') for y in('cl','end','low','day')]; b.columns=['J','after','vol','delay']+[x+y for x in('off_','r_','s_') for y in('cl','end','low','day')]
D=pd.concat([a,b.iloc[:,4:]],axis=1); print('switch off equals before:',(D.o_end==D.off_end).all()); n=D[D.o_cl==0]; print('no closing',len(n),'same end',(n.o_end==n.r_end).all(),'new closes?',(n.r_cl>0).sum()); c=D[D.o_cl>0]; print('closed in',len(c),'smallest J',c.J.min())
print(c.groupby(['after']).agg({f'{p}_{q}':f for p in('o','ac','r','s') for q,f in(('cl','max'),('end','mean'))}).round(2).T.to_string()); print('worst day closings',c[['o_day','ac_day','r_day','s_day']].max().to_dict()); print('several closings after repair, share',(c.r_cl>1).mean(), 'max',c.r_cl.max()); print('repair worse than old by >.05',(c.r_end<c.o_end-.05).mean()); print((c.r_end<0).sum(),(c.o_end<0).sum())
print(c[c.r_cl>1][['J','after','vol','delay','o_cl','r_cl','r_day','o_end','r_end']].sort_values('r_cl').tail(6).to_string())
