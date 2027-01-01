# how the June 2022 files were reached (public upstream repository, its own pull request reference)
git clone -q --bare --filter=blob:none https://github.com/coinmetrics/data.git /tmp/rt5/cmrepo; cd /tmp/rt5/cmrepo; git fetch -q --filter=blob:none origin '+refs/pull/*:refs/pull/*'; mkdir -p ../old
for a in btc ltc doge bch bsv btg dash dcr dgb vtc zec etc eth xrp xvg ada xlm; do git show refs/pull/3/head:csv/$a.csv > ../old/$a.csv; done
