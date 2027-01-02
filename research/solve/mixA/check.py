from simA import *
h=Hist([(.14,.06)],seed=1,N=8000); y=h.cat.reshape(8000,10,365).sum(2)+.012; print('disaster bonds, one year in 100/50/20/10 and middle:',np.quantile(y,[.01,.02,.05,.1,.5]).round(3),'mean %.4f'%y.mean())
print('pair',h.pair.mean()*365,'month end (whole account)',h.me.mean()*365,'bad days per history',len(h.J)/8000,'failures a year',sum(k.sum() for k in h.keep)/8e4)
import glob; d=pd.concat(pd.read_csv(f) for f in glob.glob(OUT+'raw_redraw_?.csv')); d['fall']=d[['fall_med','fall_avg']].max(axis=1); d['yr']=d[['yrs_med','yrs_avg']].max(axis=1); print(d[['seed','plan','fall','yr']].round(1).to_string())
