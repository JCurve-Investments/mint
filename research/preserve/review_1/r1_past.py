from own import *
M,I,X0=real(); END=RD<=pd.Timestamp('2025-06-26')
for n in MODE:
    s={} if n=='base' else CAND[n]; wb,_=btc3(M,**{k:v for k,v in s.items()}); mine=tranche(M,n); print(n,'holding: largest gap',np.abs(wb-mine)[1:].max().round(6), 'mean',wb.mean().round(4),mine.mean().round(4))
    r,w=core(M,I,n); z=one3(M,X0,'3',s,{})[0]
    print('   CORE largest daily gap',np.abs(r-z).max(),[(str(y),round(float(cagr(r[(RD>=y)&END])),2),round(float(fall(r[(RD>=y)&END])),2)) for y in('2015-10-01','2020-01-01')])
