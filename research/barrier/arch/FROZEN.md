# Frozen before the later part was opened (1 January 2027)
Chosen on TRAIN to 2016 (out_dev.txt, 47 settings looked at).
- a POLICY: every market uses the common t (own departure worth less than nothing on 2011-16: +3.15 common, +2.9 to +3.0 with own part).
- b BAYES: no choice. On development -2.6 (.7) before correction (1) below, -.4 (.6) after. Goes to the exam unchanged.
- c SELECT: z 1.64 (fixed by the plan); 0, 1, 2.33 for the curve.
- d SPECIALISTS: rate 4 (plan), crowd rate 12, start .7 on E1.
- e STATE: own pull .1 (best of four, all within a third of an error).
- f META: the best speed is A = 0: every faster speed was worse, step by step. So the learnt answer is "do not adapt" and f equals its frozen twin. Side reading at A .005, B 1/750.
- Seen already: every gain on TRAIN came with a negative figure against the own mix held still. Expectation: gains over E1 are plain holding, not skill. a and f probably show + on shares, none passes "held still".
- Breadth in currencies, 2000-12: 21 raw materials and gold, 1,437 breaks: link +.003 (.029). Main test on 2013 on stays all of them. Secondary, found on development: gold alone +.22 (.09), five metals +.10 (.06). Expected sign plus. Holm over these three.
- Measured skill (skill.py): ridge, one penalty (2% of the sample), no choice.
- Changed after development and before the exam: "lowest wealth" is now measured at equal swing (before: as run).
- Found in the planted runs, before the opening: (1) a book that stays out all the time was dropped from the count; now it counts as T-bills, and no book is scaled up over 4 times. (2) Equal swing market by market hides sharing money BETWEEN markets, which is half of b's purpose; so one book of all unseen markets is scored too (side reading). (3) b's planted world now lets each market's health switch every four years.
- Last change before the opening: e's own pull .1 becomes none (common t). Reason: planted proof. With .1 it found .6 of 2.6 points when strongly planted (false +.2), with the common t 1.3 of 2.6. On development the two were equal within error (+.31, -.14).
- f's planted world now uses rules that f can hold (slow trend, holding when trend is out); first version planted a rule outside its reach.
- exam.py stopped once on a naming fault before printing anything; fixed (set_index), rules unchanged.
# After the opening: a data fault (kept in the open)
The repair b2 gained 6 points in futures and currencies and nothing in shares and funds. Cause: T-bills were taken off futures returns, which are already above T-bills (two-year notes: reward -2.15), and currency pairs carried no interest (lira). fixdata.py mends both and uses fair costs for bonds and currencies. Same frozen settings, run again on the mended panel: out_exam.txt. The first run stays in out_exam_first.txt. six/learner's yahoo() has the same fault.
- Repair frozen before SEALED: beliefs 'beyond holding', k 2, one book, 2017 on. On the mended TRAIN panel it is +.5 (.24) in 2011-16 and -.07 (.12) in 2017 on, so failure is expected.
- A second fault, mine: the T-bill file starts in 2009 (the panel assumes 3% before), and the first mended panel held gaps before 2009; a and e then learnt nothing and the first SEALED run used it. Mended, all runs repeated with the same settings; only the last run is quoted. SEALED was thus read twice, with no choice in between.
