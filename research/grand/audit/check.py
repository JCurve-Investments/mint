"""Read-only checks on the forward tests: rule hashes, record chains, V1/LONG200 accounting, data stores, commit times."""
import subprocess, json, hashlib, csv, io, datetime as dt, re
R='/home/user/w/r'; A='/home/user/w/run/audit'; sha=dict(l.split() for l in open(A+'/sha'))
def git(*a): return subprocess.run(['git','-C',R,*a],capture_output=True).stdout
def show(b,p): return git('show',f'{sha[b]}:{p}')
def h(b): return hashlib.sha256(b).hexdigest()[:16]
def cat(br,fs): return h(b''.join(show(br,f) for f in fs))
def table(br,p): return list(csv.DictReader(io.StringIO(show(br,p).decode())))
out={}
def hashes():
    H={}
    def put(n,calc,frozen): H[n]=dict(calc=calc,frozen=frozen,match=calc==frozen)
    d='research/ideal/forward'; c=json.loads(show('1hg7pr',d+'/v14/log/config.json'))
    put('V1',cat('1hg7pr',[d+'/v14/live.py',d+'/tracker.py',d+'/v14/FWD_V1_PREREG.md']),c['rules_hash'])
    e='research/dd/forward200'; c2=json.loads(show('5ehhq1',e+'/log/config.json'))
    put('LONG200',cat('5ehhq1',[e+'/'+f for f in ('long200.py','v14/live.py','tracker.py','FWD_LONG200_PREREG.md')]),c2['rules_hash'])
    for n,br,cc in (('V1 config','1hg7pr',c),('LONG200 config','5ehhq1',c2)):
        cc=dict(cc); f=cc.pop('frozen'); put(n,h(json.dumps(cc,sort_keys=True).encode()),f)
    put('HYB',cat('evowtm',['research/hybrid/forward/fwd_hybrid.py','research/hybrid/forward/FWD_HYB_PREREG.md','research/hybrid/engine/hybrid.py','research/v3/shadow/shadow.py','research/v3/unified/u3.py','research/timemachine/sim.py']),json.loads(show('evowtm','research/hybrid/forward/launch.json'))['rules_hash'])
    put('SH',cat('evowtm',['research/v3/shadow/shadow.py','research/v3/shadow/FORWARD_SHADOW_PREREG.md','research/v3/unified/u3.py','research/timemachine/sim.py','research/v2/p1/shock.py']),json.loads(show('evowtm','research/v3/shadow/frozen_model.json'))['rules_hash'])
    L=json.loads(show('evowtm','research/hybrid/forward/launch.json'))
    for a,v in L['assets'].items():
        for k in ('HYBF','HYB'):
            if k in v: put(f'HYB params {a} {k}',h(show('evowtm',f'research/hybrid/forward/params/{a}_{k}.json')),v[k])
    src=show('ee9zkn','research/hybrid/carry/forward/carry_fwd.py').decode(); ns={}
    exec(src[src.index('RULES = {'):src.index('PFS =')],ns)
    x=hashlib.sha256(json.dumps(ns['RULES'],sort_keys=True).encode()); x.update(show('ee9zkn','research/hybrid/carry/forward/FWD_CARRY_PREREG.md'))
    put('CARRY (rules dict+text only)',x.hexdigest()[:16],json.loads(show('ee9zkn','research/hybrid/carry/forward/launch.json'))['rules_hash'])
    o='research/intel1/orders_live'
    for l in show('5zn00n',o+'/RULES.txt').decode().split('\n'):
        if l: s,f=l.split(); put('ORDERS '+f,hashlib.sha256(show('5zn00n',o+'/'+f)).hexdigest(),s)
    d='research/confidence/dips_forward'; r=table('5zn00n',d+'/log/decisions.csv'); put('DIPS',cat('5zn00n',[d+'/'+f for f in ('dips.py','evaluate.py','FWD_DIPS_PREREG.md')]),r[0]['rules'])
    d='research/tech1/forward'; r=table('2rwvad',d+'/log/2026-12-23.csv'); put('PIC',cat('2rwvad',[d+'/'+f for f in ('reader.py','evaluate.py','FWD_PIC_PREREG.md','markets.csv','weights.npz')]),r[0]['rules'])
    out['pic_rows']=dict(rows=len(r),markets=len(table('2rwvad',d+'/markets.csv')),late=sum(x['late']!='0' for x in r),first_logged=r[0]['logged'],kinds_without_row=len(table('2rwvad',d+'/markets.csv'))-len(r))
    out['hashes']=H
def chains():
    C={}
    for n,br,d in (('V1','1hg7pr','research/ideal/forward/v14/log'),('LONG200','5ehhq1','research/dd/forward200/log')):
        cfg=json.loads(show(br,d+'/config.json')); bad=[]
        for f in ('decisions','daily'):
            rows=list(csv.reader(io.StringIO(show(br,f'{d}/{f}.csv').decode()))); cols=rows[0]; prev='0'*16
            for i,v in enumerate(rows[1:],2):
                r=dict(zip(cols,v)); dg=hashlib.sha256(json.dumps([r.get(c,'') for c in cols if c!='hash']).encode()).hexdigest()[:16]
                if r['prev']!=prev or dg!=r['hash']: bad.append((f,i))
                prev=r['hash']
                if f=='decisions':
                    t,l,nn=(dt.datetime.fromisoformat(r[k].replace('Z','+00:00')) for k in ('decision_utc','logged_utc','newest_input_utc'))
                    if nn>t or l<t or l>t+dt.timedelta(hours=1) or r['rules_hash']!=cfg['rules_hash']: bad.append((f,i,'timing'))
        C[n]=dict(problems=bad,decisions=len(table(br,d+'/decisions.csv')),days=len(table(br,d+'/daily.csv')))
    out['chains']=C
def account():
    d='research/ideal/forward/v14'; bars={k:v for k,v in json.loads(show('1hg7pr',d+'/data/btc_6h.json')).items()}
    D=table('1hg7pr',d+'/log/decisions.csv'); Y=table('1hg7pr',d+'/log/daily.csv'); res=[]
    T=lambda s:dt.datetime.fromisoformat(s.replace('Z','+00:00')); first=T(json.loads(show('1hg7pr',d+'/log/config.json'))['first_slot'])
    for y in Y:
        day=dt.date.fromisoformat(y['day']); m0=dt.datetime(day.year,day.month,day.day,tzinfo=dt.timezone.utc); marks=[m0+dt.timedelta(hours=6*i) for i in range(5)]
        k=lambda t:t.strftime('%Y-%m-%dT%H:%M:%SZ')
        fund=float(re.search(r'funding ([\d.]+) bp',y['note']).group(1))/1e4; bill=float(y['cash'])/(sum(m>=first for m in marks[:4])/4)
        val={}
        for model,books in (('version 1',['btc 00','btc 06','btc 12','btc 18']),("today's rules",['btc 00'])):
            btc=0
            for b in books:
                for s,e in zip(marks,marks[1:]):
                    q=[r for r in D if r['model']==model and r['book']==b and T(r['decision_utc'])<=s]
                    w=float(q[-1]['held_weight']) if q else 0
                    if q: btc+=w*(bars[k(e)]-bars[k(s)])/float(q[-1]['price'])/len(books)
                    if s>=first: btc+=((-(w-.75)*fund-.01/365) if model=='version 1' else (1-w)*bill)/4/len(books)
                btc-=sum(float(r['cost_actual']) for r in D if r['model']==model and r['book']==b and T(r['decision_utc']).date()==day)/len(books)
            g=[r for r in D if r['model']==model and r['book']=='gold' and T(r['decision_utc'])<marks[4]]
            assert not any(float(r['held_weight']) for r in g), 'gold held: extend recount'
            live=sum(m>=first for m in marks[:4])/4; val[model]=.5*btc+.5*bill*live
        res.append(dict(day=y['day'],candidate_logged=float(y['candidate']),candidate_recount=val['version 1'],champion_logged=float(y['champion']),champion_recount=val["today's rules"],
            funding_bp=fund*1e4, candidate_funding_book=.5*.75*fund*(sum(m>=first for m in marks[:4])/4)))
    out['recount_V1']=res; out['recount_V1_max_gap']=max(max(abs(r['candidate_logged']-r['candidate_recount']),abs(r['champion_logged']-r['champion_recount'])) for r in res)
def stores():
    S={}
    for br,f in (('1hg7pr','research/ideal/forward/v14/data/btc_6h.json'),('1hg7pr','research/ideal/forward/v14/data/gold.json')):
        cs=git('log','--reverse','--format=%H',sha[br],'--',f).decode().split(); prev={}; ch=0
        for c in cs:
            x=json.loads(git('show',f'{c}:{f}')); ch+=sum(k not in x or x[k]!=v for k,v in prev.items()); prev=x
        S[f]=dict(versions=len(cs),values_changed=ch)
    for br,f in (('gk1a1j',x) for x in ('reader_feed.csv','reader_outputs.jsonl','auditor_labels.csv','auditor_A1.jsonl','auditor_A2.jsonl','auditor_A3.jsonl')):
        p='research/v2/reader/r2/shadow/'+f; cs=git('log','--reverse','--format=%H',sha[br],'--',p).decode().split(); prev=b''; bad=0
        for c in cs:
            x=git('show',f'{c}:{p}'); bad+=not x.startswith(prev); prev=x
        S[p]=dict(versions=len(cs),non_appends=bad)
    out['stores']=S
def times():
    """For every log row: minutes from its stated decision time to the commit that first carried it."""
    M={}
    for n,br,p,key in (('V1','1hg7pr','research/ideal/forward/v14/log/decisions.csv','decision_utc'),('HYB','evowtm','research/hybrid/forward/log/journal.csv','date'),('SH','evowtm','research/v3/shadow/log/decisions.csv','date'),('CARRY','ee9zkn','research/hybrid/carry/forward/log/decisions.csv','date')):
        seen=0; L=[]
        for line in git('log','--reverse','--format=%H %cI',sha[br],'--',p).decode().split('\n'):
            if not line: continue
            c,t=line.split(); rows=list(csv.DictReader(io.StringIO(git('show',f'{c}:{p}').decode())))
            for r in rows[seen:]:
                s=r[key]; s=s.replace('Z','+00:00') if 'T' in s else s+'T00:00:00+00:00'
                L.append((r.get('asset') or r.get('book') or ('btc' if 'btc' in str(r) else ''),r[key],round((dt.datetime.fromisoformat(t)-dt.datetime.fromisoformat(s)).total_seconds()/60),r.get('backfilled','0')))
            seen=len(rows)
        btc=[x for x in L if n=='CARRY' or str(x[0]).startswith('btc')]
        M[n]=dict(rows=len(L),btc_rows=len(btc),btc_minutes_after_00=sorted({(x[1],x[2],x[3]) for x in btc}) if n!='V1' else [min(x[2] for x in L),max(x[2] for x in L)])
    out['commit_delay']=M
    out['carry_stale']=[(r['date'],r['w_hybf'],r['w_source']) for r in table('ee9zkn','research/hybrid/carry/forward/log/decisions.csv')]
for f in (hashes,chains,account,stores,times): f()
json.dump(out,open(A+'/checks.json','w'),indent=1,default=str)
