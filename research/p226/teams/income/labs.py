"""Made-up markets for every entry with its own test (settings as in PLAN.md)."""
from core import *
F = f"{RES}/labs.json"; O = json.load(open(F)) if os.path.exists(F) else {}
def tr(R, n): c = np.cumsum(np.log1p(np.clip(R, -.9, 5)), 1); c = np.c_[np.zeros(len(R)), c]; o = np.full(R.shape, np.nan); o[:, n:] = c[:, n:-1] - c[:, :-1 - n]; return o, c[:, :-1]
def sd(R, n): x = np.c_[np.zeros(len(R)), np.cumsum(R ** 2, 1)]; o = np.full(R.shape, np.nan); o[:, n:] = np.sqrt((x[:, n:-1] - x[:, :-1 - n]) / n); return o
def dips(R):
    f, c = tr(R, 5); s = sd(R, 60); k = np.cumsum(np.c_[np.zeros(len(R)), c], 1); ma = np.full(R.shape, np.nan); ma[:, 199:] = (k[:, 200:] - k[:, :-200]) / 200; g = (c > ma) & (f < -s * 5 ** .5); h = np.zeros(R.shape)
    for i in range(5): h[:, i:] = np.maximum(h[:, i:], g[:, :g.shape[1] - i])
    return h
def rev(R): f, _ = tr(R, 30); s = sd(R, 40); return -np.sign(f) * np.clip(.1 / 365 ** .5 / np.maximum(s, 1e-4), 0, 1.5)
C = {"NEWS-FADE71": ("direction", "btc", 1, 1, .2, 1, -.02), "S3-SHOCK": ("direction", "btc", 1, 1, .2, 1, None), "TM-CARRY": ("stream", "btc", 30, 30, 1., 1, None), "FG-XFUND": ("stream", "btc", 5, 10, 1., 1, None), "REV1-FEAT": ("size", "gold", 30, 30, 1., 1, .036), "REV2-FEAT": ("size", "btc", 30, 15, 1., 1, .0275), "REV1-SIZE": ("size", "btc", 30, 30, 1., 1, -.027), "BIGWIN-HOME": ("size", "btc", 30, 30, 1., 1, -.070), "BIGWIN-BTC": ("size", "btc", 30, 60, 1., 1, .001), "MI1": ("stream", "btc", 1, 1, .05, 12, None), "LIQUIDATION": ("stream", "btc", 1, 1, .1, 12, None), "MI1-CAUSE-GOLDVOL": ("stream", "gold", 5, 5, .1, 12, None), "GOLD-SILVER": ("stream", "gold", 30, 60, 1., 12, None), "COIN-MOMENTUM": ("stream", "btc", 7, 20, 1., 12, None), "BIGWIN-COINS": ("stream", "btc", 30, 30, 1., 12, -.055), "MATCHED-YEARTREND": ("stream", "gold", 10, 10, .15, 12, .067), "MONTHLY": ("stream", "gold", 30, 120, 1., 12, None)}
for k, (f, a, h, hl, ac, m, l) in C.items():
    if k in O: continue
    O[k] = b.lab_clue(f, a, h, hl, ac, m, link_measured=l); json.dump(O, open(F, "w")); print(k, {n: v["gain"] for n, v in O[k]["results"].items()}, flush=True)
for k, fn, a in (("GOLD-DIPS", dips, "gold"), ("BTC-DIPS", dips, "btc"), ("GOLD-REV", rev, "gold")):
    if k in O: continue
    O[k] = b.lab_price(fn, a, mode="add"); json.dump(O, open(F, "w")); print(k, {n: v["gain"] for n, v in O[k]["results"].items()}, flush=True)
