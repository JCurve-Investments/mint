"""After opening the earlier code: gaps traced one change at a time, look-ahead variants, shock rows on their start days.
ledger.py stays as hashed; variants are text substitutions of it."""
import sys, json, types; sys.path.insert(0, '/home/user/mint/research/engineer/rebuild')
import ledger as L0
from ledger import *
SRC = open(L0.__file__).read()
def variant(*subs):
    s = SRC.replace('cache=True', 'cache=False')
    for a, b in subs: assert s.count(a) >= 1, a; s = s.replace(a, b)
    m = types.ModuleType('v'); m.__file__ = L0.__file__; exec(compile(s, 'variant', 'exec'), m.__dict__); return m
W = world(); base = {c: measure(W, simulate(W, c)) for c in CAND}; f = lambda m: '%6.2f %6.2f %6.2f' % (m['ret'], m['fall'], m['inside'])
def show(nm, M=L0, W_=None, cs=(1, 2, 5, 6)):
    W_ = W_ or W; print(f'{nm:52s}', ' | '.join(f'{c}: ' + f(M.measure(W_, M.simulate(W_, c))) for c in cs))
if __name__ == '__main__':
    show('blind')
    q = dict(W); same = pd.read_csv('/tmp/ext/dtb3.csv', parse_dates=['date'], index_col=0).DTB3.dropna(); q['rate'] = same.reindex(pd.date_range(same.index[0], W['days'][-1])).ffill().reindex(W['days']).values / 100; show('T-bill rate of the same day (theirs)', W_=q)
    mk = W['mark'].copy(); un = (W['crash'] != 0) & (mk == 0); mk[un] = mk.min(); q = dict(W, mark=mk); show('worst past mark on the unmarked crash days (theirs)', W_=q); print('   unmarked crash days since 2020:', int(un.sum()))
    y = pd.read_parquet('/tmp/e8/raw/tech1/yahoo.parquet', columns=['date', 'm', 'l', 'c']); y = y[y.m == 'GC=F'].set_index('date'); y = y[y.index < CUT]; gl = (y.l / y.c.shift(1) - 1).clip(-.12, 0)
    V = variant(("glowr=(W['glow'] / raw.shift(1)).clip(upper=1).reindex(days).fillna(1).values", "glowr=W['gcl']")); q = dict(W, gcl=1 + gl.reindex(W['days']).fillna(0).values); show('gold low of the future, not the fund (theirs)', V, q)
    q = dict(q, mark=mk); show('both (theirs)', V, q)
    show('money for crash dollars arrives at once (theirs)', variant(('korder = t + 24', 'B -= tk - K; K = tk')))
    V = variant(("max(rate[d] - .0025, 0.)", "(rate[d] - .0025)")); show('T-bill interest may go under zero', V)
    V = variant(("sig = (c.rolling(50)", "c = c * np.exp(.004 * np.arange(len(c)) / 365); sig = (c.rolling(50)")); show('gold signal from the price with the fee put back', V)
    show('Coinbase prices throughout', W_=world('coinbase'))
    print('--- look-ahead and timing')
    V = variant(("    w, vol, raw = btc_books(P, c in (4, 5, 6), bool(ev))", "    w, vol, raw = btc_books(P, c in (4, 5, 6), bool(ev)); w = np.r_[w[:LAG0], w[:-LAG0]]; vol = np.r_[vol[:LAG0], vol[:-LAG0]]"), ('if t % 6 == 0 or (redo', 'if t % 6 == 0 or w[t] != w[t - 1] or (redo'), ('if t % 6 == 0 and not dead', 'if (t % 6 == 0 or w[t] != w[t - 1]) and not dead'))
    for h in (1, 6): V.LAG0 = h; show(f'Bitcoin orders filled {h} h after the deciding price', V)
    V = variant(('if gs[j] != gs[j - 1] or abs(tg - G) > .02 * h * E:', 'now = gs[j] != gs[j - 1] or gwait == 1; gwait = 1. if abs(tg - G) > .02 * h * E else 0.\n                if now:'), ('order = -1; korder = -1;', 'gwait = 0.; order = -1; korder = -1;')); show('gold zone resets filled one session after the trigger', V, cs=(2, 5, 6))
    V = variant(("at = lambda s: s.set_axis(s.index + one)", "at = lambda s: s.set_axis(s.index + (one if s is not Gs else one))"), ("    return dict(gp=at(adj)", "    G = G.copy(); G['size'] = G['size'].shift(1).fillna(0); Gs = None\n    return dict(gp=at(adj)")); show('gold sizes filled one session later still', V, cs=(2, 5, 6))
    S = simulate(W, 5); i = W['t'].get_loc(pd.Timestamp('2020-01-01')); sh = S['pl'][i:, 0] / S['E'][i:]; print('lowest T-bill share cand 5: %.2f on %s' % (100 * sh.min(), W['t'][i + sh.argmin()]))
    # shocks on their 50 days, against the undisturbed account
