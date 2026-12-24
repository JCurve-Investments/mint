from cm import *
E=pd.read_parquet("out/t5.parquet");E=E[E.heavy].reset_index(drop=True)
# book: each case a twentieth of the money at equal risk, held 5 sessions; booked on exit day (about 7 calendar days later)
def st_(k,m=None):
    q=E if m is None else E[m];n=q.groupby("t").s.transform("size");w=np.minimum(.05,.2/n);d=q.t+7*D
    return pd.Series(((q.g.values/100-k*.0006)*w.values),d).groupby(level=0).sum().reindex(pd.date_range("2000-06-01",END-D)).fillna(0)
o=J(st_(0),st_(1),st_(2),"MI1-CAUSE-GOLDVOL");acct_=1
print({k:o[k] for k in("eq_pp","se","hi","x2cost_pp","gross_pp","own","window","capital_share")})
sh=E.s.isin("ES NQ YM RTY".split())
u=[(.053,.035),(.042,.032),(-.0385,.0285)];print("units pooled",S.pool(u),S.pool(u,.03))
