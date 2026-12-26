"""Option-implied volatility indexes (CBOE through FRED, free) and VIX futures settlement files (CBOE archive). Every request ends 30 June 2025; the CBOE per-contract files are only asked for contracts that expired before that date."""
import os, sys, time, urllib.request
O = "/tmp/e8/raw/volopt/iv"; os.makedirs(O, exist_ok=True)
for s in "GVZCLS OVXCLS VXSLVCLS EVZCLS VXEEMCLS VXEWZCLS VXFXICLS VXGDXCLS VXXLECLS VXNCLS RVXCLS VXDCLS VXAPLCLS VXAZNCLS VXGOGCLS VXGSCLS VXIBMCLS VIXCLS VXVCLS".split():
    f = f"{O}/{s}.csv"
    if os.path.exists(f): continue
    for k in range(3):
        try:
            d = urllib.request.urlopen(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={s}&cosd=1990-01-01&coed=2025-06-30", timeout=40).read().decode(); L = d.strip().split("\n"); assert L[-1][:10] < "2025-07-01"; open(f, "w").write(d); print(s, len(L), L[1], L[-1], flush=True); break
        except Exception as e: err = repr(e); time.sleep(3)
    else: print("FAILED", s, err, flush=True)
