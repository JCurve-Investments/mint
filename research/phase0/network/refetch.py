"""Phase 0 check: re-download GC=F and DX-Y.NYB with the FIXED fetchers into a scratch folder (never the PIT store).
Run from the repo root: python3 research/phase0/network/refetch.py /tmp/scratch/p0check
Then: python3 research/phase0/network/compare.py research/timemachine/data/store /tmp/scratch/p0check"""
import sys, os
R = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(R, "timemachine", "data")); sys.path.insert(0, os.path.join(R, "gold"))
import pit, data_gold
pit.STORE = sys.argv[1] if len(sys.argv) > 1 else "/tmp/scratch/p0check"
assert "research/timemachine/data/store" not in os.path.abspath(pit.STORE), "never write into the PIT store"
for n in ("y_gold_fut", "y_dxy"): pit.fetch_yahoo(n, *pit.YAHOO[n])
for n in ("y_gold_fut_lh", "y_dxy_lh"): data_gold.fetch_yahoo_lh(n, *data_gold.YAHOO_LH[n])
