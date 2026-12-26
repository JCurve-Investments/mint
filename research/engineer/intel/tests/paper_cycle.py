"""One whole paper cycle set on the fake exchange that ships with MINT's own tests: normal, faulty, normal."""
import sys, tempfile, json, copy, socket
from datetime import timedelta
from pathlib import Path
LIVE = sys.argv[1]; sys.path.insert(0, LIVE)
def _no(*a, **k): raise RuntimeError("network blocked")
socket.socket.connect = _no; socket.create_connection = _no
from paper.tests.fake_kraken import FakeMarket, T0, make_event
from paper.engine import Engine; from paper.venue import KrakenFutures; from paper import store
cfg = json.load(open(LIVE+"/paper/config.json")); MIN = timedelta(minutes=1)
def run(kind):
    d = Path(tempfile.mkdtemp(dir="/tmp/eng_intel")); mk = FakeMarket(); ev = []; bad = [False]
    base = mk.get
    def get(url, **k):
        if bad[0] and kind == "frozen": 
            keep, mk.now = mk.now, bad[1]; r = base(url, **k); mk.now = keep; return r
        r = base(url, **k)
        if bad[0] and kind in ("x10", "zero"):
            f = 10 if kind == "x10" else 0
            if "orderbook" in url: r["orderBook"] = {s: [[p*f, q] for p, q in v] for s, v in r["orderBook"].items()}
            if "tickers" in url and kind == "zero": [t.update(bid=0, ask=0, markPrice=0) for t in r["tickers"]]
        return r
    out = []
    for i, (dt, b) in enumerate(((0, 0), (60, 0), (5, 1), (5, 0), (60, 0))):
        mk.advance(dt*60); now = mk.now; bad[:] = [bool(b), now-timedelta(hours=3)]
        if i == 1: ev.append(make_event("OLD", "Bitcoin", "up", now-MIN, mid=3., window=12, prob=.8))
        if i == 2: ev.append(make_event("NEW", "Gold", "up", now-MIN, mid=3., window=12, prob=.8))
        e = Engine(cfg, KrakenFutures(get=get), events_loader=lambda: copy.deepcopy(ev), state_path=d/"s.json", prev_path=d/"p.json", lock_path=d/"l.json", ledger=store.Ledger(d/"led"), runlog_path=d/"r.jsonl", sleep=lambda s: mk.advance(s), clock=lambda: mk.now)
        try: r = e.run(now)
        except Exception as x: out.append(f"cycle {i} {type(x).__name__}: {x}"); continue
        s = r["state"]["portfolios"]; out.append(f"cycle {i}{' BAD' if b else ''}: ride account {s['A']['equity']:,.0f} worst fall {100*s['A']['max_dd']:.1f}%, positions {sorted(s['A']['positions'])}; buy-and-hold {s['G']['equity']:,.0f} worst fall {100*s['G']['max_dd']:.1f}%; errors {len(r['health']['errors'])}")
    print(kind.upper(), *out, sep="\n  ")
for k in ("x10", "zero", "frozen"): run(k)
