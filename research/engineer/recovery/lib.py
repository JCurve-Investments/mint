import subprocess,json,bisect
from datetime import datetime as D,timezone
G='/tmp/hist'
C=[l.split()[:2] for l in open('/tmp/commits.txt')]; T=[int(t) for _,t in C]
def oids(idx):
    r=subprocess.run(['git','-C',G,'cat-file','--batch-check=%(objectname)'],input='\n'.join(C[i][0]+':data/seen_events.json' for i in idx),capture_output=True,text=True,env={'GIT_NO_LAZY_FETCH':'1','PATH':'/usr/bin:/bin:/usr/local/bin'})
    return r.stdout.split('\n')[:len(idx)]
def tree_oid(i): return subprocess.run(['git','-C',G,'ls-tree',C[i][0],'data/seen_events.json'],capture_output=True,text=True).stdout.split()[2]
def fetch(idx):
    o={i:tree_oid(i) for i in idx}
    L=sorted(set(o.values())); have=subprocess.run(['git','-C',G,'cat-file','--batch-check'],input='\n'.join(L),capture_output=True,text=True,env={'GIT_NO_LAZY_FETCH':'1','PATH':'/usr/bin:/bin:/usr/local/bin'}).stdout
    miss=[l.split()[0] for l in have.splitlines() if 'missing' in l]
    if miss: subprocess.run(['git','-C',G,'-c','fetch.negotiationAlgorithm=noop','fetch','-q','--no-tags','--no-write-fetch-head','--filter=blob:none','--stdin','origin'],input='\n'.join(miss),text=True,check=True)
    return o
def load(o): return {e['id']:e for e in json.loads(subprocess.run(['git','-C',G,'cat-file','blob',o],capture_output=True).stdout)['events']}
