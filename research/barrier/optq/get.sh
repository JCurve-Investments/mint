# one year of one market: download, cut at 30 June 2025 on arrival, keep only 20 to 45 days to expiry
t=$1; y=$2; f=/tmp/opt/$t.$y; B=https://raw.githubusercontent.com/anahatsingh-ui/options-dataset-hist/main
if [ $y = U ]; then curl -s -f -m 100 -o $f.raw $B/$t/underlying_prices.parquet || { echo fail $t $y; exit; }; else [ -s $f.ok ] && exit; curl -s -f -m 280 -o $f.raw $B/$t/options_$y.parquet || { echo fail $t $y; exit; }; fi
python3 -I - $f.raw $f.ok $y <<'P'
import sys,pandas as pd
d=pd.read_parquet(sys.argv[1]) if sys.argv[3]=='U' else pd.read_parquet(sys.argv[1],columns=['date','expiration','strike','type','bid','ask','implied_volatility'],filters=[('date','<=','2025-06-30')])
if sys.argv[3]=='U':
    c=[x for x in d.columns if 'date' in x.lower()]; d=d[d[c[0]].astype(str)<='2025-06-30'] if c else d[d.index.astype(str)<='2025-06-30']
else:
    d['date']=pd.to_datetime(d.date); d['expiration']=pd.to_datetime(d.expiration); n=(d.expiration-d.date).dt.days; d=d[(n>=20)&(n<=45)]
d.to_parquet(sys.argv[2]); print(sys.argv[2],len(d),flush=True)
P
rm -f $f.raw
