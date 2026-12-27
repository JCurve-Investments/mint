from t2 import *
D={}
for s in S: x=frame(s)['2022-01-01':];D[s]=x
x=D['SOL'];print((100*x.f).nsmallest(12).round(2).to_string());print('SOL funding sum Nov 2022 %',100*x.f['2022-11'].sum(),'mean ex-Nov',36500*x.f[(x.index<'2022-11-01')|(x.index>'2022-12-31')].mean())
for s in S:
    f=36500*D[s].f;b=(100*(D[s].pc/D[s].sc-1));print(s,'median funding %.1f'%f.median(),'share of funding lost in worst 5 days %.0f'%(100*D[s].f.nsmallest(5).sum()),'by year',f.groupby(f.index.year).mean().round(1).to_dict(),'basis low %.2f'%b.min())
