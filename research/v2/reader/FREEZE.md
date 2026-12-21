# Freeze record (V2-R1), written before the reader saw any test headline

- Hand labels: `labels.csv`, 200 rows, SHA-256 `b298696a01d43d9a16498d2a84d8ebc2e00dab4a3a6daf1305fe7a7f153d1153`.
  Written by Claude (labeller) from `data/labeller_sheet.md` only, without any reader output. The file is kept out of the
  repository until the reader has answered all 200, then committed unchanged (the hash above must match).
- Prompt: `prompt.md`, SHA-256 `b3d256091347fb6ef099cf5a95dcc570baf999ed34ecb775b816b977b7395661`. Checked only for
  output format on 15 development-pool headlines (`data/dev15_outputs.jsonl`); no wording changed after that check.
- Deviation from the pre-registration, recorded now: for headlines 19–40 the labeller viewed the 10 most recent of the up
  to 15 prior headlines, and for 163–200 the 12 most recent (to keep the sheet readable). Headlines 1–18 and 41–162 were
  labelled with all 15. Older prior headlines were never the deciding ones for those items, but this is noted as a
  possible source of labeller novelty errors.
- Label distribution (seen before the reader ran; it changes no rule): price_report 52, opinion_forecast 36,
  regulation_legal 31, other 26, fund_flows 16, security_failure 16, physical_supply_demand 5, official_gold 4,
  geopolitical 4, market_structure 4, monetary_policy 3, adoption_corporate 3; novelty new 151, repeat 49.
