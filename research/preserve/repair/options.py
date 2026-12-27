"""What waiting without a hedge costs: the repair (1) and the option (2, sell unwanted coins while waiting) against the engine as it was, for prices that stay, fall back or go on."""
from test_repair import *
R=[]
for J in(2.6,3.5):
    for nm,bk in(('stays',None),('back to the start after 5 h',(5,1.)),('back after 20 h',(20,1.)),('half way back after 20 h',(20,1+(J-1)/2)),('doubles again after 20 h',(20,2*J))):
        for wg in(0.,.85):
            for wb in(0.,.2):
                M,I=jump(J,back=bk,wg=wg,wb=wb,days=40); q=[f(M,I) for f in(old,academy,new,sell)]; R.append((J,nm,wg,wb,*[round(z[-1,0],3) for z in q],*[closed(z) for z in q]))
R=pd.DataFrame(R,columns='jump then gold held was academy repair option cl_was cl_ac cl_rep cl_opt'.split()); print(R.to_string())
for w,h,v,s in(('wide_range',2033,'6',F1|C2),('crash_and_failure',2047,'2',{}),('crash_and_failure',2047,'4',{}),('crash_and_failure',2047,'6',{})):
    M,x=exam.make(w,h); four(M,x,v,s,{}); a,k=CALL['a'][:4],CALL['k']; q=[f(*a,**k) for f in(old,academy,new,sell)]; print(w,h,v,'shield' if s else '','closings',[closed(z) for z in q],'fall whole path',[round(100*(1-(z[:,0]/np.maximum.accumulate(z[:,0])).min()),1) for z in q])
