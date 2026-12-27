"""Why decide/ says 3.9% and I say 0.95%: its count compares each book with the signal of the 6-hour grid, not with the book's own signal at its own hour."""
from lib import *
M=D.real(); D.mint(M); s=D.btc_sig(M); W=M.books; d6=np.repeat(M.days>='2015-10-01',4); lk=(W==0)&(s>0); O={'their formula':float(lk[:,d6].sum()/(s[d6].sum()*4))}
own=np.stack([lk[h,h::4] for h in range(4)]); so=np.stack([s[h::4] for h in range(4)]); q=M.days>='2015-10-01'; O['same formula, each book at its own hour only']=float(own[:,q].sum()/so[:,q].sum()); O['last lock-out day by book']=[str(M.days[np.flatnonzero(own[h]*q)[-1]].date()) for h in range(4)]
# book-time between the grid's signal and the book's own next decision
sb=np.stack([np.repeat(np.r_[0.,s[h::4]],4)[4-h:][:len(s)] for h in range(4)]); O['share of their count that is only waiting for its hour']=float((lk&(sb==0))[:,d6].sum()/lk[:,d6].sum())
g=D.gold_sig(M)>0; wg=D.gold_hold(M); i=np.flatnonzero(M.dec); w=D._book(M.pg[i],np.nan_to_num(D.gold_sig(M)*np.minimum(.12/(D.gold_vol(M)*252**.5),1))[i],.2,.85,.15,.5); O['gold: their formula']=float(((wg==0)&g)[q].sum()/g[q].sum()); O['gold: sessions the book itself wants in and may not']=int(((w==0)&g[i])[M.days[i]>='2015-10-01'].sum()); O['gold highest yearly volatility since 2015']=float(np.nanmax(D.gold_vol(M)[q])*252**.5)
p=M.p6[:-1]; st=[]
for h in range(4):
    b=book(p[h::4]); e=np.cumprod(1+np.r_[0,b[0][:-1]*np.diff(p[h::4])/p[h::4][:-1]]); st.append(dict(under_peak=float(1-e[-1]/e.max()),brake=int(b[2][-1]),vol=float(ew(np.r_[np.nan,np.diff(p[h::4])/p[h::4][:-1]])[-1]*365**.5)))
O['books on 30 June 2025']=st; v=st[0]['vol']/365**.5; L=.5**(1/20); O['one-day move that lifts the volatility to 100% from there']=float(((1/365-L*v*v)/(1-L))**.5)
print(json.dumps(clean(O),indent=1)); save('q3b_count',O)
