import sys,json;sys.path.insert(0,'/home/user/w/r/research/grand/news');from lib import *
h=pd.read_parquet('/tmp/e8/raw/grand_news/heads.parquet');h['m']=h.t.values.astype('datetime64[m]').astype('int64')
def stories(c=4,mn=3): 
    z=h[(h.prev<c/10)&~h.price&h.mkt];return z[z[f'ns{c}']>=mn]
def confirmed(c=4):
    z=h[(h.prev<c/10)&~h.price&h.mkt];q=z[f'conf{c}'].values;s=z.t.values.astype('datetime64[s]').astype('int64');k=(q>0)&(q-s<=3600);return np.unique(q[k]//60)
class Px:
    def __init__(s,T0,l):
        s.T0,s.l=T0,l;s.n=len(l);r5=np.zeros(s.n);r5[5:]=l[5:]-l[:-5];s.cs=np.r_[0,np.cumsum(r5**2)]   # overlapping 5-minute squares / 5 = variation
        r1=np.r_[0,np.diff(l)];s.c1=np.r_[0,np.cumsum(r1**2)]
        k=np.arange(s.n);a=np.clip(k-1560,0,None);b=np.clip(k-120,0,None);s.v=(s.cs[b+1]-s.cs[a+1])/1440   # variance of a 5-min return, day ending -120
        s.big=np.zeros(s.n)
    def var(s,k,a,b): return (s.cs[k+b+1]-s.cs[k+a+1])/5
    def ok(s,m): k=m-s.T0-1;return k[(k>1700)&(k<s.n-4500)]
    def controls(s,k,ban,seed=0,days=45,near=20):
        """k event indices; returns (len(k),near) matched random times"""
        rng=np.random.default_rng(seed);cum=np.r_[0,np.cumsum(ban)];out=np.zeros((len(k),near),int)
        for i,q in enumerate(k):
            day=(np.arange(-days,days+1)*1440)[:,None]+(np.arange(-15,16,5)+rng.integers(0,5))[None];c=(q+day).ravel();c=c[(c>1700)&(c<s.n-4500)]
            wd=lambda j:(((j+s.T0)//1440+4)%7+0)%7  # 0=Sunday
            we=np.isin(wd(c),(0,6))==np.isin(wd(q),(0,6));c=c[we&(cum[c+121]-cum[c-120]==0)&(np.abs(c-q)>1440)&(s.v[c]>0)]
            c=rng.permutation(c)[:120];d=np.abs(np.log(s.v[c]/s.v[q]));out[i]=c[np.argsort(d)[:near]]
        return out
def n1(px,k,C):
    f=lambda k,a,b:px.var(k,a,b)/px.v[k];B=f(k,-120,0)-f(C,-120,0).mean(1);A=f(k,0,120)-f(C,0,120).mean(1)
    w=(k+px.T0)//10080;D=(B-A)/24;e,s=clus(np.full(len(k),1/len(k)),D,w)
    rng=np.random.default_rng(1);g=pd.DataFrame(dict(w=w,B=B,A=A)).groupby('w').sum().values;bs=[];
    for _ in range(2000):x=g[rng.integers(0,len(g),len(g))].sum(0);bs.append(x[0]/(x[0]+x[1]))
    return dict(before=B.mean()/24,after=A.mean()/24,diff=e,se=s,p=pn(e/s),share=B.mean()/(B.mean()+A.mean()),share_lo=np.percentile(bs,2.5),share_hi=np.percentile(bs,97.5),n=len(k))
def ban(px,*ms):
    b=np.zeros(px.n);[np.add.at(b,px.ok(m),1) for m in ms];return b
def n3(px,m,H=(1440,),zmin=1,plant=0,entry=10):
    """moves -120..+10 around the second source; controls: same moves, no confirmed story in the 3 h before entry"""
    kn=px.ok(m)+entry;b=np.zeros(px.n);b[px.ok(m)]=1;cb=np.r_[0,np.cumsum(b)]
    kc=np.arange(1800,px.n-4500,30);kc=kc[cb[kc+1]-cb[kc-180]==0];lo,hi=kn.min()-90*1440,kn.max()+90*1440;kc=kc[(kc>=lo)&(kc<=hi)]
    def fr(k):
        mv=px.l[k]-px.l[k-130];sd=(px.v[k-10]*26)**.5;d=pd.DataFrame(dict(k=k,z=mv/sd,sd=sd));d=d[(d.z.abs()>=max(zmin,.01))].reset_index(drop=True)
        for q in H:d[f'f{q}']=np.sign(d.z)*(np.exp(px.l[d.k.values+q]-px.l[d.k.values])-1)
        d['hr']=((d.k+px.T0)%1440)/60;d['lz']=np.log(d.z.abs());d['ls']=np.log(d.sd);d['sg']=np.sign(d.z);d['wk']=(d.k+px.T0)//10080;return d
    N,K=fr(kn),fr(kc)
    if plant:
        for q in H:N[f'f{q}']+=plant
    out=np.full((len(N),5),-1);ck=K.k.values;kh,kl,ks,kg=(K[c].values for c in('hr','lz','ls','sg'))
    for i,r in enumerate(N[['k','hr','lz','ls','sg']].itertuples(index=False)):
        a,b_=np.searchsorted(ck,[r[0]-129600,r[0]+129600]);j=np.arange(a,b_);dh=np.abs(kh[j]-r[1]);j=j[(np.minimum(dh,24-dh)<=3)&(kg[j]==r[4])]
        if len(j)>=5: d=np.abs(kl[j]-r[2])/.4+np.abs(ks[j]-r[3])/.3;out[i]=j[np.argpartition(d,4)[:5]]
    return {q:diff(N,K,out,f'f{q}',N.wk.values,K.wk.values) for q in H}
def fake(seed,T0,n,plant=None):
    r=np.random.default_rng(seed);dv=np.exp(.4*np.repeat(np.convolve(r.normal(0,1,n//1440+20),np.ones(5)/5**.5,'same')[:n//1440+1],1440)[:n]);x=r.standard_t(4,n)/2**.5*.0007*dv
    if plant is not None:x[plant]+=r.choice([-1,1],len(plant))*.006
    return np.cumsum(x)
if __name__=='__main__':
    T0,l=btc();px=Px(T0,l);S=stories();Sb={c:stories(c) for c in(3,4,5)}
    if sys.argv[1]=='sim':
        R=[]
        for seed in range(8):
            for pl in(0,1):
                k0=px.ok(S.m.values);q=Px(T0,fake(seed,T0,len(l),(k0-20) if pl else None));k=q.ok(S.m.values);a=n1(q,k,q.controls(k,ban(q,S.m.values),near=20))
                b=n3(q,confirmed(),plant=.005*pl)[1440];R.append((pl,a['diff'],a['se'],a['p'],a['share'],b['est'],b['se'],b['p']))
        R=pd.DataFrame(R,columns='plant d1 se1 p1 share d3 se3 p3'.split());print(R.groupby('plant').agg(['mean']).round(3).to_string());print('pass',R.groupby('plant')[['p1','p3']].agg(lambda v:(v<.05).mean()),'sd',R.groupby('plant')[['d1','d3']].std().round(3));R.to_json('sim_t1.json')
    else:
        fl=lambda d:{k:float(v) for k,v in d.items()};res={};B=ban(px,Sb[4].m.values)
        fr=h[(h.prev<.4)&h.mkt&~h.price];rp=h[(h.prev>=.4)&h.mkt&~h.price];tk=h[(h.prev<.4)&h.mkt&h.price];rng=lambda d:d.sample(min(6000,len(d)),random_state=0).sort_values('t')
        sets=dict(main=Sb[4],like3=Sb[3],like5=Sb[5],since_sep22=Sb[4][Sb[4].t>'2022-09-22'],six_sources=stories(4,6),first_reports=rng(fr),repeats=rng(rp),price_talk=rng(tk))
        maps={}
        for nm,d in sets.items():
            k=np.unique(px.ok(d.m.values));C=px.controls(k,B if nm not in('first_reports','repeats','price_talk') else B,near=20)
            res['N1_'+nm]=fl(n1(px,k,C));print(nm,{a:round(float(b),4) for a,b in res['N1_'+nm].items()})
            w=np.exp(0);g=[-60,0,1,5,15,60,240,1440];mv=lambda k,x:px.l[k+x]-px.l[k-120]
            R,RC=mv(k,1440),mv(C,1440)
            cv=[float((mv(k,x)*R).sum()/(R**2).sum()) for x in g];cc=[float((mv(C,x)*RC).sum()/(RC**2).sum()) for x in g];tm=[(x+120)/1560 for x in g]
            ex=[float(((px.c1[k+x+1]-px.c1[k-119])/px.v[k]-((px.c1[C+x+1]-px.c1[C-119])/px.v[C]).mean(1)).mean()/288) for x in g]
            # size of the extra movement, raw per cent: root of extra variance from entry d to 60 min / 24 h
            rs=lambda a,b:float((px.var(k,a,b)-px.var(C,a,b).mean(1)*1).mean())
            maps[nm]=dict(grid=g,explained_news=cv,explained_random=cc,time=tm,extra_cum_days=ex,extra_share_day=ex[-1])
            maps[nm]['news_part_pct']={f'{a}->{b}':100*np.sign(rs(a,b))*abs(rs(a,b))**.5*.8 for a,b in((0,60),(1,60),(5,60),(10,60),(30,60),(0,1440),(10,1440),(60,1440))}
            pr={}
            for dl in(0,1,5,10,30,60):
                for H in(60,240,1440):
                    a=np.abs(np.expm1(px.l[k+dl+H]-px.l[k+dl])).mean()*100;c=np.abs(np.expm1(px.l[C+dl+H]-px.l[C+dl])).mean()*100
                    pr[f'{dl}_{H}']=dict(news=a,random=c,net_news=a-.2,acc_news=.5+.1/a,acc_random=.5+.1/c)
            maps[nm]['reader']=pr
        print(json.dumps({a:{q:([round(z,3) for z in v] if isinstance(v,list) else v) for q,v in b.items() if q!='reader'} for a,b in maps.items() if a in('main','first_reports','repeats','price_talk','six_sources')},indent=None))
        print(pd.DataFrame(maps['main']['reader']).T.round(3).to_string())
        for c in(4,3,5):
            r=n3(px,confirmed(c),(60,240,1440,4320)) 
            for q,v in r.items():res[f'N3_like{c}_{q}']=fl(v)
        for z in(0,2):res[f'N3_z{z}_1440']=fl(n3(px,confirmed(),zmin=z)[1440])
        cs=confirmed();res['N3_since_sep22']=fl(n3(px,cs[cs>27730080])[1440])
        for a,v in res.items():
            if a[:2]=='N3':print(a,v)
        json.dump(dict(tests=res,maps=maps),open('t1.json','w'),indent=1,default=float)
