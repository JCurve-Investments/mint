"""python3 -B run_adv.py <histories> : every rule on every adversarial world and on o1, o2 -> /tmp/fu/adv_mine.pkl"""
from adversary import *; import fbank
O=['o1 ordinary, like the past','o2 ordinary, slower']; DG={'H2':dict(looks=L5),'H3':dict(NS=1.),'R5':dict(rest=5),'H2H3':dict(looks=L5,NS=1.)}       # parts of D2 alone, to find which part a world hurts
def rules(): return {k:CANDS[k] for k in('X0','X1','H5')}|{k:CYC3[k] for k in('D1','D2','D3','D4')}|DG|RIVS|{f'X0k{k}':dict(CANDS['X0'],k=k/100) for k in(10,)}|{f'X1k{k}':dict(k=k/100) for k in(10,)}
if __name__=='__main__':
    n=int(sys.argv[1]); R=[]
    for w in WORLDS+O:
        for h in range(n):
            M,x=make(w,h); b=x.get('seen')
            for q,t in fbank.run_(M,x,rules()).items(): R.append(dict(world=w,h=h,mech=h%4,name=q)|t)
    os.makedirs('/tmp/fu',exist_ok=True); pd.DataFrame(R).to_pickle('/tmp/fu/adv_mine.pkl')
