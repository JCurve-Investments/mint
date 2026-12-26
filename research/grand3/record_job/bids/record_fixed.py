#!/usr/bin/env python3
"""Paper record of two bid rules on Kalshi (rule N and rule R3), run every four hours. Public GET calls only: no login, no order can be sent.
Reviewed copy (review/bids): one list of rule N bids is written before the next full hour and stands for up to SLOTS hours; slot 0 is rule N as registered, slots 1 to 3 the line "held".
Rules, fields and verdicts: ../FORWARD_DESIGN.md. Standard library only.
usage: record_fixed.py [--dir DIR] [--poll MINUTES] [--budget SECONDS]
One run: (1) list open contracts, bring prices up to now; (2) write the bids for the next full hour with the book ahead of them, BEFORE that hour;
(3) score every finished hour not yet scored; (4) settle old fills; (5) read old trade numbers again after 1 and 7 days.
Every file is written once and never changed; chain.jsonl links them by SHA-256. state.json.gz is a cache of prices and open items."""
import argparse, calendar, gzip, hashlib, json, os, re, sys, time, urllib.error, urllib.request
VERSION = 2
BASE = 'https://api.elections.kalshi.com/trade-api/v2'
P = dict(panel_n=64, panel_sport=8, panel_r3=2, mod=64,      # events kept: hash below panel_n (rule N; panel_sport for sport), below panel_r3 (rule R3), of 64
         dist=40, orders=5, look_h=24, last_h=18, r3_level=2, share=.5, cap=100, lead_min=6, slots=4,
         out_cat=['Financials', 'Crypto', 'Commodities', 'Exotics'], bids_until='2027-04-18', stop_after='2027-05-10')   # 16 weeks of bids, then three weeks to settle and read again
MON = 'JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC'.split()
RX = re.compile(r'-(2\d)(' + '|'.join(MON) + r')(\d\d)')
iso = lambda t: time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(t))
now = time.time


class Net:
    """polite client: keeps under the public limit, waits when told to, gives up at a deadline"""
    def __init__(s): s.ok = s.slow = s.bad = s.cut = 0; s.deadline = 0; s.skew = None
    def get(s, u, must=False):
        for k in range(60):
            if not must and now() > s.deadline: raise TimeoutError
            try:
                q = urllib.request.Request(BASE + u, headers={'Accept-Encoding': 'gzip', 'User-Agent': 'python-urllib'})
                with urllib.request.urlopen(q, timeout=45) as r:
                    b = r.read(); b = gzip.decompress(b) if r.headers.get('Content-Encoding') == 'gzip' else b
                    left = int(r.headers.get('x-ratelimit-remaining') or 600); s.ok += 1
                    if r.headers.get('Date'): k_ = round(calendar.timegm(time.strptime(r.headers['Date'][5:25], '%d %b %Y %H:%M:%S')) - now(), 1); s.skew = k_ if s.skew is None or abs(k_) < abs(s.skew) else s.skew      # smallest gap to the exchange's clock; slow answers only widen it
                if left < 60: time.sleep(.3)
                return json.loads(b)
            except urllib.error.HTTPError as e:
                if e.code == 429: s.slow += 1; time.sleep(min(3, .5 + .15 * k)); continue
                if e.code == 404: return {}
                s.bad += 1
                if s.bad > 40: raise
                time.sleep(1 + k)
            except (OSError, ValueError, EOFError):
                s.bad += 1
                if s.bad > 40: raise
                time.sleep(1 + k)
        raise TimeoutError
    def pages(s, u, key, must=False, most=400):
        c = ''; o = []
        for _ in range(most):
            d = s.get(u + (f'&cursor={c}' if c else ''), must); o += d.get(key) or []; c = d.get('cursor')
            if not c: return o
        s.cut += 1; return o                         # more pages than allowed: the oldest rows are missing, the caller must say so


net = Net(); CAT = {}                                # series -> class, fee type, fee multiple; read anew each run
cents = lambda x: round(100 * float(x), 2) if x not in (None, '') else None
series = lambda t: t.split('-')[0]
def bucket(event): return int(hashlib.sha256(event.encode()).hexdigest()[:8], 16) % P['mod']
def nameday(t):
    m = RX.search(t)
    if not m: return None
    try: return calendar.timegm((2000 + int(m[1]), MON.index(m[2]) + 1, int(m[3]), 0, 0, 0))
    except ValueError: return None
def median(v): v = sorted(v); n = len(v); return v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2


class Log:
    """append-only: each file is written once; chain.jsonl holds sha256(previous link + file hash)"""
    def __init__(s, d):
        s.d = d; s.c = os.path.join(d, 'chain.jsonl'); os.makedirs(os.path.join(d, 'log'), exist_ok=True); s.links = []
        if os.path.exists(s.c):
            raw = [x for x in open(s.c).read().split('\n') if x.strip()]
            try: json.loads(raw[-1]) if raw else None
            except ValueError:                                            # torn last line: keep it aside, go on from the line before
                open(s.c + '.torn', 'a').write(raw.pop() + '\n'); open(s.c + '.tmp', 'w').write(''.join(x + '\n' for x in raw)); os.replace(s.c + '.tmp', s.c)
            s.links = [json.loads(x) for x in raw]
            for i, x in enumerate(s.links):
                if x['prev'] != (s.links[i - 1]['link'] if i else '0' * 64) or x['link'] != s.digest(x): raise RuntimeError(f'chain broken at line {i + 1}')
                if hashlib.sha256(open(os.path.join(d, x['file']), 'rb').read()).hexdigest() != x['sha256']: raise RuntimeError('file changed: ' + x['file'])
    @staticmethod
    def digest(x): return hashlib.sha256(json.dumps({k: v for k, v in x.items() if k != 'link'}, sort_keys=True).encode()).hexdigest()
    def write(s, name, rows, **info):
        rel = f'log/{name}.jsonl.gz'; f = os.path.join(s.d, rel); b = gzip.compress('\n'.join(json.dumps(r, separators=(',', ':')) for r in rows).encode(), 9, mtime=0)
        if any(x['file'] == rel for x in s.links): raise RuntimeError('already written ' + rel)
        open(f + '.tmp', 'wb').write(b); os.replace(f + '.tmp', f)
        prev = s.links[-1]['link'] if s.links else '0' * 64; h = hashlib.sha256(b).hexdigest()
        x = dict(file=rel, sha256=h, prev=prev, written=iso(now()), rows=len(rows), **info); x['link'] = s.digest(x)
        with open(s.c, 'a') as g: g.write(json.dumps(x) + '\n'); g.flush(); os.fsync(g.fileno())
        s.links.append(x); return x
    def read(s, rel): return [json.loads(x) for x in gzip.open(os.path.join(s.d, rel), 'rt')]


def pack(items, most=9000, width=100):
    """items (ticker, first second, last second) -> groups that fit one candle call"""
    items = sorted(items, key=lambda x: -x[1]); g = []; a = None
    for t, x, y in items:
        a2 = min(a, x) if g else x
        if g and (len(g) >= width or (len(g) + 1) * ((y - a2) / 60 + 2) > most): yield g, a; g = []; a2 = x
        g.append(t); a = a2
    if g: yield g, a
def candles(items, end):
    """one-minute bars: ticker -> [(end of minute, close, high, low, volume)] of minutes with trades"""
    out = {}
    for g, a in pack([(t, x, end) for t, x in items]):
        d = net.get(f"/markets/candlesticks?market_tickers={','.join(g)}&start_ts={int(a)}&end_ts={int(end)}&period_interval=1")
        for m in d.get('markets') or []:
            out[m['market_ticker']] = [(c['end_period_ts'], cents(c['price']['close_dollars']), cents(c['price']['high_dollars']), cents(c['price']['low_dollars']), float(c['volume_fp']))
                                       for c in m['candlesticks'] if c['price'].get('close_dollars') and float(c['volume_fp'] or 0) > 0]
        for t in g: out.setdefault(t, [])
    return out
def books(ts):
    """ticker -> (YES bids, NO bids) as {price in cents: contracts}"""
    out = {}
    for i in range(0, len(ts), 100):
        d = net.get('/markets/orderbooks?' + '&'.join('tickers=' + t for t in ts[i:i + 100]))
        for x in d.get('orderbooks') or []:
            b = x.get('orderbook_fp') or {}; out[x['ticker']] = tuple({cents(p): float(n) for p, n in b.get(k) or []} for k in ('yes_dollars', 'no_dollars'))
    return out
def trades(t, a, b):
    """order-book trades of one contract, oldest first: (time, id, YES price, size, taker bought YES)"""
    r = net.pages(f'/markets/trades?limit=1000&ticker={t}&min_ts={int(a)}&max_ts={int(b)}', 'trades', most=100); o = []
    for q in r:
        if q.get('is_block_trade'): continue
        s = q['created_time']; f = re.search(r'\.(\d+)', s); x = calendar.timegm(time.strptime(s[:19], '%Y-%m-%dT%H:%M:%S')) + (float('0.' + f[1]) if f else 0)
        o.append((x, q['trade_id'], cents(q['yes_price_dollars']), float(q['count_fp']), (q.get('taker_outcome_side') or q.get('taker_side')) == 'yes'))
    return sorted(o[::-1], key=lambda z: z[0])
r2 = lambda x: None if x is None else round(x, 2)


def listing(st):
    """open contracts of the panel, without combos and the classes left out"""
    CAT.update({s['ticker']: [s.get('category'), s.get('fee_type'), s.get('fee_multiplier')] for s in net.get('/series').get('series') or []})
    if len(CAT) < 1000: raise RuntimeError('list of series missing')
    M = {}; n = 0
    for m in net.pages('/markets?limit=1000&status=open&mve_filter=exclude', 'markets'):
        n += 1; e = m['event_ticker']; b = bucket(e)
        if b >= max(P['panel_n'], P['panel_r3']) or m['ticker'].startswith('KXMVE'): continue
        c = (CAT.get(series(m['ticker'])) or ['Unknown'])[0]
        if c in P['out_cat']: continue
        pn = b < (P['panel_sport'] if c == 'Sports' else P['panel_n'])
        if not pn and b >= P['panel_r3']: continue
        M[m['ticker']] = dict(e=e, b=b, c=c, pn=pn, v=float(m.get('volume_fp') or 0), v24=float(m.get('volume_24h_fp') or 0), close=m['close_time'], open=calendar.timegm(time.strptime(m['open_time'][:19], '%Y-%m-%dT%H:%M:%S')))
    return M, n


def prices(st, M, K):
    """bring the last five traded minutes of every dated panel contract up to K; returns contracts not brought up in time and jumps seen"""
    px = st['px']; todo = []; jumps = []
    for t, m in M.items():
        if not m['pn'] or m['v24'] <= 0: continue
        d = nameday(t)
        if d is None or d + P['last_h'] * 3600 < K: continue
        o = px.get(t)
        if o is None: todo.append((t, max(m['open'], K - 86400)))
        elif abs(o[1] - m['v']) > 1e-6: todo.append((t, max(o[0] - 60, K - 86400)))
    todo.sort(key=lambda x: (x[0] not in px, K - x[1] > 8 * 3600, hashlib.sha256(f'{K // 3600}{x[0]}'.encode()).digest())); left = {t for t, _ in todo}
    for i in range(0, len(todo), 500):
        try: C = candles(todo[i:i + 500], K)
        except TimeoutError: break
        for t, b in C.items():
            o = px.get(t) or [0, 0, []]; h = [x for x in o[2] if not b or x[0] < b[0][0]]
            for c in b:
                if h and c[2] - h[-1][1] >= P['dist']: jumps.append((t, c[0], h[-1][1], c[2]))
                h.append([c[0], c[1]])
            keep = [x for x in h if x[0] > K - 86400] or h[-1:]
            old = [x for x in keep if x[0] <= K - 3600][-1:]                       # price an hour ago, for the sibling guard
            five = keep[-P['orders']:]; px[t] = [int(K), M[t]['v'], five, old[0][1] if old else (five[0][1] if five else None)]; left.discard(t)
    for t in list(px):
        if t not in M: del px[t]
    return left, jumps


def bids_n(st, M, S, K, skip):
    """rule N: a NO bid 40 cents under the lower of (100 - median of the last five traded minutes, 100 - last price)"""
    px = st['px']; mv = {}; B = []; act = 0
    for t, o in px.items():
        if o[2] and t in M and t not in skip and o[2][-1][0] > K - 86400:
            x = o[2][-1][1] - o[3] if o[3] is not None and o[2][-1][0] > K - 3600 else 0; mv.setdefault(M[t]['e'], []).append((abs(x), t))
    for t, o in px.items():
        if t in skip or t not in M or not o[2] or o[2][-1][0] <= K - P['look_h'] * 3600: continue
        d = nameday(t)
        if S + 3600 > d + P['last_h'] * 3600 or M[t]['close'] <= iso(S): continue
        act += 1; last = o[2][-1][1]; fair = min(100 - median([x[1] for x in o[2]]), 100 - last); b = int(fair - P['dist'] + 1e-9)
        if b < 1: continue
        sib = [x for x, u in mv[M[t]['e']] if u != t]
        B.append(dict(k='N', t=t, b=b, f=r2(fair), l=last, a=int((K - o[2][-1][0]) / 60), sm=r2(max(sib)) if sib else None, ns=len(sib), v=round(M[t]['v24']), c=M[t]['c'][:4]))
    return B, act


def see(B, bk):
    """add the book: best prices, contracts bid better than ours (qb) and at our price (qe)"""
    for r in B:
        y, n = bk.get(r['t'], (None, None))
        if y is None: r['nb'] = 1; continue
        own, oth = (n, y) if r['k'] == 'N' or r['k'] == 'Rn' else (y, n)
        r['yb'] = max(y) if y else 0; r['ya'] = r2(100 - max(n)) if n else 100
        r['qb'] = round(sum(q for p, q in own.items() if p > r['b'])); r['qe'] = round(own.get(float(r['b']), 0))
    return B


def score_n(rows, S, T, st, slot=0):
    """what the tape says about one finished hour. Strict: only buyers who paid through our price count."""
    E = S + 3600; out = []; vol = 0
    C = candles([(r['t'], S - 60) for r in rows], E); R = {r['t']: r for r in rows}
    for t, b in C.items():
        r = R[t]; lim = 100 - r['b']; vol += sum(c[4] for c in b if c[0] > S)
        if not any(c[2] >= lim for c in b if c[0] > S): continue
        z = net.cut; tr = [x for x in trades(t, S - 60, min(T, E + 3600)) if x[0] >= S + 1]; z = net.cut - z
        thru = [x for x in tr if x[4] and x[2] > lim + 1e-9 and x[0] < E]; at = sum(x[3] for x in tr if x[4] and abs(x[2] - lim) < 1e-9 and x[0] < E and (not thru or x[0] < thru[0][0]))
        o = dict(k='N', j=slot, t=t, S=int(S), b=r['b'], f=r['f'], at=r2(at), qe=r.get('qe'), touch=r2(min(P['cap'], max(0, at - r['qe']))) if r.get('qe') is not None else None)
        if z: o['cut'] = 1
        if thru:
            t0 = thru[0][0]; v1 = sum(x[3] for x in thru if x[0] < t0 + 60); vh = sum(x[3] for x in thru); pre = [x for x in tr if x[0] < t0 - 1]
            aft = lambda s: next((x[2] for x in tr[::-1] if x[0] <= t0 + s), None)
            o.update(t0=round(t0, 3), px=thru[0][2], hi=max(x[2] for x in thru), v1=r2(v1), vh=r2(vh), vs=r2(sum(x[3] for x in thru if x[0] < t0 + 1)), v5=r2(sum(x[3] for x in thru if x[0] < t0 + 5)), np=len(thru), pre=pre[-1][2] if pre else r['l'],
                     m1=aft(60), m5=aft(300), m60=aft(3600), seen60=round(min(T, E + 3600) - t0),
                     fill=r2(min(P['cap'], P['share'] * vh)), fill1=r2(min(P['cap'], P['share'] * v1)), full=r2(min(P['cap'], vh)), ids=[[x[1], x[2], x[3]] for x in thru[:12]])
            st['open'][f"N|{t}|{int(S)}"] = [round(t0, 3), 0]; st['re'].append([f"N|{t}|{int(S)}", t, round(t0, 3), 0, o['ids']])
        out.append(o)
    return out, vol


def r3_update(st, M, S, T):
    """rule R3: 2 cent bids on both sides, from the first run that sees a contract traded, until filled or closed. Strict: only prints over 98."""
    L = st['r3']; out = []; chk = []; T = int(T // 60 * 60)
    for t, o in L.items():
        if o['u'] < T and (t not in M or abs(M[t]['v'] - o['v']) > 1e-6): chk.append((t, max(o['u'], T - 7 * 86400)))
    done = 0
    for i in range(0, len(chk), 300):
        try: C = candles(chk[i:i + 300], T)
        except TimeoutError: break
        for t, b in C.items():
            o = L[t]; b = [c for c in b if c[0] > o['u']]; lv = 100 - P['r3_level']; ny = [c for c in b if c[2] > lv]; nn = [c for c in b if c[3] < 100 - lv]
            want = [c[0] for s, q in (('n', ny), ('y', nn)) if o[s] < 2 * P['cap'] for c in q]
            if want:
                try: tr = [x for x in trades(t, min(want) - 60, T - 1e-3) if x[0] >= o['u']]
                except TimeoutError: continue
                for s in ('n', 'y'):
                    h = [x for x in tr if x[4] == (s == 'n') and (x[2] if s == 'n' else 100 - x[2]) > lv + 1e-9]
                    if not h or o[s] >= 2 * P['cap']: continue
                    first = o[s] == 0; t0 = h[0][0]; v = sum(x[3] for x in h); a = o[s]; o[s] = r2(a + v); f = lambda z: min(P['cap'], P['share'] * z); pre = [x for x in tr if x[0] < t0 - 1]
                    prev = [c for c in b if c[0] <= t0]; aft = next((x[2] for x in tr[::-1] if x[0] <= t0 + 60), None)
                    r = dict(k='R' + s, t=t, S=o['s'], b=P['r3_level'], t0=round(t0, 3), first=first, vs=r2(sum(x[3] for x in h if x[0] < t0 + 1)), v1=r2(sum(x[3] for x in h if x[0] < t0 + 60)), v=r2(v), fill=r2(f(o[s]) - f(a)), pre=pre[-1][2] if pre else (prev[-1][1] if prev else None), m1=aft, np=len(h), ids=[[x[1], x[2], x[3]] for x in h[:12]])
                    out.append(r); st['open'][f"R{s}|{t}|{o['s']}"] = [round(t0, 3), 0]
                    if first: st['re'].append([f"R{s}|{t}|{o['s']}", t, round(t0, 3), 0, r['ids']])
            o['u'] = T; o['v'] = M[t]['v'] if t in M else o['v']; done += 1
    gone = [t for t, o in L.items() if t not in M and o['u'] >= T or o['n'] >= 2 * P['cap'] and o['y'] >= 2 * P['cap']]
    for t in gone:
        if t in M: st.setdefault('r3done', {})[t] = 1
        del L[t]
    st['r3done'] = {t: 1 for t in st.get('r3done', {}) if t in M}
    if gone: out.append(dict(k='X', t=gone))
    late = {t: L[t]['u'] for t, _ in chk if t in L and L[t]['u'] < T}
    if late: out.append(dict(k='U', u=late))
    return out, dict(checked=done, waiting=len(chk) - done, ended=len(gone), live=len(L), to=iso(T))


def settle(st):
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


def reread(st):
    """same trade numbers after 1 and 7 days: gone, or changed in price or size?"""
    out = []; keep = []
    for x in st['re']:
        k, t, t0, stage, ids = x
        if now() - t0 < (86400, 7 * 86400)[stage]: keep.append(x); continue
        z = net.cut
        try: D = {q[1]: q for q in trades(t, t0 - 1, t0 + 3700)}
        except TimeoutError: keep.append(x); continue
        if net.cut > z: out.append(dict(k='C', id=k, day=(1, 7)[stage], seen=0, cut=1)); continue        # tape longer than we read: says nothing about removal
        out.append(dict(k='C', id=k, day=(1, 7)[stage], seen=len(ids), gone=[i[0] for i in ids if i[0] not in D], changed=[[i, D[i[0]][2:4]] for i in ids if i[0] in D and (abs(D[i[0]][2] - i[1]) > 1e-9 or abs(D[i[0]][3] - i[2]) > 1e-9)], late=round((now() - t0) / 86400, 1)))
        if stage == 0: keep.append([k, t, t0, 1, ids])
    st['re'] = keep; return out


def poll(B, S, minutes):
    """optional: the books of the rule N bids once a minute. Adds the queue at the start of the hour and how long a book stays empty up to our price."""
    out = []; end = min(S + 3600, now() + 60 * minutes); T = [r['t'] for r in B]; R = {r['t']: r for r in B}; first = True; hot = {}; sweeps = 0
    while now() < S: time.sleep(max(0, min(5, S - now())))
    while now() < end:
        a = now(); net.deadline = a + 50
        try: bk = books(T)
        except TimeoutError: continue
        sweeps += 1
        for t, (y, n) in bk.items():
            r = R[t]; bn = max(n) if n else 0; by = max(y) if y else 0
            if first and (round(n.get(float(r['b']), 0)) != r.get('qe') or bn != r2(100 - r.get('ya', 100))): out.append(dict(k='Q', t=t, at=int(a - S), nb=bn, yb=by, qb=round(sum(q for p, q in n.items() if p > r['b'])), qe=round(n.get(float(r['b']), 0))))
            h = bn <= r['b'] + 10
            if h and hot.get(t) != (bn, by) and len(out) < 20000: out.append(dict(k='H', t=t, at=int(a - S), nb=bn, yb=by, qb=round(sum(q for p, q in n.items() if p > r['b']))))
            elif not h and t in hot: out.append(dict(k='H', t=t, at=int(a - S), nb=bn, yb=by, back=1))
            if h: hot[t] = (bn, by)
            else: hot.pop(t, None)
        first = False; time.sleep(max(0, 60 - (now() - a)))
    return out, sweeps


def rebuild(log, st):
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
    f = os.path.join(d, 'state.json.gz'); b = gzip.compress(json.dumps(st, separators=(',', ':')).encode(), 9, mtime=0); open(f + '.tmp', 'wb').write(b); os.replace(f + '.tmp', f)
def main():
    a = argparse.ArgumentParser(); a.add_argument('--dir', default=os.path.dirname(os.path.abspath(__file__))); a.add_argument('--poll', type=float, default=0); a.add_argument('--budget', type=float, default=540); A = a.parse_args()
    L0 = now(); D = A.dir; os.makedirs(D, exist_ok=True)
    if os.path.exists(os.path.join(D, 'STOP')) or iso(L0) >= P['stop_after']: print('stopped by rule'); return
    lock = os.path.join(D, 'lock')
    if os.path.exists(lock) and L0 - os.path.getmtime(lock) < 4000: print('another run is active'); return
    open(lock, 'w').write(str(os.getpid()))
    try:
        log = Log(D); f = os.path.join(D, 'state.json.gz'); st = json.loads(gzip.open(f).read()) if os.path.exists(f) else dict(px={}, r3={}, open={}, re=[]); net.deadline = L0 + A.budget; info = {}
        if log.links and st.get('n') != log.links[-1]['link']: rebuild(log, st); info['rebuilt'] = 1; print('cache did not match the log: open items rebuilt from the log')
        S = (int(L0 + P['lead_min'] * 60) // 3600 + 1) * 3600; have = {x['window'] for x in log.links if x['kind'] == 'bids'}
        # ---- 1, 2: bids for the hour that starts at S
        net.deadline = L0 + A.budget * .5; M = {}; B = []
        try: M, n = listing(st); info.update(listed=n, panel=len(M), t_list=round(now() - L0))
        except (TimeoutError, RuntimeError, OSError): M = {}; info['no_list'] = 1
        if M and iso(S) not in have and iso(S) < P['bids_until']:
            net.deadline = min(S - 75, L0 + A.budget * .7); K = int(now()) // 60 * 60; skip, J = prices(st, M, K); info['t_px'] = round(now() - L0); B, act = bids_n(st, M, S, K, skip)
            fresh = [t for t, m in M.items() if m['b'] < P['panel_r3'] and m['v'] > 0 and t not in st['r3'] and not st.get('r3done', {}).get(t)]
            new = [dict(k=k, t=t, b=P['r3_level']) for t in fresh for k in ('Ry', 'Rn')]; net.deadline = S - 45
            try: bk = books(sorted({r['t'] for r in B} | set(fresh)))
            except TimeoutError: bk = {}
            see(B, bk); see(new, bk); late = now() >= S - 20 or abs(net.skew or 0) > 5             # too late, or the clock of this machine is wrong
            head = dict(k='head', v=VERSION, P=P, run=iso(L0), known_to=iso(K), window=iso(S), written=iso(now()), void=late, skew=net.skew, slots=P['slots'], priced=act, unpriced=len(skip), bids=len(B), cash=round(sum(r['b'] for r in B) * P['cap'] / 100), r3_new=len(fresh), r3_live=len(st['r3']), net=[net.ok, net.slow, net.bad])
            had = {}                                                       # hours in which a bid of ours stood, by contract
            for x in [x for x in log.links if x['kind'] == 'bids'][-4:]:
                w = calendar.timegm(time.strptime(x['window'], '%Y-%m-%dT%H:%M:%SZ'))
                for r in log.read(x['file'])[1:]:
                    if r['k'] == 'N': had.setdefault(r['t'], []).append((w, w + 3600 * P['slots']))
            miss = [dict(k='J', t=t, at=c, pre=p, hi=h) for t, c, p, h in J if st.get('last_run', L0) < c and not any(a < c <= b for a, b in had.get(t, []))]        # jumps of 40 cents where no bid of ours stood
            log.write(f"{iso(S)[:13]}.bids", [head] + B + new + miss, kind='bids', window=iso(S), void=late, skew=net.skew, slots=P['slots'], bids=len(B)); st['n'] = log.links[-1]['link']
            if not late:
                for t in fresh: st['r3'][t] = dict(s=int(S), u=int(S), v=M[t]['v'], n=0, y=0)
            info.update(bids=len(B), cash=head['cash'], unpriced=len(skip), r3_new=len(fresh), t_bids=round(now() - L0), void=late)
        st['last_run'] = int(L0); save(D, st); net.deadline = L0 + A.budget
        # ---- 3: score finished hours, oldest first
        out = []; done = {w for x in log.links if x['kind'] == 'score' for w in x['windows']}; W = []; BL = [x for x in log.links if x['kind'] == 'bids']; ep = lambda w: calendar.timegm(time.strptime(w, '%Y-%m-%dT%H:%M:%SZ')); cut = False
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
        r, info['r3'] = r3_update(st, M, S, now() - 30) if M else ([], dict(to=max([x.get('r3_to', '') for x in log.links] or [''])))
        out += r; info['t_score'] = round(now() - L0)
        # ---- 4, 5
        for g in (settle, reread):
            try: out += g(st)
            except TimeoutError: info['cut'] = g.__name__
        info.update(net=[net.ok, net.slow, net.bad, net.cut], seconds=round(now() - L0), open=len(st['open']), rereads=len(st['re']), fills=sum(1 for r in out if r.get('fill')), windows=W)
        log.write(f"{iso(L0)[:19].replace(':', '')}.score", [dict(k='head', run=iso(L0), **info)] + out, kind='score', windows=W, r3_to=info['r3']['to']); st['n'] = log.links[-1]['link']; save(D, st)
        if A.poll and B:
            q, n = poll(B, S, A.poll); log.write(f"{iso(S)[:13]}.poll", [dict(k='head', window=iso(S), sweeps=n)] + q, kind='poll', window=iso(S)); st['n'] = log.links[-1]['link']; save(D, st)
        print(json.dumps(info))
    finally: os.remove(lock)
if __name__ == '__main__': main()
