import sys; sys.path.insert(0,'/home/user/mint/research/solve/engine'); import names,fetch
B=sorted({v[1] for v in names.STYLE.values()}); fetch.get(list(names.STYLE)+B,'/tmp/solve_eng/SEALED_style/'); fetch.get(list(names.BONDS),'/tmp/solve_eng/SEALED_bonds/')
