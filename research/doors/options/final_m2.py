from sim2 import *
for surf,tag,R in(('/tmp/optfull/surf_2008.pkl','early_37',.37),('/tmp/optfull/surf_2017.pkl','late_32',.32)): print(tag); main(surf,[('PUT0',365)],4000,tag,scen=(.2,),R=R)
