"""Offline tests of the recorder with a made-up exchange. usage: unit.py ../../bids/live | .   -> which faults are there?"""
import sys,os,json,tempfile,importlib,shutil,gzip
d,mod=sys.argv[1],sys.argv[2];sys.path.insert(0,d);R=importlib.import_module(mod)
T0=1798000000//3600*3600;clock=[T0];R.now=lambda:clock[0]
def say(l,ok): print(('ok    ' if ok else 'FAULT '),l)
# 1 results lost when time runs out in the middle of settling
st=dict(open={f'N|KXA{i:04d}-26DEC25-X|1':[T0-90000,0] for i in range(250)},re=[],px={},r3={});calls=[0]
def get(u,must=False):
    calls[0]+=1
    if calls[0]>1: raise TimeoutError
    return dict(markets=[dict(ticker=t,status='finalized',result='no',settlement_value_dollars='0.0',close_time='x') for t in u.split('tickers=')[1].split(',')])
R.net.get=get;out=[]
try: out=R.settle(st)
except TimeoutError: pass
say(f'results written {len(out)}, removed from the open list {250-len(st["open"])}',len(out)==250-len(st['open']))
# 2 a very long tape gives a false "trade gone"
tape=[dict(trade_id=str(i),created_time=R.iso(T0+i//20)[:-1]+'.5Z',yes_price_dollars='0.9',count_fp='1',taker_side='yes') for i in range(40000)][::-1]
def get2(u,must=False):
    a=int(u.split('cursor=')[1]) if 'cursor=' in u else 0
    return dict(trades=tape[a:a+1000],cursor=str(a+1000) if a+1000<len(tape) else '')
R.net.get=get2;clock[0]=T0+90000;st=dict(open={},re=[['N|t|1','t',T0+.5,0,[['3',90.,1.]]]]);o=R.reread(st);say(f'trade still on a tape of 40,000 prints read as gone: {o[0].get("gone")}',not o[0].get('gone'))
# 3 chain: changed file, changed window or void flag, torn last line
def fresh():
    x=tempfile.mkdtemp();L=R.Log(x);L.write('a',[dict(k='head')],kind='bids',window='w',void=True);L.write('b',[dict(k='head')],kind='bids',window='w2',void=False);return x
def loads(x):
    try: R.Log(x);return True
    except Exception: return False
x=fresh();open(x+'/log/a.jsonl.gz','wb').write(gzip.compress(b'{}'));say('changed file is noticed',not loads(x))
x=fresh();c=open(x+'/chain.jsonl').read();open(x+'/chain.jsonl','w').write(c.replace('"void": true','"void": false'));say('changed "void" mark or window is noticed',not loads(x))
x=fresh();open(x+'/chain.jsonl','a').write('{"file": "log/c');say('program lives on after a torn last line',loads(x))
# 4 lost cache
say('open fills can be rebuilt from the log',hasattr(R,'rebuild'))
# 5 end dates
say(f"runs 16 weeks and then settles (bids end {R.P.get('bids_until')}, stop {R.P['stop_after']})",R.P['stop_after']>='2027-04-25')
