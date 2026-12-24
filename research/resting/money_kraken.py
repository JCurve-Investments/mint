"""RESTING-1: money again with bad fills and price gaps measured on Kraken's own coin trades. AP has no account, so entry-level public fees are the base case."""
import money as m, json
from money import *
def main():
    Z = J("kraken_spot"); own, sm = Z["MINT's own resize days"], Z["sample, every 8th day"]; bad = max(own["cost"]["value"], sm["cost"]["value"]) / 100; late = max(own["hedge_a_minute_late"]["value"], sm["hedge_a_minute_late"]["value"]) / 100; slip = max(own["half_gap_on_coins"]["value"], sm["half_gap_on_coins"]["value"], 0) * 2 / 100; fl = own["filled"]; O = dict(bad_fill_pct=bad, hedge_late_pct=late, coin_gap_paid_by_immediate_pct=slip, filled=fl); q = M.h_btc[S0:].diff().abs().fillna(0); t1 = .5 * q * TO["MAIN kraken, with the move, 30 min"]["value"] / 1e4
    ac = lambda c, tn=1.: A + .5 * (.01 / 365 - tr * tn * c / 100); T = {}
    for n, (ct, cm, pt, pm) in FEES.items():
        k = ct + slip + pt + SP; r = lambda b_: fl * cm + (1 - fl) * (ct + slip) + pt + SP + b_; T[n] = dict(yearly_cost_immediate=float(tr.sum() / 5 * k), yearly_cost_resting=float(tr.sum() / 5 * r(bad)), immediate_against_recorded=g(A, ac(k)), resting_against_recorded=g(A, ac(r(bad))), resting_against_immediate=g(ac(k), ac(r(bad))), resting_hedge_late_against_immediate=g(ac(k), ac(r(late)))["gain"], smaller_pair_turnover_1_71_against_recorded=g(A, ac(r(bad), .737))["gain"], with_trend_orders_against_recorded=g(A, ac(r(bad)) + t1), with_trend_orders_against_immediate=g(ac(k), ac(r(bad)) + t1), funding_trade_left_out=g(A, A - .5 * M.carry[S0:] + 0)["gain"])
    O["by fee list"] = T; json.dump(O, open(f"{HERE}/out/money_kraken.json", "w"), indent=1, default=float); print(json.dumps(O, indent=0, default=float))
    F = os.environ.get("CSV")
    if F:
        D = dict(best_mint=A)
        for nm, n in (("entry_fees", "Kraken entry level since 9 July 2026 (reported)"), ("assumed_fees", "MINT's assumption (Kraken before July 2026)")):
            ct, cm, pt, pm = FEES[n]; k = ct + slip + pt + SP; r = fl * cm + (1 - fl) * (ct + slip) + pt + SP + bad; D[f"immediate_{nm}"] = ac(k); D[f"pair_resting_{nm}"] = ac(r); D[f"best_version_{nm}"] = ac(r) + t1
        x = pd.DataFrame(D).rename_axis("date"); assert x.index.max() < b.END; x.to_csv(F, float_format="%.8f")
if __name__ == "__main__": main()
