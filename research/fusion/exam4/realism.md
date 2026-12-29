# Hidden bank 4: realism
Price shape only. No result of any trading version was printed or read while building. Version 6 was run for finiteness alone (pass).
Tuned on o1 with one seed; the seed was then changed and all numbers below come from the new seed, with no tuning after it.
Real numbers: three-year spans, 2016 to June 2025. They overlap; in truth there are about three.
## o1 against the real past (300 histories a mechanism, medians by mechanism)
```
                         real full      lo     med      hi       S       N      T  all med  1in10   9in10  real mean    mean
swing %                      69.79   49.55   76.36   88.85   69.86   83.69  65.71    72.29  60.88   88.65      72.45   73.71
kurtosis                     14.21    2.88    4.42   27.58    4.19    2.97   3.22     3.46   2.07    5.96      12.41    3.82
worst day %                 -39.50  -39.50  -19.50  -14.15  -16.79  -20.49 -16.84   -18.06 -24.72  -13.29     -27.44  -18.60
best day %                   27.20   11.88   19.54   27.20   21.63   22.38  18.83    21.35  16.27   25.83      20.06   21.10
days beyond 10%, a year       8.72    2.34    9.69   16.71    8.36   13.70   6.02     9.02   4.01   16.71       9.83    9.90
memory 1-20                   0.14    0.04    0.09    0.18    0.10    0.05   0.08     0.08   0.03    0.14       0.10    0.08
memory 40-60                  0.08    0.01    0.04    0.12    0.03    0.02   0.04     0.03  -0.00    0.09       0.05    0.04
link of moves, lag 1         -0.05   -0.11   -0.04   -0.01   -0.03   -0.02  -0.01    -0.02  -0.08    0.04      -0.05   -0.02
variance ratio 30             1.14    0.93    1.11    1.31    1.15    1.05   1.16     1.12   0.77    1.61       1.12    1.17
hold pace %/y (log)          59.86    2.23   41.12   95.82   39.08   38.05  38.83    38.86  -4.67   86.78      44.63   40.40
signal on %                  58.84   49.82   55.04   63.10   55.08   55.17  57.97    56.00  48.34   64.11      55.63   56.19
pace on %                   123.50   48.18  133.30  179.94  101.40  101.52  81.79    94.14  22.54  169.40     122.22   95.71
pace off %                   27.78  -41.01    3.54   90.70   19.11   38.68  29.85    27.89 -52.77  123.88       7.60   33.81
on above 200 %              149.16   79.01  151.56  225.17   98.25  112.68  78.95    94.08  11.96  185.53     154.19   97.24
on under 200 %               28.34 -174.47   38.31  308.56  118.88   54.83  94.16    88.46 -57.64  285.81      40.28  102.48
share on&under %             12.50    9.16   15.57   19.05   11.49   12.55  10.99    11.63   6.41   17.22      15.39   11.76
above 200 %                  64.87   49.18   54.76   69.87   61.03   56.73  62.91    60.71  44.87   75.37      56.21   60.21
trend Sharpe                  1.45    0.66    1.40    2.01    1.09    0.88   0.97     0.97   0.23    1.81       1.35    1.00
entries a year               13.16    9.89   11.58   14.13   10.45   11.30  11.02    11.02   7.91   14.13      11.67   11.02
up leg days                  77.50   28.00   76.00  478.00   74.00   53.00  80.00    68.00  35.00  140.00     104.63   80.58
down leg days               -41.00 -207.00  -62.50  -30.00  -55.75  -44.50 -54.00   -52.00 -99.55  -28.00     -76.74  -58.79
leg spread (sd/mean)          1.02    0.44    0.79    0.98    0.75    0.86   0.81     0.81   0.57    1.14       0.78    0.83
weekly gold link              0.15   -0.04    0.16    0.27    0.16    0.17   0.18     0.17   0.00    0.32       0.15    0.16
gold pace % (log)            10.62   -2.17    8.96   19.45    9.82   10.72   9.17     9.95  -6.00   25.55       8.20   10.06
gold swing %                 14.48   10.42   14.37   16.39   13.95   13.98  14.09    14.01  11.39   17.28      14.03   14.23
hour kurtosis                35.50   11.96   22.14   58.22   14.09   24.64  13.47    16.47  10.10   29.60      29.77   18.45
pace days 1-10               21.41  -66.79   11.85   75.59   49.72   19.57  58.12    46.92 -84.97  181.75      11.52   45.47
pace days 11-40             135.05   32.78  128.34  204.18   86.43   74.35  71.62    75.50 -32.40  192.53     127.78   79.85
pace days 41+               145.61  -34.61  183.93  268.30   60.29  113.70  62.16    70.97 -99.80  215.41     158.82   61.40
VR 7                          1.00    0.93    1.01    1.07    0.98    0.95   1.02     0.98   0.84    1.18       1.01    1.00
VR 90                         1.36    0.86    1.32    1.86    1.19    1.22   1.17     1.19   0.66    2.10       1.34    1.30
leg p10                       9.50    6.00    9.00   19.50    8.00    9.00   9.40     8.90   5.60   14.60       9.78    9.57
leg p50                      38.00   20.00   31.00   49.50   31.75   30.50  30.00    30.50  22.00   42.00      32.85   31.69
leg p90                     126.90   61.00   81.20  178.30   92.00   93.40  94.15    93.55  68.70  129.51      95.49   96.99
funding %                    13.00     NaN     NaN     NaN   10.43   10.60  10.44    10.46   6.75   16.85        NaN   11.26
crash book %/y                7.66     NaN     NaN     NaN    4.12    6.72   3.48     4.66   1.92    9.82        NaN    5.43
crash book worst day %       -0.29     NaN     NaN     NaN   -0.27   -0.27  -0.29    -0.27  -0.29   -0.15        NaN   -0.26
```
## All worlds (30 histories each; medians; "deepest" is the worst day of all 30)
```
     btc %/y  btc fall %  swing %  worst day %  best day %  VR30  leg p10  leg p50  leg p90  gold %/y  gold link  funding %  crash book %/y  cost x  late %  deepest
f01    193.7        63.0     73.9        -18.6        21.0   1.3      9.1     33.5     92.3       8.9        0.2       12.1             4.2     1.0     0.0    -32.3
f02     31.3        55.8     49.4        -12.7        14.9   1.1      8.1     30.5     96.1       7.3        0.2        7.4             2.0     1.0     0.0    -25.6
f03    -27.5        86.6     68.5        -17.6        19.9   1.2      9.8     32.8    100.9       9.8        0.2        5.9             4.4     1.0     0.0    -27.0
f04    -22.9        72.9     45.0        -12.9        12.8   1.1      8.7     30.8     92.2       4.8        0.2        6.5             1.9     1.0     0.0    -23.6
f05     -1.6        62.2     53.6        -14.4        16.4   0.7      8.1     25.5     81.8       4.4        0.2        9.3             2.6     1.0     0.0    -27.9
f06     17.5        79.4     82.8        -26.0        23.1   1.5      9.6     27.5     73.4       3.1        0.2        9.4             5.0     1.0     0.0    -34.8
f07     20.5        74.9     78.7        -25.0        22.9   0.9      7.6     26.0    101.2      11.6        0.2        8.6             4.3     1.0     0.3    -45.3
f08     24.8        81.8     87.3        -18.7        37.1   1.3      9.0     34.8    104.4       5.8        0.2       10.0             5.6     1.0     0.0    -28.4
f09     22.8        75.5     81.1        -21.3        24.2   1.9     10.3     32.0     80.1      12.2        0.2       11.9             4.9     1.0     0.0    -33.7
f10      8.6        74.9     87.0        -32.0        22.3   1.4     10.0     32.0     85.8      15.3        0.2       10.2            -1.8     1.0     0.0    -36.4
f11     14.1        88.6    114.9        -28.1        28.8   1.0      8.1     28.0     79.8       6.3        0.1       12.2             9.7     1.0     0.0    -38.9
f12     13.9        65.7     65.0        -26.0        18.0   1.0      8.0     32.5    111.9       8.3        0.1        7.3             0.6     1.1     1.1    -47.4
f13     -4.2        57.3     70.2        -18.8        21.0   0.6      8.0     25.0     69.8      11.8        0.2        9.9             5.6     1.0     0.0    -27.0
f14     30.6        81.2     84.6        -22.6        25.8   1.1      7.1     27.2     93.2       9.5        0.1        9.6             9.1     1.0     0.0    -32.7
f15    100.7        58.1     71.9        -18.9        20.2   1.0      8.9     29.8     86.5      -7.8       -0.1       11.0             4.5     1.0     0.0    -28.6
f16    -19.0        80.7     72.4        -17.5        21.8   1.1      8.0     29.8     86.1      20.4       -0.0        4.8             5.6     1.0     0.0    -30.5
f17    111.4        62.5     70.3        -16.7        21.5   1.2      9.2     28.8    101.7      23.1        0.3       11.3             3.9     1.0     0.0    -28.7
f18      1.5        78.7     76.5        -25.3        22.5   1.0      9.0     31.0     90.3       6.2        0.3        9.9             2.4     1.0     0.4    -40.4
f19     -1.1        76.0     75.5        -19.3        21.9   1.0      8.3     29.0     97.0      12.3        0.1       10.8             5.0     1.0     0.0    -33.0
f20     27.3        73.5     75.2        -18.4        21.6   1.1      9.6     31.5     88.4      10.9        0.2       -9.1             4.7     1.0     0.0    -23.9
f21     21.9        69.3     72.7        -19.8        22.4   1.2      7.9     30.8     83.5      10.3        0.2       10.7             5.4     2.9     0.0    -30.2
f22     14.2        82.7     76.7        -21.4        23.3   1.2      8.6     30.5     91.3      10.2        0.2       10.6             0.5     1.6     9.4    -28.8
f23      5.7        74.9     75.5        -21.9        21.4   1.1      7.8     30.5     93.7       7.0        0.1       10.5            -1.6     1.0     0.7    -34.9
f24      4.2        83.0     84.1        -22.4        33.4   1.0      7.6     29.2     87.2      12.3        0.1        5.9             4.3     1.0     0.0    -31.6
f25      3.9        78.5     71.2        -18.1        21.2   1.1      8.1     32.2     95.5       8.1        0.2        9.5             4.5     1.0    12.0    -28.1
f26    -10.7        83.8     77.8        -24.5        20.9   1.2      8.0     31.8     89.7       0.9        0.3        5.3             3.6     1.5     1.0    -43.7
o1      59.1        69.5     73.5        -18.6        22.3   1.1     10.0     29.0     97.0       9.8        0.2       11.2             5.3     1.0     0.0    -29.0
o2      17.8        55.5     48.1        -13.6        14.2   1.1      8.9     28.0     92.8      10.3        0.2        7.5             0.9     1.0     0.0    -20.1
days 917280, days below -40%: 13, below -50%: 0
ms a history: mean 19.4 slowest 46.3
ALL PASSED []
```
## Trend lengths and profile
```
planned phases 8163 quantiles 1,10,25,50,75,90,99 %: [  4.    7.   12.   33.   82.  178.8 354. ]
share by band {'1-4': np.float64(0.019), '5-8': np.float64(0.134), '9-15': np.float64(0.153), '16-27': np.float64(0.147), '28-49': np.float64(0.158), '50-89': np.float64(0.161), '90-159': np.float64(0.109), '160-279': np.float64(0.08), '280-400': np.float64(0.038), '401-1199': np.float64(0.0)}
planned move in the first third: mean 0.342 1in10 0.11 9in10 0.61
a story's move in the first third (N): mean 0.316 1in10 0.09 9in10 0.6
```
## Limits
1. Pace with the signal on is 94 a year against a real median of 133 (real range 48 to 180). Raising it pushed the 30-day variance ratio to 1.23, above the real 1.11. The less friendly side was kept, as planned. Pace with the signal off is a little high (28 against 4).
2. In the real past a trend paid little in the first ten days of the signal and more later (12 against 128 and 184). Here the difference is smaller (47, 75, 71), because the profile was asked to be neutral on average.
3. The very wild days of 2020 are rare in o1: kurtosis 3.5 against a real median of 4.4 and a full-past value of 14. Worst day 18% (median), real 19.5%.
4. Swing memory is a little low (0.08 and 0.03 against 0.09 and 0.04). N is the weakest (0.05 and 0.02).
5. Swing differs by mechanism: S 70, N 84, T 66. Compare within a mechanism.
6. Histories differ more than the few real spans do (variance ratio 0.77 to 1.61, one in ten to nine in ten).
7. Crash-book income on planned crashes is modelled by a ladder of bids copied from bank 3. Gold, bills, funding, limits and that ladder are shared code with bank 3, so an error there would sit in both. Prices are new.
8. The families with events (f07, f12, f18, f22 to f26) place their events by hand-set ranges, not by estimates from data. f09 has a high variance ratio (about 1.9) by its nature; f05 and f13 low ones (0.6 to 0.7).
9. In f05 and f13 slow moves are taken out with a centred window. That is a description of a path, not a rule a market could follow in time.
