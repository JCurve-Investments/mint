"""Builds record_fixed.py from ../../bids/live/record.py by exact replacements (each must match once)."""
s=open('../../bids/live/record.py').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]);s=s.replace(a,b)
r('"""Hourly paper record of two bid rules on Kalshi (rule N and rule R3). Public GET calls only: no login, no order can be sent.','"""Paper record of two bid rules on Kalshi (rule N and rule R3), run every four hours. Public GET calls only: no login, no order can be sent.\nReviewed copy (review/bids): one list of rule N bids is written before the next full hour and stands for up to SLOTS hours; slot 0 is rule N as registered, slots 1 to 3 the line "held".')
r('VERSION = 1','VERSION = 2')
r("share=.5, cap=100, lead_min=6,","share=.5, cap=100, lead_min=6, slots=4,")
r("stop_after='2027-03-01')","bids_until='2027-04-18', stop_after='2027-05-10')   # 16 weeks of bids, then three weeks to settle and read again")
# --- network: clock check, page limit made visible
r("def __init__(s): s.ok = s.slow = s.bad = 0; s.deadline = 0","def __init__(s): s.ok = s.slow = s.bad = s.cut = 0; s.deadline = 0; s.skew = None")
r("left = int(r.headers.get('x-ratelimit-remaining') or 600); s.ok += 1","left = int(r.headers.get('x-ratelimit-remaining') or 600); s.ok += 1\n                    if r.headers.get('Date'): k_ = round(calendar.timegm(time.strptime(r.headers['Date'][5:25], '%d %b %Y %H:%M:%S')) - now(), 1); s.skew = k_ if s.skew is None or abs(k_) < abs(s.skew) else s.skew      # smallest gap to the exchange's clock; slow answers only widen it")
r("            if not c: return o\n        return o","            if not c: return o\n        s.cut += 1; return o                         # more pages than allowed: the oldest rows are missing, the caller must say so")
r("'trades', most=30); o = []","'trades', most=100); o = []")
# --- log: verify everything, link covers the whole line, survive a torn last line
r("""            s.links = [json.loads(x) for x in open(s.c) if x.strip()]
            for i, x in enumerate(s.links): assert x['prev'] == (s.links[i - 1]['link'] if i else '0' * 64), 'chain broken'""",
"""            raw = [x for x in open(s.c).read().split('\\n') if x.strip()]
            try: json.loads(raw[-1]) if raw else None
            except ValueError:                                            # torn last line: keep it aside, go on from the line before
                open(s.c + '.torn', 'a').write(raw.pop() + '\\n'); open(s.c + '.tmp', 'w').write(''.join(x + '\\n' for x in raw)); os.replace(s.c + '.tmp', s.c)
            s.links = [json.loads(x) for x in raw]
            for i, x in enumerate(s.links):
                if x['prev'] != (s.links[i - 1]['link'] if i else '0' * 64) or x['link'] != s.digest(x): raise RuntimeError(f'chain broken at line {i + 1}')
                if hashlib.sha256(open(os.path.join(d, x['file']), 'rb').read()).hexdigest() != x['sha256']: raise RuntimeError('file changed: ' + x['file'])
    @staticmethod
    def digest(x): return hashlib.sha256(json.dumps({k: v for k, v in x.items() if k != 'link'}, sort_keys=True).encode()).hexdigest()""")
r("""        x = dict(file=rel, sha256=h, prev=prev, link=hashlib.sha256((prev + h).encode()).hexdigest(), written=iso(now()), rows=len(rows), **info)
""","""        x = dict(file=rel, sha256=h, prev=prev, written=iso(now()), rows=len(rows), **info); x['link'] = s.digest(x)
""")
# --- prices: cached contracts first after a four hour gap, the rest in an order that turns each run
r("todo.sort(key=lambda x: (K - x[1] > 7200, hashlib.sha256(x[0].encode()).digest()))","todo.sort(key=lambda x: (x[0] not in px, K - x[1] > 8 * 3600, hashlib.sha256(f'{K // 3600}{x[0]}'.encode()).digest()))")
r("x = o[2][-1][1] - o[3] if o[3] is not None else 0;","x = o[2][-1][1] - o[3] if o[3] is not None and o[2][-1][0] > K - 3600 else 0;")
# --- score one hour: slot, truncated tapes marked
r("def score_n(rows, S, T, st):","def score_n(rows, S, T, st, slot=0):")
r("        tr = [x for x in trades(t, S - 60, min(T, E + 3600)) if x[0] >= S + 1]","        z = net.cut; tr = [x for x in trades(t, S - 60, min(T, E + 3600)) if x[0] >= S + 1]; z = net.cut - z")
r("o = dict(k='N', t=t, S=int(S), b=r['b']","o = dict(k='N', j=slot, t=t, S=int(S), b=r['b']")
r("        if thru:\n","        if z: o['cut'] = 1\n        if thru:\n")
# --- settle: nothing may be lost when time runs out; old results; give up in words
i=s.index("def settle(st):");j=s.index("def reread(st):")
s=s[:i]+'''def settle(st):
    """results of contracts in which we hold a paper fill. A row leaves st['open'] only together with its S line."""
    out = []; o = sorted(((v[1], k) for k, v in st['open'].items() if now() - v[1] > 3 * 3600)); ts = sorted({k.split('|')[1] for _, k in o[:3000]}); by = {}
    for k in st['open']: by.setdefault(k.split('|')[1], []).append(k)
    for i in range(0, len(ts), 100):
        g = ts[i:i + 100]
        try:
            D = {m['ticker']: m for m in net.get('/markets?limit=1000&tickers=' + ','.join(g)).get('markets') or []}
            old = [t for t in g if t not in D]                             # results older than the public cutoff move to /historical
            if old: D.update({m['ticker']: m for m in net.get('/historical/markets?limit=1000&tickers=' + ','.join(old)).get('markets') or []})
        except TimeoutError: break
        for k in [k for t in g for k in by[t]]:
            m = D.get(k.split('|')[1]); st['open'][k][1] = int(now())
            if m and m.get('status') in ('finalized', 'settled') and (m.get('result') or m.get('settlement_value_dollars') not in (None, '')):
                fee = CAT.get(series(m['ticker']), [None] * 3)
                out.append(dict(k='S', id=k, res=m.get('result'), val=m.get('settlement_value_dollars'), close=m.get('close_time'), fee=fee[1:])); del st['open'][k]
    return out


'''+s[j:]
r("        try: D = {q[1]: q for q in trades(t, t0 - 1, t0 + 7200)}\n        except TimeoutError: keep.append(x); continue\n",
"""        z = net.cut
        try: D = {q[1]: q for q in trades(t, t0 - 1, t0 + 3700)}
        except TimeoutError: keep.append(x); continue
        if net.cut > z: out.append(dict(k='C', id=k, day=(1, 7)[stage], seen=0, cut=1)); continue        # tape longer than we read: says nothing about removal
""")
# --- rebuild of the open items when the cache is missing or older than the log
r("def save(d, st):\n",'''def rebuild(log, st):
    """open fills, trade numbers to read again and R3 bids from the log itself; prices are only a cache and may start cold"""
    op = {}; re_ = {}; r3 = {}; ds = {}; dn = {}
    for x in log.links:
        if x['kind'] not in ('bids', 'score'): continue
        for r in log.read(x['file']):
            k = r['k']
            if k in ('Ry', 'Rn') and 't0' not in r and not x['void']: s = calendar.timegm(time.strptime(x['window'], '%Y-%m-%dT%H:%M:%SZ')); r3.setdefault(r['t'], dict(s=s, u=s, v=-1, n=0, y=0))
            elif k == 'N' and 't0' in r: i = f"N|{r['t']}|{r['S']}"; op[i] = [r['t0'], 0]; re_[i] = [i, r['t'], r['t0'], 0, r['ids']]
            elif k in ('Rn', 'Ry'):
                i = f"{k}|{r['t']}|{r['S']}"; op[i] = [r['t0'], 0]
                if r['first']: re_[i] = [i, r['t'], r['t0'], 0, r['ids']]
                if r['t'] in r3: q = r3[r['t']]; q[k[1]] = r2(q[k[1]] + r['v'])
            elif k == 'S': op.pop(r['id'], None)
            elif k == 'C':
                if r['day'] == 7 or r.get('cut'): re_.pop(r['id'], None)
                elif r['id'] in re_: re_[r['id']][3] = 1
            elif k == 'U': ds.update({t: u for t, u in r['u'].items()})
            elif k == 'X':
                for t in r['t']: r3.pop(t, None); dn[t] = 1
    for t, u in ds.items():
        if t in r3: r3[t]['u'] = u
    T = max([calendar.timegm(time.strptime(x['r3_to'], '%Y-%m-%dT%H:%M:%SZ')) for x in log.links if x.get('r3_to')] or [0])
    for t, q in r3.items():
        if t not in ds and T: q['u'] = max(q['u'], T)
    st.update(open=op, re=list(re_.values()), r3=r3, r3done=dn); return st


def save(d, st):
''')
r("f = os.path.join(d, 'state.json.gz'); b = gzip","f = os.path.join(d, 'state.json.gz'); b = gzip")
# R3 update reports what it could not read, and what ended, so that the log alone is enough
r("    return out, dict(checked=done, waiting=len(chk) - done, ended=len(gone), live=len(L))",
"""    if gone: out.append(dict(k='X', t=gone))
    late = {t: L[t]['u'] for t, _ in chk if t in L and L[t]['u'] < T}
    if late: out.append(dict(k='U', u=late))
    return out, dict(checked=done, waiting=len(chk) - done, ended=len(gone), live=len(L), to=iso(T))""")
# --- main
r("net.deadline = min(S - 75, L0 + A.budget * .6)","net.deadline = min(S - 75, L0 + A.budget * .7)")
r("if os.path.exists(f) else dict(px={}, r3={}, open={}, re=[]); net.deadline = L0 + A.budget",
"""if os.path.exists(f) else dict(px={}, r3={}, open={}, re=[]); net.deadline = L0 + A.budget; info = {}
        if log.links and st.get('n') != log.links[-1]['link']: rebuild(log, st); info['rebuilt'] = 1; print('cache did not match the log: open items rebuilt from the log')""")
r("have = {x['window'] for x in log.links if x['kind'] == 'bids'}; info = {}","have = {x['window'] for x in log.links if x['kind'] == 'bids'}")
r("        if iso(S) not in have:\n","        if iso(S) not in have and iso(S) < P['bids_until']:\n")
r("late = now() >= S - 20\n","late = now() >= S - 20; mid = net.cut\n")
r("void=late, priced=act,","void=late, skew=net.skew, slots=P['slots'], priced=act,")
r("""            live = {r['t'] for x in log.links[-6:] if x['kind'] == 'bids' for r in log.read(x['file'])[1:] if r['k'] == 'N'}
            miss = [dict(k='J', t=t, at=c, pre=p, hi=h) for t, c, p, h in J if t not in live and st.get('last_run', L0) < c]        # jumps of 40 cents where no bid of ours stood
""","""            had = {}                                                       # hours in which a bid of ours stood, by contract
            for x in [x for x in log.links if x['kind'] == 'bids'][-4:]:
                w = calendar.timegm(time.strptime(x['window'], '%Y-%m-%dT%H:%M:%SZ'))
                for r in log.read(x['file'])[1:]:
                    if r['k'] == 'N': had.setdefault(r['t'], []).append((w, w + 3600 * P['slots']))
            miss = [dict(k='J', t=t, at=c, pre=p, hi=h) for t, c, p, h in J if st.get('last_run', L0) < c and not any(a < c <= b for a, b in had.get(t, []))]        # jumps of 40 cents where no bid of ours stood
""")
i=s.index("        out = []; done = {w for x in log.links");j=s.index("        r, info['r3'] = r3_update(")
s=s[:i]+'''        out = []; done = {w for x in log.links if x['kind'] == 'score' for w in x['windows']}; W = []; BL = [x for x in log.links if x['kind'] == 'bids']; ep = lambda w: calendar.timegm(time.strptime(w, '%Y-%m-%dT%H:%M:%SZ')); cut = False
        for i, x in enumerate(BL):
            s0 = ep(x['window']); nxt = ep(BL[i + 1]['window']) if i + 1 < len(BL) else 9e18; rows = None
            for j in range(x.get('slots', 1)):
                s = s0 + 3600 * j; name = x['window'] if j == 0 else f"{x['window']}+{j}"
                if name in done or cut: continue
                if s >= nxt or ep(x['written']) >= s - 20 or abs(x.get('skew') or 0) > 5: W.append(name); continue        # a newer list stands there, or this one was written too late for that hour
                if s + 3600 > now() - 60: break
                if rows is None: rows = [r for r in log.read(x['file'])[1:] if r['k'] == 'N']
                use = [r for r in rows if s + 3600 <= nameday(r['t']) + P['last_h'] * 3600]
                keep = (dict(st['open']), list(st['re']))
                try: r, vol = score_n(use, s, now() - 30, st, j)
                except TimeoutError: st['open'], st['re'] = keep; cut = True; break
                out += r + [dict(k='W', window=x['window'], j=j, bids=len(use), volume=round(vol), lag_h=round((now() - s - 3600) / 3600, 1))]; W.append(name)
'''+s[j:]
r("window=iso(S), void=late, bids=len(B))\n            if not late:","window=iso(S), void=late, skew=net.skew, slots=P['slots'], bids=len(B)); st['n'] = log.links[-1]['link']\n            if not late:")
r("kind='score', windows=W); save(D, st)","kind='score', windows=W, r3_to=info['r3']['to']); st['n'] = log.links[-1]['link']; save(D, st)")
r("net=[net.ok, net.slow, net.bad], seconds=","net=[net.ok, net.slow, net.bad, net.cut], seconds=")
r("log.write(f\"{iso(S)[:13]}.poll\", [dict(k='head', window=iso(S), sweeps=n)] + q, kind='poll', window=iso(S))","log.write(f\"{iso(S)[:13]}.poll\", [dict(k='head', window=iso(S), sweeps=n)] + q, kind='poll', window=iso(S)); st['n'] = log.links[-1]['link']; save(D, st)")
r("late = now() >= S - 20; mid = net.cut\n","late = now() >= S - 20 or abs(net.skew or 0) > 5             # too late, or the clock of this machine is wrong\n")
r("usage: record.py [--dir DIR]","usage: record_fixed.py [--dir DIR]")
# a run whose list of contracts fails still scores, settles and reads again
r("        M, n = listing(st); info.update(listed=n, panel=len(M), t_list=round(now() - L0)); B = []\n","        net.deadline = L0 + A.budget * .5; M = {}; B = []\n        try: M, n = listing(st); info.update(listed=n, panel=len(M), t_list=round(now() - L0))\n        except (TimeoutError, RuntimeError, OSError): M = {}; info['no_list'] = 1\n")
r("if iso(S) not in have and iso(S) < P['bids_until']:","if M and iso(S) not in have and iso(S) < P['bids_until']:")
r("        r, info['r3'] = r3_update(st, M, S, now() - 30); out += r; info['t_score']","        r, info['r3'] = r3_update(st, M, S, now() - 30) if M else ([], dict(to=max([x.get('r3_to', '') for x in log.links] or [''])))\n        out += r; info['t_score']")
# sample: every event outside sport, an eighth of sport (deep books today; sport gave 14% of the old dollars)
r("P = dict(panel_n=16, panel_r3=2, mod=64,      # events kept: hash below panel_n (rule N), below panel_r3 (rule R3), of 64","P = dict(panel_n=64, panel_sport=8, panel_r3=2, mod=64,      # events kept: hash below panel_n (rule N; panel_sport for sport), below panel_r3 (rule R3), of 64")
r("        M[m['ticker']] = dict(e=e, b=b, c=c,","        pn = b < (P['panel_sport'] if c == 'Sports' else P['panel_n'])\n        if not pn and b >= P['panel_r3']: continue\n        M[m['ticker']] = dict(e=e, b=b, c=c, pn=pn,")
r("if m['b'] >= P['panel_n'] or m['v24'] <= 0: continue","if not m['pn'] or m['v24'] <= 0: continue")
open('record_fixed.py','w').write(s);compile(s,'record_fixed.py','exec')
