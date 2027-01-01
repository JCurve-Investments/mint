set -e
mkdir -p /tmp/rt5/obm /tmp/rt5/cm; B=https://raw.githubusercontent.com/diegorllanos/open-bitcoin-metrics/main/metrics
cut_(){ awk -F, 'NR==1||substr($1,1,10)<"2025-07-01"'; }
for m in spent_value_ge365d_btc spent_value_lt155d_btc spent_value_ge155d_btc spent_value_btc supply_btc issuance_btc spent_value_age_band_btc cdd_btcxdays tx_count; do curl -sSfm 100 $B/obm_${m}_daily/obm_${m}_daily.csv | cut_ > /tmp/rt5/obm/$m.csv || echo FAIL $m; sleep 1; done
curl -sSfm 100 https://raw.githubusercontent.com/coinmetrics/data/master/csv/btc.csv | cut_ > /tmp/rt5/cm/btc.csv
wc -l /tmp/rt5/obm/* /tmp/rt5/cm/*; for f in /tmp/rt5/obm/*; do head -1 $f|cut -c1-200; tail -n1 $f|cut -c1-200; done; tail -n1 /tmp/rt5/cm/btc.csv | cut -c1-60
