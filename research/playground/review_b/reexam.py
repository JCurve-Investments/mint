import sys; sys.path.insert(0,'/home/user/mint/research/playground'); sys.path.insert(0,'/home/user/exam')
from train import *; import exam
J={'6':{},'F1':C_['F1'],'C1':C_['C1'],'C2':C_['C2']}; n=int(sys.argv[1])
for w in sys.argv[2:] or list(exam.WORLDS):
    for q in summary(*study(lambda h:exam.make(w,h),J,n),J): print(exam.WORLDS[w]['family'],w,q['name'],*[f'{k} {np.mean(q[k]):.2f}' for k in('ret','eq','dn','scale','kept','losers','cost','use')],f"fall {np.median(q['fall']):.2f} err {q['eq'].std()/n**.5:.2f}",flush=True)
