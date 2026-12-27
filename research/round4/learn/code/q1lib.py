from pan import *
from dd import _book
def trend_books(R, ppy, coin):
    """holding in force per unit of a 1% daily risk target; MINT's rule with band, cap, brake"""
    H = {}
    for k in R:
        r = R[k].dropna(); p = np.r_[1., np.cumprod(1 + r.values)][1:]; kd = "coin" if coin else "other"; sg, sz = panel_base(p, ppy, kd); w = _book(p, np.nan_to_num(sg * sz), .2, .85, .15, .5); lag = 0 if coin else 1; w = np.r_[np.zeros(lag + 1), w][:len(p)]; w[:60 if coin else 200] = 0; H[k] = pd.Series(w, r.index)
    H = pd.DataFrame(H).reindex(R.index); act = pd.DataFrame({k: (R[k].notna()).cumsum() > (60 if coin else 200) for k in R}) & R.notna(); return (H / ((.4 if coin else .12) / ppy ** .5)).fillna(0) * .01, act
