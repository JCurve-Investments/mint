import sys; sys.path.insert(0,'/home/user/mint/research/solve/engine'); import names3,fetch
fetch.get(list(names3.MULTI)+sorted({v[1] for v in names3.MULTI.values()}),'/tmp/solve_eng/SEALED_multi/')
