src=open('/home/user/mint/research/fundamental/info/code/extra.py').read(); exec(src[:src.index("T=bb();")].replace("W=('2015","W=('2015")); 
q=lambda x:x[W[0]:W[1]].mean()/x[W[0]:W[1]].std()*252**.5
Y={k:show(*bb(**v),*W) for k,v in {'3+3':dict(pre=3,post=3),'10+5':dict(pre=10),'5+10':dict(post=10)}.items()}
N=[]
for _ in range(1000):
    L=[book(pos(bx.index,(lambda a:a+gg.integers(-10,11,len(a)))(loc(bx.index,dates(t))),pre=0),bx,.001)[1] for t in('10-Year','30-Year')]; N.append(q(sum(L)/2))
r=q(bb(pre=0)[1]); Y['after_leg']=dict(sr=r,false_mean=float(np.mean(N)),false_sd=float(np.std(N)),share_beaten=float((np.array(N)<r).mean()))
print(json.dumps(b.clean(Y),indent=0)); json.dump(b.clean(Y),open('/home/user/mint/research/fundamental/info/results_x4.json','w'),indent=1)
