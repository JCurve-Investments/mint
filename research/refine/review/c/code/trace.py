import sys; sys.path.insert(0, "/home/user/mint/research/refine/review/c/code")
from ledger import *
o = {}; T = pd.read_csv("/home/user/mint/research/refine/safe/out/candidates_safe_long_daily.csv", index_col=0, parse_dates=True); t = T["MINT refined (two funds)"]; b0 = T["MINT original"]
M, m, R = go(.03); b = dd.account(M, m); r = ret(R); o["their_gain_from_their_file"] = gain(t, b0, "2020"); o["record_theirs_minus_bench"] = gain(b0, b, "2020"); o["mine_minus_theirs"] = gain(r, t, "2020")
for n, k in dict(mark6=dict(mark6=1), coins_05=dict(coinx=.0005), inst=dict(inst=1), all=dict(mark6=1, coinx=.0005, inst=1)).items():
    x = ret(go(.03, **k)[2]); C = [go(.03, hour=h, **k)[2]["2015-10-01":] for h in range(24)]; o[n] = dict(gain=gain(x, b, "2020"), gain22=gain(x, b, "2022"), minus_theirs=gain(x, t, "2020"), corr=float(np.corrcoef(x["2020":], t["2020":x.index[-1]])[0, 1]), closings=[int(c.closed.iloc[-1] - c.closed.iloc[0]) for c in C], cover_min=min(float(c.cover.min()) for c in C))
save("trace", o)
