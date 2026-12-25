"""C1: how much does the TRUE difference (new rule less MINT's rule) vary between markets, and what is the 90% range for ONE market like Bitcoin or gold?"""
import pickle,json,numpy as np,pandas as pd
W='/tmp/work/quant/';Z={}
for part in ('open','reserve'):
    for j in ('','_jump'):
        try:z=pickle.load(open(f'{W}timing_{part}{j}.pkl','rb'))[0]
        except FileNotFoundError:print('no',part,j);continue
        for k,v in z.items():
            if k[1:]==(1,'all'):
                for cl,mm in v.items():
                    for m,s in mm.items():Z.setdefault(k[0],{}).setdefault(cl,{})[m]=s
OWN={'BEHIND-HALF':(.0107,.0382),'Q2-JUMP':(-.183,.119),'Q6-HIGH':(-.297,.184),'GOLD-CALM':(-.0343,.133)}
rng=np.random.default_rng(8500010)
def one(s,ppy,B=300):
    A=s.values.astype(float);f=lambda S:(lambda n,x,xx,y,yy:np.sqrt(ppy)*(x/n/np.sqrt(np.maximum(xx/n-(x/n)**2,1e-18))-y/n/np.sqrt(np.maximum(yy/n-(y/n)**2,1e-18))))(*np.moveaxis(S,-1,0))
    v=f(A.sum(0));C=rng.multinomial(len(A),np.ones(len(A))/len(A),B);d=f(np.maximum(C@A,1e-12));return v,np.nanstd(d),A[:,0].sum()/ppy
for code in OWN:
    R=[]
    for cl,mm in Z[code].items():
        for m,s in mm.items():
            if s[0].sum()<500:continue
            v,e,y=one(s,365 if cl=='coins' else 252);R.append((cl.replace('ushares','shares'),m,v,e,y))
    d=pd.DataFrame(R,columns='cl m v e y'.split());d=d[np.isfinite(d.v)&(d.e>1e-6)]
    def tau(q):  # DerSimonian-Laird
        w=1/q.e**2;mu=(w*q.v).sum()/w.sum();Q=(w*(q.v-mu)**2).sum();c=w.sum()-(w**2).sum()/w.sum();return max(0,(Q-len(q)+1)/c)**.5
    out={}
    for cl,q in d.groupby('cl'):
        t=tau(q);w=1/(q.e**2+t**2);out[cl]=(round((w*q.v).sum()/w.sum(),3),'tau',round(t,3),'n',len(q),'better',round((q.v>0).mean(),2))
    cm=np.array([o[0] for o in out.values()]);t=tau(d);between=cm.std(ddof=1);print('##',code,'markets',len(d),'within-class/all tau %.3f'%t,'spread of class means %.3f'%between,out)
    fin=json.load(open(f'/home/user/mint/research/resolve153/teams/quant/entries/{code}.json'))['comparison'];g,se=fin['gain'],fin['se'];ov,oe=OWN[code]
    for nm,b in (('measured spread',max(t,between)),('registered .15',.15),('no spread',0.)):
        s=np.hypot(se,b);w1,w2=1/s**2,1/oe**2;m=(w1*g+w2*ov)/(w1+w2);e=(w1+w2)**-.5;print('   ',nm,'%.3f'%b,'other markets as evidence for one market: %.3f, 90%% range %.3f to %.3f'%(g,g-1.645*s,g+1.645*s),'| joined with MINT %.3f (%.3f) upper %.3f = %+.2f points'%(m,e,m+1.645*e,14*(m+1.645*e)))
