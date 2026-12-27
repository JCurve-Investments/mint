from own import *
M,I,X0=real(); END=RD<=pd.Timestamp('2025-06-26'); c=M.ir; P=M.p[::24]; mv=P[1:]/P[:-1]-1
R={}; Hs={}
for v in '2346':
    ca={}
    for k,s in ({'base':{}}|CAND).items():
        if v=='2' and k in('B3','B4'): continue
        R[v,k],Hs[v,k]=one3(M,X0,v,s,ca)
def rival(v,k,on):
    y=R[v,'base']; x=R[v,k]; u=(x-c)[on].std()/(y-c)[on].std(); return x-(c+u*(y-c))      # daily advantage over the same version at equal swing
on15=(RD>='2015-10-01')&END; on20=(RD>='2020-01-01')&END; YR=36500
def ci(d,L=91,n=4000,seed=5): ix=eng.cb(len(d),n,L,seed); return d[ix].mean(1)*YR
print('== advantage at equal swing, points a year, 91-day blocks; leave-outs')
yr=RD.year.values
w=Hs['3','base']; g=50*w*mv; q=np.diff(np.r_[0,(w>0).astype(int),0]); ep=[(a,b,g[a:b].sum()) for a,b in zip(np.flatnonzero(q==1),np.flatnonzero(q==-1)) if a>=np.flatnonzero(on15)[0]]; ep=sorted(ep,key=lambda e:-e[2])
def tr(n):
    m=np.zeros(len(RD),bool)
    for a,b,_ in ep[:n]: m[a:b]=1
    return m
for v,k in(('3','A2'),('3','A3'),('3','A4'),('3','F1'),('6','A2'),('6','A3')):
    d=rival(v,k,on15); o=[]
    for l,m in(('since 2015',on15),('since 2020',on20),('2015-19',on15&~on20),('without 2020',on15&(yr!=2020)),('without 2021',on15&(yr!=2021)),('without 2020-21',on15&(yr!=2020)&(yr!=2021)),('without best 3 trades',on15&~tr(3)),('without best 5',on15&~tr(5))):
        z=d[m]; b=ci(z); o.append(f'{l} {z.mean()*YR:+.2f} ({b.std():.2f}) p={np.mean(b-z.mean()*YR>=z.mean()*YR):.2f}')
    print(v,k,' | '.join(o)); print('    by year',{int(y):round(d[on15&(yr==y)].mean()*YR,1) for y in range(2016,2026)}, 'best 5 days share', np.round(np.sort(d[on15])[-5:].sum()*100,1),'of total',round(d[on15].sum()*100,1))
print('== whole family: largest t among all candidates and versions, chance under no advantage')
for l,on in(('2015',on15),('2020',on20)):
    K=[(v,k) for v,k in R if k not in('base','shield','B3','B4') and not(v=='2' and k=='B5')]; D=np.array([rival(v,k,on)[on] for v,k in K]); ix=eng.cb(on.sum(),2000,91,7); Dm=D.mean(1); BB=np.array([d[ix].mean(1) for d in D]); se=BB.std(1); t=Dm/se; tm=((BB-Dm[:,None])/se[:,None]).max(0); o=np.argsort(-t)[:6]
    print(l,len(K),'tested; median largest t by chance',np.round(np.median(tm),2),'top:',[(K[i],round(t[i],2),'single p',round(np.mean(((BB[i]-Dm[i])/se[i])>=t[i]),3),'family p',round((tm>=t[i]).mean(),2)) for i in o]); 
    for q in(('3','A2'),('3','A4'),('6','A3')): i=K.index(q); print('   ',q,round(t[i],2),'family p',round((tm>=t[i]).mean(),2))
print('== 76 start months: how often would a rule without any advantage win in ALL of them?')
S=pd.date_range('2015-10-01','2022-01-01',freq='MS'); i0=[int(np.flatnonzero(RD>=s)[0]) for s in S]; e=int(np.flatnonzero(END)[-1])+1
for v,k in(('3','A2'),('3','A4'),('6','A3')):
    d=rival(v,k,on15)[i0[0]:e]; j=np.array(i0)-i0[0]; real_=np.array([d[a:].mean() for a in j]); z=d-d.mean(); ix=eng.cb(len(d),3000,91,3); Z=z[ix]; C=np.c_[np.cumsum(Z[:,::-1],1)[:,::-1]]; T=C[:,j]/(len(d)-j); s=(T>0).mean(1); X=np.corrcoef(T.T); lam=np.linalg.eigvalsh(X); print(v,k,'real share',(real_>0).mean(),'chance of 76 of 76 with no advantage',round((s==1).mean(),2),'share>=90%',round((s>=.9).mean(),2),'independent starts worth',round(lam.sum()**2/(lam**2).sum(),1))
print('== worst fall: chance that the version falls less than the equal-swing rival by as much')
for v,k in(('3','A2'),('3','A4'),('6','A2'),('6','A3')):
    for l,on in(('2015',on15),('2020',on20)):
        y=R[v,'base'][on]; x=R[v,k][on]; cc=c[on]; u=(x-cc).std()/(y-cc).std(); r=cc+u*(y-cc); ix=eng.cb(on.sum(),1500,91,9); a=fall(x[ix])-fall(r[ix]); print(v,k,l,'fall',round(float(fall(x)),2),'rival',round(float(fall(r)),2),'redrawn difference middle',round(np.median(a),2),'10-90%',np.quantile(a,[.1,.9]).round(2),'share smaller',(a<0).mean().round(2))
