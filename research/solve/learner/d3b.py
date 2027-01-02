from d3a import *
BK={'mixed 12':draw(kd,nm,LV,60,12,1)}
for k in FAM: I=[i for i in range(len(nm)) if kd[i]==k]; BK[k+' 12']=[np.array(I)[b] for b in draw([k]*len(I),I,LV,40,12,2)]
for lab,B in BK.items():
    R={}
    for b in B:
        st=(LV[b].sum(0)>=3); i0=int(np.argmax(st))+522; n=lambda o:o[0]-o[1]; base=n(book(b,freeze=0))
        for norm,l in((1,'shares only'),(2,'shares + book swing'),(3,'book swing only')):
            fz=n(book(b,hl=100000,freeze=500,norm=norm)); R.setdefault(l+': frozen - none',[]).append(gain(fz,base,i0))
            for hl in(20,60,250): o=n(book(b,hl,.5,norm=norm)); R.setdefault(f'{l}: learn {hl} - none',[]).append(gain(o,base,i0)); R.setdefault(f'{l}: learn {hl} - frozen',[]).append(gain(o,fz,i0))
    print('\n==',lab); [print(f'   {k:36s} %+.3f (%.3f)'%est(v)) for k,v in R.items()]; sys.stdout.flush()
