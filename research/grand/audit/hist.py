"""Read-only history checks: append-only logs, edits to non-log files after launch."""
import subprocess, sys, json, re
R='/home/user/w/r'
def git(*a): return subprocess.run(['git','-C',R,*a],capture_output=True,text=True,errors='replace').stdout
sha=dict(l.split() for l in open('/home/user/w/run/audit/sha'))
T={'V1':('1hg7pr',['research/ideal/forward']),'LONG200':('5ehhq1',['research/dd/forward200']),
'HYB':('evowtm',['research/hybrid/forward','research/hybrid/engine/hybrid.py','research/timemachine/data/pit.py']),'SH':('evowtm',['research/v3/shadow']),
'CARRY':('ee9zkn',['research/hybrid/carry/forward']),'ORDERS':('5zn00n',['research/intel1/orders_live']),'DIPS':('5zn00n',['research/confidence/dips_forward']),
'EIGHT':('5zn00n',['research/eight/forward','research/eight/collect.py']),'PIC':('2rwvad',['research/tech1/forward']),'MONTHEND':('1c393d',['research/p226/monthend_forward']),
'READER':('gk1a1j',['research/v2/reader/r2','research/v2/reader/prompt_r2.md','research/v2/reader/guide_r2.md']),'ANT':('egg5ej',['research/hybrid/anticipation/forward','research/hybrid/anticipation/collect']),
'OPT':('x4xtlq',['research/hybrid/options/forward','research/hybrid/options/collect_0655.py','research/hybrid/options/FORWARD_PREREG_OPT.md']),'VOL':('mqm673',['research/volopt/fwdvol','research/volopt/forward','research/volopt/collect']),'LAT':('tjn2iv',['research/hybrid/latency/forward'])}
out={}
for name,(b,paths) in T.items():
    s=sha[b]; log=git('log','--reverse','--format=@%H|%cI|%s','--name-status','--no-renames',s,'--',*paths)
    cur=None; bad=[]; edits=[]; files={}; n=0; first={}
    for l in log.splitlines():
        if l.startswith('@'): cur=l[1:].split('|'); n+=1; continue
        if not l.strip(): continue
        st,f=l.split('\t')[0],l.split('\t')[-1]
        is_log=bool(re.search(r'(/log/|/forward/runs/|/forward/data/|/v14/data/|eight/forward/|/forward/.*\.(jsonl|csv|json)$|status\.json|results_r2\.json|misses_r2)',f))
        if not is_log:
            if st!='A': edits.append((cur[0][:9],cur[1],st,f,cur[2][:60]))
            else: first.setdefault(f,cur[1])
            continue
        if st=='D': bad.append((cur[0][:9],cur[1],'deleted',f)); continue
        if st=='M' and f.endswith(('.csv','.jsonl')) and ('/log/' in f or 'forward/' in f):
            new=git('show',f'{cur[0]}:{f}'); parents=git('rev-list','--parents','-n1',cur[0]).split()[1:]
            old=git('show',f'{parents[0]}:{f}')
            if not new.startswith(old):
                o=old.splitlines(); nn=set(new.splitlines()); lost=[i+1 for i,x in enumerate(o) if x not in nn]
                bad.append((cur[0][:9],cur[1],'not append (rows lost/changed: %d of %d, first line %s; merge=%s)'%(len(lost),len(o),lost[:1],len(parents)>1),f))
    out[name]=dict(commits=n,log_rewrites=bad,nonlog_edits=edits,added=first)
json.dump(out,open('/home/user/w/run/audit/hist.json','w'),indent=1)
for k,v in out.items():
    print('##',k,'commits',v['commits'],'rewrites',len(v['log_rewrites']),'edits',len(v['nonlog_edits']))
    agg={}
    for x in v['log_rewrites']: agg.setdefault((x[3],x[2].split(';')[0][:25]),[]).append(x)
    for kk,x in list(agg.items())[:8]: print('  RW',len(x),x[0][:3],x[0][3])
    for x in v['nonlog_edits'][:25]: print('  ED',x)
