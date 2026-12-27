"""Stage 1b (their code opened after my ledger was committed): traces the gaps between SPEC_V2 section H and the blind ledger."""
import sys, json; sys.dont_write_bytecode = True; sys.path.insert(0, "/home/user/mint/research/round4/v2/code"); import ledger as ME; from ledger import *
sys.modules["ME"] = ME; del sys.modules["ledger"]; sys.path.insert(0, "/home/user/mint/research/refine/safe2/code"); import ledger2 as TH
O = {}
for fund in (.03, "actual"):
    for gold in ("future", "fund"):
        w = TH.J.world(fund) if gold == "future" else TH.fund_world(fund); R = TH.go_world(w, **TH.V2); mf = "real" if fund == "actual" else fund; M = load(gold, mf); o = frame(M, run(M)[2]).iloc[1:]
        a = gf(R.E, W20) + gf(R.E, W15); b = gf(o.E, W20) + gf(o.E, W15); print(fund, gold, "theirs", np.round(a, 2), "mine", np.round(b, 2))
        N, m = w[0], w[1]; days = M["ix"][::24][:-1]; print("  gold size days different", int((np.abs(m["wg"] - np.r_[M["wg"][1:len(days)], 0][:N.n]) > 1e-6).sum()), " funding mean theirs/mine", N.fund[1626:].mean(), M["F"][1626 * 24:].mean() * 8760)
        my_w = o.w[o.index.hour % 6 == 0]; tw = pd.Series(m["wb"], pd.date_range(N.days[0], periods=4 * N.n, freq="6h")).reindex(my_w.index); print("  btc size differs at", int((np.abs(my_w - tw) > 1e-9).sum()), "of", len(tw))
        # mine with their gold decisions and their gold prices
        M2 = {**M, "wg": np.r_[0., m["wg"]][:len(M["wg"])], "gp": np.r_[N.pg[0], N.pg][:len(M["gp"])], "gdec": np.r_[False, N.dec][:len(M["gdec"])]}; o2 = frame(M2, run(M2)[2]).iloc[1:]; c = gf(o2.E, W20) + gf(o2.E, W15); print("  mine on their gold", np.round(c, 2))
        M3 = {**M2, "I": np.r_[0., N.ir][:len(M["I"])], "F": np.r_[0., np.repeat(N.fund, 24)][:len(M["F"])] / 8760}; o3 = frame(M3, run(M3)[2]).iloc[1:]; e = gf(o3.E, W20) + gf(o3.E, W15); print("  and their T-bills and funding", np.round(e, 2)); O[f"{fund}|{gold}"] = dict(theirs=list(a), mine=list(b), their_gold=list(c), their_gold_bills_funding=list(e))
        q = np.log(o3.E[o3.index.hour == 0]).diff().sub(np.log(R.E).diff()).dropna()["2015-10":]; print("  daily gap mean x365", round(36500 * q.mean(), 3), "largest", q.abs().nlargest(3).to_dict())
json.dump(O, open("/home/user/mint/research/round4/v2/out/trace.json", "w"), indent=1, default=float)
