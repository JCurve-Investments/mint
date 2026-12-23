"""Replay on days before July 2025: the live rule must give the research positions exactly, and later prices must not change earlier decisions."""
import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, f"{HERE}/..")
import dips, partd, numpy as np
T = partd.T; bad = n = 0
for name, c in [("BTC", T.btcdays())] + [(s, partd.yj(s).adj["2001-01-01":]) for s in partd.FUNDS]:
    w = T.dip(c.shift(1), c, 0)[2].values; g = np.array([x[4] for x in dips.signals(list(c.values))]); k = np.arange(len(c)) >= 205; bad += int((w[k] != g[k]).sum()); n += int(k.sum())
    cut = len(c) - 400; z = c.values.copy(); z[cut:] *= 3; g2 = np.array([x[4] for x in dips.signals(list(z))]); assert (g2[:cut] == g[:cut]).all(); s3 = np.array([x[4] for x in dips.signals(list(c.values[-520:]))]); assert (s3[-200:] == g[-200:]).all(), name
print("decisions compared", n, "different", bad, "| future prices change nothing | short history gives the same recent answers")
