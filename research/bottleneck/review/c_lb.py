from own import *
W={w:load(w) for w in 'bef'}
def s(w,K):return round(1e3*pool(W[w],K,skip=0 if w=='b' else 1),1)
Ks=[10,15,18,19,20,21,22,23,25,30,35,42,50,55,60,63,66,70,80,90,105,120,126,132,150,180,210,240,246,252,258,260,280,330]
for w in 'fbe':print(w,'single x1000',{k:s(w,(k,)) for k in Ks},flush=True)
sets=[(21,63,126,252),(20,60,120,240),(22,66,132,264),(18,55,110,220),(20,60,120,250),(25,70,140,260),(19,58,120,245),(30,42,90,180),(30,90,180,365),(30,91,182,365),(10,42,90,180),(35,50,100,200),(40,80,160,320),(15,45,100,200)]
for w in 'fbe':print(w,{str(k):s(w,k) for k in sets},flush=True)
rg=np.random.default_rng(3);o=[pool(W['f'],tuple(int(rg.integers(a,b)) for a,b in((12,40),(41,95),(96,200),(201,330)))) for _ in range(40)];print('random sets f',np.mean(o),np.std(o),np.mean(np.array(o)>=.01705),max(o))
