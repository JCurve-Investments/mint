import sys; sys.argv=['x','dev']; from s2 import *
q=np.log(p[:'2023']).diff().abs(); t=q.index.tz_localize('UTC').tz_convert('America/New_York')
print('Sunday by NY hour',(1e4*q[t.dayofweek==6].groupby(t.hour[t.dayofweek==6]).mean()).round(1).to_dict()); w=t.dayofweek<5; print('weekday',(1e4*q[w].groupby(t.hour[w]).mean()).round(1).to_dict())
D=np.log(at(P,G.index,'16h',1)/G)[:'2023']; print('gap level %',(100*D).describe().round(2).to_dict()); print((100*D).groupby(D.index.to_period('Q')).agg(['median','std']).round(2).T.to_string())
