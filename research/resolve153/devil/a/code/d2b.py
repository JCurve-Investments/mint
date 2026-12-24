from d2_cash import *
i=(hg==0); 
for y0 in (2018,2021,2022,2023,2024): k=(ix.year==y0)&i&(hg.shift(1)==0)&(hg.shift(-1)==0); print(y0,"gold flat days",k.sum(),"gold half earned %/y",round(36500*X.gold[k].mean(),2),"bills less .25",round(36500*tb[k].mean(),2))
M=X.best; r7=F.rolling(7).mean().shift(1)
J=lambda f:M-.5*X.carry+.5*hb*.03/365-.5*hb*F.fillna(.08/365)*f+.5*(.75*F.fillna(.08/365)*f-.01/365)
for f in (LOW,.62,1.):
    on=((.75*f*r7*365-.01)>tb*365).where(pd.Series(ix.dayofweek==0,ix)).ffill().fillna(False).astype(bool); fr=1-hb; tr=(on.astype(float)*fr*.75).diff().abs().fillna(0)
    for cost in (.0006,.0027): v=M-.5*X.carry+.5*hb*.03/365+.5*np.where(on,.75*fr*F.fillna(0)*f-fr*.01/365,fr*tb)-.5*turn*.0006-.5*tr*cost; v=pd.Series(v,ix); print(f, "carry-leg cost",cost,"vs same-funding one book 2020-25",gain(v,J(f)),"| 2022-25",gain(v,J(f),"2022-01-01"),"| vs recorded",gain(v,M))
