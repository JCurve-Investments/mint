import sys; sys.path.insert(0,'/home/user/mint/research/solve/engine'); import names2,fetch
fetch.get(names2.SHARES,'/tmp/solve_eng/SEALED_shares/'); fetch.get(names2.FX,'/tmp/solve_eng/SEALED_fx/'); fetch.get(['TLT','IEF','SPY'],'/tmp/solve_eng/open/')
