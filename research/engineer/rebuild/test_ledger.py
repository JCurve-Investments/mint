"""Property tests of the rebuilt ledger on made-up worlds (no market data needed). python -B -m pytest -q -p no:cacheprovider test_ledger.py"""
import os, sys, types; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd, pytest
from hypothesis import given, settings, strategies as st, HealthCheck
import ledger as L
SET = settings(max_examples=25, deadline=None, suppress_health_check=list(HealthCheck), derandomize=True); DAYS = 420; I0 = 24 * 40
COST = [6, 7, 8, 9, 10, 11, 12]
seeds = st.integers(0, 10**6); forms = st.sampled_from([(1., 0., 0, 0), (.9, .1, 1, 0), (1., .1, 1, 0), (1., .1, 1, 1)]); swing = st.floats(.2, 2.5)


def world(seed, vol=.7, flat=False):
    r = np.random.default_rng(seed); n = 24 * DAYS + 1; jump = (r.random(n) < 2e-4) * r.normal(0, .15, n)
    P = np.full(n, 100.) if flat else 100 * np.exp(np.cumsum(r.standard_t(4, n) * vol / np.sqrt(8760 * 2) + jump))
    d = pd.date_range('2019-01-01', periods=DAYS); s = d[d.dayofweek < 5]
    g = pd.Series(100. if flat else 100 * np.exp(np.cumsum(r.normal(2e-4, .01, len(s)))), s)
    return dict(P=P, g=g, days=pd.date_range('2019-01-01', periods=DAYS + 1), rate=np.zeros(DAYS + 1) if flat else r.uniform(0, .06, DAYS + 1),
                crash=np.zeros(DAYS + 1) if flat else (r.random(DAYS + 1) < .05) * r.normal(.0005, .001, DAYS + 1), fund=0. if flat else r.normal(.03, .2) / 8760)


def go(W, form, M=L, hit=-1, cut=0., fail=0, w=None, rec=False):
    h, k, two, ev = form; ww, vol, _ = L.btc_books(W['P'], bool(two), bool(ev)); ww = ww if w is None else w
    G = L.gold_book(W['g'], bool(ev)); q = dict(gold=W['g'], glow=W['g'], days=W['days']); g = L.gold_days(q, G, 0.); g = {a: np.nan_to_num(b, nan=0. if a != 'gp' else W['g'].iloc[0]) for a, b in g.items()}
    f = np.full(len(W['P']), W['fund']); i1 = len(W['P']) - 1
    if rec: return M.run_rec(W['P'], ww, vol, f, W['rate'], g['gp'], g['gs'], g['gvol'], g['gsess'], I0, i1, hit, fail, 1.)
    return M.run_v2(W['P'], ww, vol, f, W['rate'], g['gp'], g['gs'], g['gpend'], g['gsess'], W['crash'], I0, i1, h, k, hit, cut, fail, 0, .375, .24, .20, 1.)


@SET
@given(seeds, forms, swing, st.booleans())
def test_money_is_conserved_and_costs_never_pay(seed, form, vol, rec):
    pl, inc, con, fl = go(world(seed, vol), form, rec=rec); E = pl.sum(1)[I0:]
    assert np.abs(E - 1 - inc[I0:].sum(1)).max() < 1e-9 * max(1, E.max())
    assert (np.diff(inc[I0:, COST], axis=0) <= 1e-15).all()                       # a cost is never income
    assert ((pl[I0:, 0] < 0) == (fl[I0:, 0] > 0)).all()                           # T-bills under zero always raise the flag
    assert ((pl[I0:, 2] >= -1e-12) & (pl[I0:, 3] >= -1e-12) & (pl[I0:, 5] >= 0)).all()


@SET
@given(seeds, forms, st.integers(60 * 24, DAYS * 24 - 48), st.floats(.2, 5.), st.booleans())
def test_later_prices_never_change_earlier_rows(seed, form, cut, k, rec):
    W = world(seed); a = go(W, form, rec=rec); V = dict(W, P=W['P'].copy(), g=W['g'].copy(), rate=W['rate'].copy(), crash=W['crash'].copy())
    V['P'][cut + 1:] *= k; day = W['days'][0] + pd.Timedelta(hours=cut); V['g'][V['g'].index >= day.normalize()] *= k     # that day's close is known only at the next midnight
    V['rate'][cut // 24 + 1:] = .5; V['crash'][cut // 24 + 1:] = .01; b = go(V, form, rec=rec)
    for x, y in zip(a[:3], b[:3]): assert np.array_equal(x[:cut + 1], y[:cut + 1])


@SET
@given(seeds, forms, st.sampled_from([.5, 2., 1024.]), st.booleans())
def test_scale_of_the_price_path_changes_nothing(seed, form, k, rec):
    W = world(seed); a = go(W, form, rec=rec); b = go(dict(W, P=W['P'] * k, g=W['g'] * k), form, rec=rec)
    assert np.allclose(a[0], b[0], rtol=1e-9, atol=1e-9)


FREE = [('/ 8760', '* 0'), ('* .0005', '* 0.'), ('* .001;', '* 0.;'), ('* .0015', '* 0.'), ('* .0002', '* 0.'), ('* 1.0005', '* 1.'), ('* 1.001', '* 1.'), ('e * .001', 'e * 0.'), ('.0003 + .02 * vol[t]', '0.')]


@pytest.fixture(scope='module')
def free():
    s = open(L.__file__).read().replace('cache=True', 'cache=False')
    for a, b in FREE: assert a in s, a; s = s.replace(a, b)
    m = types.ModuleType('free'); m.__file__ = L.__file__; exec(compile(s, 'free', 'exec'), m.__dict__); return m


@settings(SET, max_examples=15)
@given(seed=seeds, form=forms)
def test_flat_free_world_keeps_value(free, seed, form):
    W = world(seed, flat=True); w = np.repeat(np.random.default_rng(seed).uniform(0, .85, DAYS * 4 + 1), 6)[:len(W['P'])]   # orders without a reason
    pl, inc, _, _ = go(W, form, M=free, w=w); assert np.abs(pl[I0:].sum(1) - 1).max() < 1e-12
    pl2, _, _, _ = go(W, form, w=w); assert pl2[-1].sum() < 1                                                                # the same orders at real costs lose


@SET
@given(seeds, forms, st.integers(I0 + 30, DAYS * 24 - 100), st.floats(0, 1))
def test_a_failed_exchange_loses_only_what_stood_there(seed, form, hit, cut):
    pl, inc, con, fl = go(world(seed), form, hit=hit, cut=cut, fail=1); E = pl.sum(1)
    assert np.abs(E[I0:] - 1 - inc[I0:].sum(1)).max() < 1e-9
    lost = inc[hit - 1, 13] - inc[hit, 13]; K = pl[hit - 1, 5]
    assert lost <= K * (cut + (1 - cut) / 3) + .5 * (pl[hit - 1, 1] + pl[hit - 1, 2]) * 1.5 + 1e-9


def test_the_checks_can_fail():
    """Planted fault: crash income booked twice into the dollars, once into the lines."""
    s = open(L.__file__).read().replace('cache=True', 'cache=False'); a = 'a = K * crash[d] / .10; I[4] += a; K += a'; assert a in s
    m = types.ModuleType('bad'); m.__file__ = L.__file__; exec(compile(s.replace(a, a + '; K += a'), 'bad', 'exec'), m.__dict__)
    pl, inc, _, _ = go(world(1), (1., .1, 1, 0), M=m); assert np.abs(pl[I0:].sum(1) - 1 - inc[I0:].sum(1)).max() > 1e-6


def test_event_brake_halves_and_never_shuts_out():
    W = world(5, 1.2)
    for h, x in L.btc_books(W['P'], True, True)[2].items(): assert not ((x['wish'] > 0) & (x['size'] == 0)).any()
