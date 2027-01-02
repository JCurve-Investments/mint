# sh get.sh : all lengths 4 to 430 days, strikes .5 to 1.5 of the close, cut at 30 June 2025 on arrival. One file at a time.
B=https://raw.githubusercontent.com/anahatsingh-ui/options-dataset-hist/main
for y in $(seq 2008 2025); do for t in spy iwm qqq; do f=/tmp/optfull/$t.$y; [ -s $f.ok ] && continue; [ $t = qqq ] && [ $y -lt 2011 ] && continue
curl -s -f -m 280 -o $f.raw $B/$t/options_$y.parquet || { echo fail $t $y; continue; }
python3 -I - $f.raw $f.ok $t <<'P'
import sys,pandas as pd,numpy as np
U=pd.read_parquet(f'/tmp/opt/{sys.argv[3]}.U.ok'); S=pd.Series(U.close.astype(float).values,pd.to_datetime(U.date)); S=S[~S.index.duplicated()]
d=pd.read_parquet(sys.argv[1],columns=['date','expiration','strike','type','bid','ask'],filters=[('date','<=','2025-06-30')])
d['date']=pd.to_datetime(d.date); d['expiration']=pd.to_datetime(d.expiration); n=(d.expiration-d.date).dt.days; x=d.strike.astype(float)/d.date.map(S); d=d[(n>=0)&(n<=430)&(x>.5)&(x<1.5)].copy()
d['call']=(d.type=='call'); d=d.drop(columns='type'); 
for c in('strike','bid','ask'): d[c]=d[c].astype('float32')
d.to_parquet(sys.argv[2]); print(sys.argv[3],sys.argv[2][-7:],len(d),flush=True)
P
rm -f $f.raw; done; done
