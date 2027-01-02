from sim2 import *
surf,tag,R,n=sys.argv[1],sys.argv[2],float(sys.argv[3]),int(sys.argv[4]); sc=tuple(float(x) for x in sys.argv[5].split(',')); main(surf,[('F1',0),('PUT0',365)],n,tag,scen=sc,R=R)
