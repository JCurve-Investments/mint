# FAULT-25: the 25 faulty tests, corrected
Paper research only. Rules and every amendment: PREREG.md. Final statuses: `code/table.py`, `out/statuses.json`. In `out/`, files ending in `_full` replace the file of the same name without it (repaired coin panel, amendments 10 and 12).
Result: 0 confirmed profits, 0 leads, 20 cannot tell, 5 no. Best MINT unchanged. Nothing dated 1 July 2025 or later was used.
Order: `panel_full.py`, `ev25.py`, then with `F25_PANEL=_full`: t_trend, t_fx, t_carry, t_carry2, t_flow, t_flat, t_state, t_learn (clone1, ten, ev), t_panel (learner, dead, combined, mistakes), t_news size; without it: t_misc (fed, vol, hyb, pic), t_news (calls, warn); last `table.py`.
Two independent reviews rebuilt the positive results and read the rejections. They found four faults that mattered (amendments 10 to 12). Not reviewed: raw downloads, headline matching, the insides of the old hybrid engine. Not tested: dealer positions beyond 194 days.
