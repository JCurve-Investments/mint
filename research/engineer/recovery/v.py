import sys; sys.path.insert(0,'/tmp'); from lib import *; import pickle,collections
import statistics as st
now={e['id']:e for e in json.load(open('/tmp/n.json'))['events']}; lost,S=pickle.load(open('/tmp/S.pkl','rb')); R=pickle.load(open('/tmp/R.pkl','rb')); O=pickle.load(open('/tmp/O.pkl','rb'))
ts=lambda s:D.fromisoformat(s).timestamp(); J=lambda x:json.dumps(x,sort_keys=True); IR=sorted(R)
c=collections.Counter(); lagb=[];lagm=[]; out={}; allsm={**S}
for k in lost:
    e=now[k]; fs=ts(e['first_seen']); f=e['prediction']['forecast']; late='made after the event' in (f.get('note')or'')
    i=bisect.bisect_left(T,fs); b=next((x for x in(i,i+1) if x in R and k in R[x]),None); prev=b is not None and (b-1 not in R and 'unk' or k not in R[b-1])
    if b is None: c['no birth']+=1; print('NOBIRTH',k,e['first_seen'],T[i]-fs); continue
    if prev is not True: c['prev']+=1; print('PREV',k,e['first_seen'],b,prev)
    lagb.append(T[b]-fs); B=R[b][k]
    c['first_seen same at birth']+=B['first_seen']==e['first_seen']; c['direction same at birth']+=(B['pred']or{}).get('direction')==e['prediction']['direction']
    if (B['pred']or{}).get('direction')!=e['prediction']['direction']: print('DIR',k,late,(B['pred']or{}).get('direction'),e['prediction']['direction'])
    j=bisect.bisect_left(T,ts(f['made'])); m=next((x for x in(j,j+1) if x in R and k in R[x] and J((R[x][k]['pred']or{}).get('forecast'))==J(f)),None)
    if m is None: c['forecast not found']+=1; print('NOFC',k,late,f['made']); continue
    if m-1 in R and k in R[m-1] and J((R[m-1][k]['pred']or{}).get('forecast'))==J(f): print('EARLIER',k)
    lagm.append(T[m]-ts(f['made'])); c['late' if late else 'ontime']+=1
    if late: c['v at birth '+str(((B['pred']or{}).get('forecast')or{}).get('version'))]+=1
    q=bisect.bisect_left(T,fs+29.9*86400)-1; r=R[q][k]['res']
    ok=r.get('final') and J(R[q][k]['pred'].get('forecast'))==J(f) and R[q][k]['first_seen']==e['first_seen']; c['saved ok']+=bool(ok)
    # agreement with every 6-hourly file from 10 days after first_seen
    sam=[S[x][k]['res'] for x in S if k in S[x] and x>m and 10<=(T[x]-fs)/86400<=29.9]; c['same in every file day 10-29.9']+=all(J(x)==J(r) for x in sam); 
    if not all(J(x)==J(r) for x in sam): print('VAR',k,len(sam),sum(J(x)!=J(r) for x in sam))
    ff=min(T[x] for x in S if x>=m and k in S[x] and (S[x][k]['res']or{}).get('final')); c['final only after forecast saved']+=ff>T[m]
    end=fs+f['window_hours']*3600; c['made before window end']+=ts(f['made'])<end
    out[k]=dict(result=r,birth=C[b],made=C[m],saved=C[q],late=late,n=len(sam))
print(c); print('birth lag s',min(lagb),st.median(lagb),max(lagb)); print('made lag s',min(lagm),st.median(lagm),max(lagm))
print(collections.Counter((v['late'],v['result']['verdict']) for v in out.values())); print(len(out)); pickle.dump(out,open('/tmp/out.pkl','wb'))
