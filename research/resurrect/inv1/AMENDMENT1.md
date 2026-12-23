# Investigation 1, amendment 1 (23 Dec 2026, after the results and the Devil's Advocate review; no pass mark changed, no new counted test)
Two faults were found by the independent review. out/inv1.json stays as it was; `fix.py` writes out/inv1_fixed.json beside it.
1. In `early()` a size started one day after entry, so every 2012-18 trade opened at full size for a day. `fix.py` starts it at the entry decision. R2 and R4 are shown again with this one change.
2. The frozen candidate lets Bitcoin exposure pass version 1's cap (.85 of the Bitcoin half). The candidate is not redefined. A copy with the cap kept is shown beside it as what could be allowed to run.
Also corrected in words: the 2012-18 figures are on the Bitcoin book alone, not on the whole account, and most trades there lie outside the range of computing-power growth the model was trained on, so R2 is not valid evidence against the idea.
