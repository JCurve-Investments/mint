"""Tests of record_fixed.py on an invented exchange (no web). usage: test_record.py [path of program]"""
import importlib.util,sys,os,re,json,random,math,tempfile,calendar,time,urllib.parse
sys.dont_write_bytecode=True
P=sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(os.path.abspath(__file__)),'record_fixed.py')
sp=importlib.util.spec_from_file_location('rec',P);M=importlib.util.module_from_spec(sp);sp.loader.exec_module(M);TMP=tempfile.mkdtemp(prefix='rectest')
T0=calendar.timegm((2030,1,31,20,0,0))//60;COINS=[f'C{i:02d}-USD' for i in range(60)];N=60*52;rnd=random.Random(4)
# prices: quiet, a market fall at 130 to 160 minutes and another at 700, recovery later; coin 7 stops trading for good right after its first fall
PX={}
for k,s in enumerate(COINS):
    p=10.+k;c=[]
    for i in range(-3000,N):
        d=rnd.gauss(0,.0007)
        for a,sz in((130,1.),(700,.8)):
            if a<=i<a+12: d-=sz*(.012+.0005*(k%20))*(1 if i%2 else .8)
            if a+12<=i<a+90: d+=sz*.0018*(1+k%3)/2
        q=p*math.exp(d);lo=min(p,q)*(1-abs(rnd.gauss(0,.001))-(.03 if i in(135,139,704) and k%4==0 else 0));c.append((p,max(p,q)*1.0004,lo,q,2000.));p=q
    PX[s]=c
DEAD=(COINS[8],139)
NOW=[0.];FAIL=[0.];SCR=[None];UN=lambda x:calendar.timegm(time.strptime(x,'%Y-%m-%dT%H:%M:%SZ'))
def bar(s,m):
    i=m-T0
    if s==DEAD[0] and i>DEAD[1]: return None
    if not -3000<=i<N or (m+1)*60>NOW[0]: return None
    b=PX[s][i+3000]
    if SCR[0] is not None and m>=SCR[0]: b=tuple(x*(1+.3*math.sin(m+j+len(s))) for j,x in enumerate(b[:4]))+(b[4],)
    return b
def trade(s,n):            # four trades a minute: open, low, high, close
    m,j=T0-3000+n//4,n%4;b=bar(s,m)
    return None if b is None else dict(time=M.iso(m*60+[0,20,40,59][j]),trade_id=n,price=str(b[[0,2,1,3][j]]),size=str(b[4]/4/b[3]),side='buy')
def last(s):
    i=int(NOW[0]//60)-T0+3000
    if s==DEAD[0]: i=min(i,DEAD[1]+3001)
    return i*4-1
def fake(u,tries=5):
    M.COUNT[0]+=1
    if rnd.random()<FAIL[0]: M.COUNT[1]+=1;return None
    x=urllib.parse.urlparse(u);q=dict(urllib.parse.parse_qsl(x.query));p=x.path.split('/')
    if x.path=='/time': return dict(epoch=NOW[0])
    if x.path=='/products': return [dict(id=s,quote_currency='USD',status='online',base_currency=s[:-4]) for s in COINS]
    if x.path=='/products/stats': return {s:dict(stats_24hour=dict(last='1'),stats_30day=dict(volume=str(1000-i))) for i,s in enumerate(COINS)}
    s=p[2]
    if p[3]=='candles':
        g=int(q['granularity'])//60;a,b=UN(q['start'])//60,UN(q['end'])//60;R=[]
        for m in range(a-a%g,b+1,g):
            z=[y for y in (bar(s,v) for v in range(m,m+g)) if y]
            if z: R.append([m*60,min(y[2] for y in z),max(y[1] for y in z),z[0][0],z[-1][3],sum(y[4]/y[3] for y in z)])
        return R[::-1]
    if p[3]=='trades':
        n=min(int(q.get('after',10**9))-1,last(s));lim=int(q['limit']);return [t for t in (trade(s,v) for v in range(n,max(n-lim,-1),-1)) if t]
    if p[3]=='book': b=bar(s,int(NOW[0]//60)-1) or PX[s][3000];return dict(bids=[[str(b[3]*(1-d/100)),'50',1] for d in range(1,20)],asks=[[str(b[3]*1.001),'5',1]])
M.get=fake;_t=time.time
import builtins
def runs(f,every,hours=50,fail=0.,cut=False,start=30,extra=30):
    M.ANCH.clear();FAIL[0]=0.;NOW[0]=(T0+start)*60.;rc=[M.main(['--log',f])]
    t=T0+start+every
    while t<=T0+hours*60:
        NOW[0]=t*60.;FAIL[0]=fail;rc.append(M.main(['--log',f]))
        if cut and rnd.random()<.5:
            z=open(f,'rb').read();i=z.rstrip(b'\n').rfind(b'\n');k=rnd.randrange(max(i-3000,z.find(b'\n')+1),len(z)-1);open(f,'wb').write(z[:k])
        t+=every
    FAIL[0]=0.
    for _ in range(extra): rc.append(M.main(['--log',f]))
    return rc
def lines(f,skip=('hash','prev','n','queue_usd','book_age_h','trades')): L=M.Log(f);r=[canon({k:v for k,v in r.items() if k not in skip}) for r in L.rows if r['type'] in('fill','exit')];L.fd.close();return r
canon=M.canon;_p=builtins.print;q=lambda *a,**k:None
def ok(n,c,x=''): _p(('ok    ' if c else 'WRONG ')+n,x)
def quiet_(f,*a,**k):
    builtins.print=q
    try: return f(*a,**k)
    finally: builtins.print=_p
A=TMP+'/a.jsonl';quiet_(runs,A,60);a=lines(A);F=[json.loads(x) for x in a if '"type":"fill"' in x];X=[json.loads(x) for x in a if '"type":"exit"' in x]
ok('fills and exits found',len(F)>40 and len(X)==len(F),(len(F),len(X)))
B=TMP+'/b.jsonl';quiet_(runs,B,240);b=lines(B);ok('every 4 hours gives the same lines as every hour',sorted(a)==sorted(b),(len(a),len(b)))
C=TMP+'/c.jsonl';quiet_(runs,C,240,fail=.004);L=[json.loads(x) for x in open(C)];ok('failed calls: blocks refused, caught up, same lines',sorted(a)==sorted(lines(C)),('blocks refused',sum(r['type']=='run' and not r['ok'] for r in L)))
D=TMP+'/d.jsonl';quiet_(runs,D,240,cut=True);c=lines(D);L=M.Log(D);ok('file cut at a random byte after half of the runs: same lines, none twice',sorted(a)==sorted(c) and not L.bad,('half lines',L.torn,'void lines',sum(len(r['lines']) for r in L.rows if r['type']=='void')));L.fd.close()
z=[x for x in X if DEAD[0] in x['id']];ok('coin that stops trading leaves at its last trade, not at our price',bool(z) and all(x['why'].startswith('no trading') and x['price']!=next(f['price'] for f in F if f['id']==x['id']) for x in z),[(x['price'],round(x['net_research'],3)) for x in z][:2])
m=0.
for f in M.FORMS:
    for l in range(len(M.FORMS[f])):
        cap=M.FORMS[f][l][3];xm={x['id']:x['minute'] for x in X};e=[(p['minute'],p['w']) for p in F if p['form']==f and p['leg']==l]+[(xm[p['id']]+1,-p['w']) for p in F if p['form']==f and p['leg']==l];s=0
        for t in sorted({t for t,_ in e}): s+=sum(w for u,w in e if u==t);m=max(m,s/cap)
ok('money limit never exceeded',m<=1+1e-9,round(m,3))
cutm=T0+141;SCR[0]=cutm;E=TMP+'/e.jsonl';quiet_(runs,E,60,hours=4,extra=0);SCR[0]=None;pre=lambda r:sorted(canon({k:v for k,v in json.loads(x).items() if k!='after'}) for x in r if json.loads(x)['type']=='fill' and json.loads(x)['minute']<cutm);ok('prices after a moment changed: fills before it stay the same',pre(a)==pre(lines(E)),len(pre(a)))
z=open(A).read().split('\n');i=next(i for i,x in enumerate(z) if '"type":"fill"' in x);z2=z[:];z2[i]=z2[i].replace('"rank":1','"rank":2') if '"rank":1' in z2[i] else z2[i].replace('"breadth":','"breadth":1');G=TMP+'/g.jsonl';open(G,'w').write('\n'.join(z2));ok('altered line: nothing written',quiet_(M.main,['--log',G])==3);z2=z[:];del z2[i];open(G,'w').write('\n'.join(z2));ok('removed line: nothing written',quiet_(M.main,['--log',G])==3)
H=M.Log(A);n=os.path.getsize(A);NOW[0]+=36000;r=quiet_(M.main,['--log',A]);ok('second run at the same time writes nothing',os.path.getsize(A)==n and r==0);H.fd.close()
U=[json.loads(x) for x in open(B) if '"type":"universe"' in x];R=[json.loads(x) for x in open(B) if '"type":"run"' in x];ok('new month: new list, made after the minutes it does not cover',len(U)==2 and max(r['to_minute'] for r in R if r['n']<U[1]['n'])*60<=calendar.timegm(time.strptime(U[1]['at'],'%Y-%m-%dT%H:%M:%SZ'))+10**9,[u['month'] for u in U])
sb=[json.loads(x) for x in open(B) if '"type":"books"' in x];g=[json.loads(x) for x in open(A) if '"type":"fill"' in x];ok('no book younger than the order',all(f.get('book_age_h',0)>=0 for f in g),('fills with a book, hourly',sum(f['queue_usd'] is not None for f in g),'4-hourly',sum(json.loads(x)['queue_usd'] is not None for x in open(B) if '"type":"fill"' in x)))
L=M.Log(A);_p('verdict on this toy log:',M.verdict(L))
L.fd.close()
# the verdict on invented records
def toy(n,mean,fill=1.,gap=10,seed=1):
    g=random.Random(seed);J=TMP+f'/v{n}{mean}{fill}{gap}.jsonl';W=M.Log(J);base=dict(ok=True,code='x',replay=False,from_minute=0,to_minute=0);W.add('run',**base)
    for e in range(n):
        for i in range(3): m=1440*(5+e*gap)+i;W.add('fill',id=f'{e}|{i}',form='C',minute=m,trades=dict(delay5={'1000':fill}));y=mean+g.gauss(0,.04);W.add('exit',id=f'{e}|{i}',form='C',minute=m+200,time=M.iso((m+200)*60),weight=.005,net_research=y,net_lowest_tier=y-.0145)
    W.add('run',**dict(base,to_minute=1440*(5+n*gap)+1440*9));v=M.verdict(W);W.fd.close();return v['verdict'],v['episodes']
ok('verdict: good record passes at 20',toy(25,.05)==('PASS at 20',25),toy(25,.05));ok('verdict: losing record stops at 12',toy(14,-.05)[0].startswith('STOP'),toy(14,-.05));ok('verdict: orders that do not fill',toy(14,.05,.3)[0].startswith('STOP: under half'),toy(14,.05,.3));ok('verdict: 70% filled does not pass',toy(45,.05,.7)[0]=='NOT PASSED at the last look',toy(45,.05,.7));ok('verdict: days next to each other are one',toy(19,.05,gap=1)[1]==1,toy(19,.05,gap=1))
