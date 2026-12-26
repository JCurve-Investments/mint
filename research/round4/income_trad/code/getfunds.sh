F=/tmp/e8/raw/r4_income_trad/funds
for t in $(cat $(dirname $0)/fundlist.txt); do [ -s $F/$t.json ] && continue
c=$(curl -s -m 30 -o $F/$t.tmp -w "%{http_code}" -A "Mozilla/5.0" "https://query1.finance.yahoo.com/v8/finance/chart/$t?period1=1072915200&period2=1751241600&interval=1d&events=div")
[ $c = 429 ] && { echo "429 at $t: stop"; rm $F/$t.tmp; break; }
if [ $c = 200 ]; then mv $F/$t.tmp $F/$t.json; else mv $F/$t.tmp $F/$t.none; echo "$t $c"; fi; sleep 7; done; ls $F | wc -l
