"""New histories: gain by ruler, other sets of lengths, no-trend worlds, and where the gain comes from"""
import pickle,numpy as np,pandas as pd,sys
KG=np.r_[np.arange(.5,1.31,.05)]
def fl(r): e=np.cumprod(1+np.asarray(r,'f8'),-1); return 100*np.max(1-e/np.maximum(np.maximum.accumulate(e,-1),1),-1)
def cg(r): return 100*np.expm1(np.log1p(np.asarray(r,'f8')).mean(-1)*365)
def stat(r,ir): return cg(r),fl(r),100*(r-ir).std()*365**.5
def se(x): return x.std(ddof=1)/len(x)**.5
def gains(O,cands,base,names=None):
    """per world, per candidate: return less that of the base's own size with the same typical fall / the same mean swing; also the size used"""
    out=[]; W=list(dict.fromkeys(o['w'] for o in O))
    for w in W:
        H=[o for o in O if o['w']==w]; g=[]; C={c:[] for c in cands}
        for o in H:
            ir=o['ir'].astype('f8'); x=o['q'][base][0].astype('f8'); K=np.array([ir+k*(x-ir)-max(k-1,0)*.015/365 for k in KG]); g.append((cg(K),fl(K),100*(x-ir).std()*365**.5*KG))
            for c in cands: C[c].append(stat(o['q'][c][0].astype('f8'),ir))
        g=np.array(g); R=g[:,0].mean(0); F=np.median(g[:,1],0); S=g[:,2].mean(0)
        for c in cands:
            a=np.array(C[c]); f=np.median(a[:,1]); s=a[:,2].mean(); out.append(dict(w=w,c=c,fall=a[:,0].mean()-np.interp(f,F,R),swing=a[:,0].mean()-np.interp(s,S,R),kf=np.interp(f,F,KG),ks=np.interp(s,S,KG),raw=a[:,0].mean()-R[10],df=f-F[10]))
    return pd.DataFrame(out)
def show(G,t):
    print('##',t)
    for c,g in G.groupby('c',sort=False):
        s=g[g.w.str[0]!='o']; o=g[g.w.str[0]=='o']; print(f'{c:14s} same fall {s.fall.mean():+.2f} ({se(s.fall):.2f}) {int((s.fall>0).sum())}/{len(s)} ord {o.fall.mean():+.2f} | same swing {s.swing.mean():+.2f} ({se(s.swing):.2f}) ord {o.swing.mean():+.2f} | return {s.raw.mean():+.2f} fall {s.df.mean():+.2f} size of rival {s.kf.mean():.3f}/{s.ks.mean():.3f}')
if __name__=='__main__':
    m=sys.argv[1]
    if m=='more':
        O=pickle.load(open('/tmp/fu_r2_more.pkl','rb')); P=pickle.load(open('/tmp/fu_r2_parts.pkl','rb')); O=O+[dict(w=o['w'],h=o['h'],ir=o['ir'],q={k:o['q'][k] for k in('X1','E1')}) for o in P]; del P
        G=gains(O,['E1'],'X1'); show(G,f'E1 on {len(O)//28} never-run histories a world'); print(G.set_index('w').fall.round(2).to_dict())
        for q in range(3): show(gains([o for o in O if o['h']%3==q],['E1'],'X1'),'mechanism '+'SNT'[q])
    if m=='walk':
        O=pickle.load(open('/tmp/fu_r2_walk.pkl','rb'))
        for k in('gbm0','gbm40','flip0','flip40'):
            c=[f'{k}:E1']+([f'{k}:H5',f'{k}:L10-30'] if k[-2:]!='40' else []); show(gains(O,c,f'{k}:X1'),k+' with costs'); show(gains(O,[f'{k}:E1free'],f'{k}:X1free'),k+' without costs')
            r=np.array([[cg(o['q'][f'{k}:{z}'][0])-cg(o['ir']) for z in('X1','E1')]+[o['q'][f'{k}:{z}'][2] for z in('X1','E1')] for o in O]); print('   return over T-bills X1, E1; cost X1, E1:',r.mean(0).round(2))
    if m=='parts':
        O=pickle.load(open('/tmp/fu_r2_parts.pkl','rb')); c=[k for k in O[0]['q'] if k not in('X1','X1free','E1free')]; G=gains(O,c,'X1'); show(G,'sets of lengths, 60 new histories a world'); show(gains(O,['E1free'],'X1free'),'without any trading cost')
        p=G.pivot(index='w',columns='c',values='fall'); q=G.pivot(index='w',columns='c',values='swing'); 
        for n,z in(('fall',p),('swing',q)):
            z=z[z.index.str[0]!='o']; one=(z.S20+z.S25+0+z.S35+z.S40)/5; d=z.E1-one; print(f'{n}: mean of the five single lengths {one.mean():+.2f} ({se(one):.2f}); averaging them adds {d.mean():+.2f} ({se(d):.2f})')
            for a in('L10-30','L30-50','L15-60','L28-32','H5','D5'): d=z.E1-z[a]; print(f'   E1 less {a} {d.mean():+.2f} ({se(d):.2f})')
        # where it comes from
        KF=G[G.c=='E1'].set_index('w'); T=[]
        for o in O:
            hx=o['q']['X1'][1].astype('f8'); he=o['q']['E1'][1].astype('f8'); b=o['b'].astype('f8'); n=len(b); on=(hx>1e-3).astype(int); d=np.diff(np.r_[0,on,0]); A=np.flatnonzero(d==1); B=np.flatnonzero(d==-1); cl=np.full(n,0)      # 0 X1 flat
            for i,j in zip(A,B): cl[i:j]=1 if j-i<=10 else 3; 
            for i,j in zip(A,B):
                if j-i>10: cl[i:i+10]=2
            eo=he>1e-3; near=np.zeros(n,int)
            for i in A: near[max(i-15,0):i]=1
            for j in B: near[j:min(j+15,n)]=np.where(near[j:min(j+15,n)]==1,3,2)
            cl=np.where((cl==0)&(near==1),4,np.where((cl==0)&(near==2),5,np.where((cl==0)&(near==3),6,cl)))
            for ru in('kf','ks'):
                k=KF.loc[o['w'],ru]; y=100*365/n*(he-k*hx)*b; ex=(o['q']['E1'][0].astype('f8')-o['ir'])-k*(o['q']['X1'][0].astype('f8')-o['ir']); r=dict(w=o['w'],ru=ru,total=100*365*ex.mean(),cost=-(o['q']['E1'][2]-k*o['q']['X1'][2]),level=100*365*(he.mean()-k*hx.mean())*b.mean(),bit=y.sum())
                for c_,l in enumerate(('flat, far','false start (X1 up to 10 days)','first 10 days of longer holds','later days of longer holds','15 days before X1 buys','15 days after X1 sells','between two close X1 holds')): r[l]=y[cl==c_].sum()
                r|=dict(meanX=hx.mean(),meanE=he.mean(),sqX=(hx**2).mean(),sqE=(he**2).mean(),turnX=np.abs(np.diff(hx)).sum()*365/n,turnE=np.abs(np.diff(he)).sum()*365/n,entriesX=len(A)*365/n,short=np.mean(B-A<=10) if len(A) else np.nan); T.append(r)
        T=pd.DataFrame(T); Z=T.groupby(['ru','w']).mean().reset_index(); Z=Z[Z.w.str[0]!='o']
        for ru,z in Z.groupby('ru'):
            z=z.drop(columns=['ru','w']); print('## parts, arithmetic points a year,',dict(kf='same typical fall',ks='same swing')[ru]); print(pd.DataFrame(dict(mean=z.mean(),err=z.std()/26**.5)).round(3).to_string())
