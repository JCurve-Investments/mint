"""DIR-1 leakage tests: no holdout rows, and scores on a day do not change when later data are removed."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dir1  # noqa: E402


def test_no_holdout_rows():
    for name, f in (("y_btc", ["close"]), ("y_gold_fut_lh", ["close"]), ("d_btc_dvol_1d", ["close"]), ("g_gpr_1d", ["gprd"])):
        df = dir1.load(name, f)
        assert (df["t"] < dir1.HOLD).all()


def _truncated(cut):
    orig = dir1.pit.series

    def cutser(name):
        return [r for r in orig(name) if r["available_at"] <= cut]
    dir1.pit.series = cutser
    try:
        return {a: dir1.scores(a) for a in ("btc", "gold")}
    finally:
        dir1.pit.series = orig


def test_scores_use_only_past():
    full = {a: dir1.scores(a) for a in ("btc", "gold")}
    cut = "2021-06-15T00:00:00Z"
    part = _truncated(cut)
    for a in ("btc", "gold"):
        Df, Sf, _ = full[a]
        Dp, Sp, _ = part[a]
        n = len(Dp)
        assert (Df["day"].iloc[:n].values == Dp["day"].values).all()
        for k in Sf:
            x, y = Sf[k][:n], Sp[k][:n]
            both = np.isfinite(x) & np.isfinite(y)
            assert (np.isfinite(x) == np.isfinite(y)).all(), k
            assert np.allclose(x[both], y[both]), k
