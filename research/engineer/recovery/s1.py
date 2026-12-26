import sys; sys.path.insert(0,'/tmp'); from lib import *
import pickle
idx=sorted(set(range(0,len(C),72))|{len(C)-1}); o=fetch(idx); S={}
lost=[e['id'] for e in json.load(open('/tmp/n.json'))['events'] if ((e.get('outcome')or{}).get('result')or{}).get('verdict')=='no_price']
for i in idx:
    m=load(o[i]); S[i]={k:dict(first_seen=m[k]['first_seen'],pred=m[k].get('prediction'),res=(m[k].get('outcome')or{}).get('result'),state=m[k]['state'],asset=m[k]['asset'],effect=(m[k].get('outcome')or{}).get('effect')) for k in lost if k in m}
pickle.dump((lost,S),open('/tmp/S.pkl','wb')); print(len(idx),len(lost))
