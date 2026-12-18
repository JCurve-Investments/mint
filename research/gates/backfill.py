import sys, time; sys.path.insert(0, "/home/user/work/mint")
from paper import gates
from paper.venue import KrakenFutures
gates.MAX_PER_RUN = 1000
S = sys.argv[1]  # folder with seen.json, ledger/, cal.json; writes docs/ and journal/
gates.run(f"{S}/seen.json", f"{S}/docs", f"{S}/journal", f"{S}/ledger", KrakenFutures(), f"{S}/cal.json")
print("done", round(time.time() - t), "s")
