"""RESTING-1: what the measured fills are worth to MINT at equal risk. Needs out/pair_orders.json, out/trend_orders.json."""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, f"{HERE}/../p226"]; import bench as b
from sleeve import run
M = b.mint(); S0 = pd.Timestamp("2020-07-01"); A = M.best[S0:]; E = run(); tr = E.tr.reindex(A.index).fillna(0); TR = b.mint().h_btc
J = lambda n: json.load(open(f"{HERE}/out/{n}.json")); PO, TO = J("pair_orders"), J("trend_orders")["PF_XBTUSD"]
FC, F60 = PO["MINT's own resize days"]["cost"]["value"] / 100, PO["MINT's own resize days"]["filled"]        # % of notional; share filled
FP = max(FC, PO["pair cost before fees"]["60"]["value"] / 100)                                                 # the larger of own days and all days: cautious
g = lambda x, y: {k: round(v, 3) for k, v in b.gain(x, y).items()}
# coin taker, coin resting, perpetual taker, perpetual resting (%)
FEES = {"MINT's assumption (Kraken before July 2026)": (.40, .25, .05, .02), "Kraken entry level since 9 July 2026 (reported)": (.80, .40, .05, .02), "Kraken with 20,000 dollars held (reported)": (.38, .22, .05, .02), "Coinbase Advanced entry level (reported)": (.60, .40, .05, .02), "Binance entry level (reported)": (.10, .10, .05, .02), "Deribit after its planned spot fee (reported)": (.05, .02, .035, .015)}
SC, SP = .05, .04          # slippage MINT's simulator assumes for immediate orders on coins and perpetual, %
def account(cost_pct): return A + .5 * (.01 / 365 - tr * cost_pct / 100)          # MINT records a flat 1% a year; replaced by real resize costs
def main():
    O = dict(turnover_of_sleeve_a_year=float(tr.sum() / 5), resize_days=int((E.sg != 0).sum()), bad_fill_used_pct=FP, filled=F60, recorded_flat_cost=1.0); T = {}
    for n, (ct, cm, pt, pm) in FEES.items():
        mk = ct + SC + pt + SP; f = lambda bad, fl=F60: fl * cm + (1 - fl) * (ct + SC) + pt + SP + bad; rs = f(FP); B = account(mk)
        T[n] = dict(market_order_pct=mk, resting_pct=rs, yearly_cost_market=float(tr.sum() / 5 * mk), yearly_cost_resting=float(tr.sum() / 5 * rs), resting_against_market=g(B, account(rs)), bad_fills_doubled=g(B, account(f(2 * FP)))["gain"], bad_fills_tripled_and_a_quarter_missed=g(B, account(f(3 * FP, .75)))["gain"], no_slippage_saved=g(account(mk - SC), account(rs))["gain"], resting_against_mint_as_recorded=g(A, account(rs)), market_against_mint_as_recorded=g(A, account(mk))["gain"])
    O["by fee list"] = T; k = "MINT's assumption (Kraken before July 2026)"; ct, cm, pt, pm = FEES[k]; mk = ct + SC + pt + SP; rs = F60 * cm + (1 - F60) * (ct + SC) + pt + SP + FP
    O["costs doubled on both sides"] = g(account(2 * mk), account(2 * rs)); new = account(rs); O["full record, resting against MINT as recorded"] = {k: v for k, v in b.evaluate(new).items() if k not in ("chance_of_seeing",)}
    late = PO["MINT's own resize days"]["hedge_one_minute_late"]["value"] / 100; h_ = lambda e, m_, r_: A + .5 * (.01 / 365 - tr * e * m_ / 100); S = {}
    for nm, tn, slip, bad in (("central", 1., .05, FP), ("coin slippage .01% instead of .05%", 1., .01, FP), ("pair sized on the whole account (turnover 1.71)", .737, .05, FP), ("hedge one minute late", 1., .05, late), ("coin price must go .05% beyond the limit", 1., .05, .0987), ("turnover 1.71, slippage .01%, hedge late", .737, .01, late)):
        m_, r_ = ct + slip + pt + SP, F60 * cm + (1 - F60) * (ct + slip) + pt + SP + bad; ac = lambda c: A + .5 * (.01 / 365 - tr * tn * c / 100); S[nm] = dict(against_market=g(ac(m_), ac(r_))["gain"], against_recorded=g(A, ac(r_))["gain"])
    O["ranges at MINT's assumed fees"] = S
    # width of the band in which the pair is left alone
    W = {}
    for band in (.10, .15, .20): X = run(band=band); t2 = X.tr.reindex(A.index).fillna(0); W[band] = {"coins at most, share of the pair's money": float(X.lev.max()), "resizes": int((X.sg != 0).sum()), "gain at market orders": g(account(mk), A + .5 * (.01 / 365 - t2 * mk / 100))["gain"], "gain with resting": g(account(mk), A + .5 * (.01 / 365 - t2 * rs / 100))["gain"]}
    O["resize band, an idea seen after looking, costs only"] = W
    # the trend half: turnover times saving
    h = M.h_btc[S0:]; to = float(h.diff().abs().sum() / 5); hg = M.h_gold[S0:]; tg = float(hg.diff().abs().sum() / 5); sv = TO["MAIN kraken, with the move, 30 min"]; de = TO["after deribit fees, kraken's book"]; q = h.diff().abs().fillna(0); fb = lambda s: g(A, A + .5 * q * s / 1e4)
    tk = J("queue_ticks")["beyond the price only | with the 4 h move"]; low = tk["saving_before_fees"][0] + 3 * tk["filled_30min"]
    O["trend half"] = dict(kraken_fees_on_binance_ticks_hundredths=low, kraken_fees_on_binance_ticks=fb(low),turnover_a_year=to, kraken=fb(sv["value"]), kraken_low=fb(sv["lo"])["gain"], kraken_high=fb(sv["hi"])["gain"], deribit=fb(de["value"])["gain"], per_hundredth=fb(1.)["gain"], gold_turnover=tg, gold_best_case_note="gold fund: half the usual gap of about .005% x turnover", gold_best_case=.5 * tg * .0025)
    tr1, tr0 = .5 * q * sv["value"] / 1e4, .5 * q * low / 1e4; O["pair and trend together"] = {"against market orders": g(account(mk), new + tr1), "against market orders, cautious": g(account(mk), account(F60 * cm + (1 - F60) * (ct + SC) + pt + SP + 2 * FP) + tr0), "against MINT as recorded": g(A, new + tr1), "against MINT as recorded, cautious": g(A, account(F60 * cm + (1 - F60) * (ct + SC) + pt + SP + 2 * FP) + tr0), "worst fall": [100 * b.drawdown(A), 100 * b.drawdown(new + tr1)], "sharpe": [b.sharpe(A), b.sharpe(new + tr1)]}
    json.dump(O, open(f"{HERE}/out/money.json", "w"), indent=1, default=float); print(json.dumps(O, indent=0, default=float))
    # daily returns for the Track 1 comparison
    F = os.environ.get("CSV")
    if F: os.makedirs(os.path.dirname(F), exist_ok=True); assert new.index.max() < b.END; pd.DataFrame(dict(best_mint=A, mint_market_orders=account(mk), mint_resting_orders=new, pair_saving=new - account(mk), trend_saving=.5 * q * sv["value"] / 1e4, trend_saving_cautious=.5 * q * low / 1e4)).rename_axis("date").to_csv(F, float_format="%.8f")
if __name__ == "__main__": main()
