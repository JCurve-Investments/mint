"""Reserve 3: 20 futures outside V2-SIGNALS' list, prices (Yahoo) and positions (CFTC legacy futures-only). Ends 30 June 2025."""
from fetch import *
CODE = dict(PL="076651", PA="075651", HE="054642", GF="061641", OJ="040701", ZO="004603", ZR="039601", ZM="026603", ZL="007601", RB="111659", YM="124603", RTY="239742", **{"6C": "090741", "6S": "092741", "6N": "112741", "6M": "095741"}, ZF="044601", ZT="042601", NKD="240741", KE="001612")
D = []; C = []
for m, c in CODE.items():
    s, d = one(("f", m + "=F")); D.append(d) if d is not None else print("no price", m)
    r = requests.get("https://publicreporting.cftc.gov/resource/6dca-aqww.json", params={"cftc_contract_market_code": c, "$where": "report_date_as_yyyy_mm_dd < '2025-06-30T00:00:00'", "$select": "report_date_as_yyyy_mm_dd,open_interest_all,noncomm_positions_long_all,noncomm_positions_short_all,market_and_exchange_names", "$limit": 5000}, timeout=60).json(); x = pd.DataFrame(r); print(m, 0 if d is None else len(d), len(x), x.market_and_exchange_names.iloc[-1] if len(x) else None, x.report_date_as_yyyy_mm_dd.min() if len(x) else None); C.append(x.assign(m=m))
pd.concat(D).to_parquet(f"{O}/fut.parquet"); pd.concat(C).to_parquet(f"{O}/cot.parquet")
