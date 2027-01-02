cd /tmp/me_dl
for s in DGS1 DGS2 DGS3 DGS5 DGS7 DGS10 DGS20 DGS30 DTB3 DAAA DBAA; do curl -sS -m 90 "https://fred.stlouisfed.org/graph/fredgraph.csv?id=$s&cosd=1954-01-01&coed=2025-06-30" -o $s.csv; done
curl -sS -m 200 "https://www.federalreserve.gov/data/yield-curve-tables/feds200628.csv" -o gsw_raw.csv
head -1 gsw_raw.csv; awk -F, '/^(19|20)/{if($1<="2025-06-30")print;next}/^Date/{print}' gsw_raw.csv > gsw.csv; rm gsw_raw.csv
for t in TLT IEF IEI SHY VUSTX VFITX ; do curl -sS -m 60 -A "Mozilla/5.0" "https://query1.finance.yahoo.com/v8/finance/chart/$t?period1=315532800&period2=1751241600&interval=1d&events=div" -o y_$t.json; done; wc -c *
