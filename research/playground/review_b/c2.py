import sys; sys.path.insert(0,'/home/user/exam'); import re,types,numpy as np
src=open('/home/user/exam/exam.py').read(); k="    if o.kcut: a=W0+o.kcut[0]"; assert src.count(k)==1
def load(cut):
    m=types.ModuleType('ex'+str(cut)); m.__file__='/home/user/exam/exam.py'; exec(compile(src if cut else src.replace(k,"    if False: a=W0+o.kcut[0]"),m.__file__,'exec'),m.__dict__); return m
for cut in(1,0):
    e=load(cut)
    for w in('crash_no_return','crash_chain','calm_gap','crash_and_failure','fade_hostile','plain'):
        a=[];b=[];g=[];t=0
        for h in range(100):
            M,_=e.make(w,h); kd=np.asarray(M.kd)[-1092:]; r=np.zeros(len(kd),bool)
            for d in np.flatnonzero(kd<-.01): r[d+1:d+6]=1; t+=1
            g.append(-kd[r].sum()*10/3); a.append(kd.sum()*10/3)
        print('as built' if cut else 'later days free',w,'crash dollars, points a year',round(np.mean(a),2),'| C2 saves',round(np.mean(g),2),f'({np.std(g)/10:.2f}) trigger days a history {t/100:.1f}')
