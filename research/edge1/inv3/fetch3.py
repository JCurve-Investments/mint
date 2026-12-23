"""EDGE-1 inv3 downloads: CFTC open interest, traders, concentration. Ends 24 Jun 2025. (Yahoo and FRED files were taken with curl, period2 = 30 Jun 2025.) usage: python3 -I fetch3.py"""
import json, os, urllib.parse, urllib.request, pandas as pd
O = "/tmp/e8/raw/e1/inv3"
C = dict(ZW="001602", ZC="002602", ZS="005602", CT="033661", SB="080732", KC="083731", LE="057642", CL="067651", NG="023651", HO="022651", HG="085692", GC="088691", **{"6E": "099741", "6J": "097741", "6B": "096742", "6A": "232741"}, ZN="043602", ZB="020601", ES="13874A", NQ="209742",
 PL="076651", PA="075651", HE="054642", GF="061641", CC="073732", OJ="040701", ZO="004603", ZR="039601", ZM="026603", ZL="007601", RB="111659", YM="124603", RTY="239742", **{"6C": "090741", "6S": "092741", "6N": "112741", "6M": "095741", "6Z": "122741"}, ZF="044601", ZT="042601", NKD="240741", KE="001612", BZ="06765T", BTC="133741")
F = "report_date_as_yyyy_mm_dd,open_interest_all,traders_tot_all,conc_net_le_4_tdr_long_all,conc_net_le_4_tdr_short_all,conc_gross_le_4_tdr_long,conc_gross_le_4_tdr_short"
L = []
for m, c in C.items():
    q = urllib.parse.urlencode({"$select": F, "$where": f"cftc_contract_market_code='{c}' and report_date_as_yyyy_mm_dd < '2025-06-28T00:00:00'", "$limit": "5000", "$order": "report_date_as_yyyy_mm_dd"})
    d = pd.DataFrame(json.load(urllib.request.urlopen(f"https://publicreporting.cftc.gov/resource/6dca-aqww.json?{q}", timeout=60)))
    if not len(d): print(m, "NONE"); continue
    d["m"] = m; L.append(d); print(m, len(d), d.report_date_as_yyyy_mm_dd.iloc[0][:10], d.report_date_as_yyyy_mm_dd.iloc[-1][:10], flush=True)
pd.concat(L).to_parquet(f"{O}/tmp.parquet"); os.rename(f"{O}/tmp.parquet", f"{O}/cot3.parquet")
