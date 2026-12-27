"""The one look at the hidden exam: python3 -B exam_run.py <histories> <part> <parts>"""
import sys; n,p,k=map(int,sys.argv[1:4])
from train import *; sys.path.insert(0,'/home/user/exam'); import exam
O=[]
for w in list(exam.WORLDS)[p::k]:
    for q in summary(*study(lambda h:exam.make(w,h),JOBS['dev'],n),JOBS['dev']): O.append(dict(family=exam.WORLDS[w]['family'],world=w)|q)
pickle.dump(O,open(f'/tmp/w/pg_exam_1_1_{p}.pkl','wb'))
