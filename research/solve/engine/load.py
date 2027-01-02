"""Read the downloaded share-style files, cut at June 2025. Development countries: returns kept. All others: counts only, returns go to a sealed file that no development script reads."""
import pandas as pd,zipfile,glob,os,sys
DEV='usa gbr deu fra jpn aus can che swe dnk nor fin esp ita nld bel hkg sgp'.split(); T='/tmp/solve_eng/'
A,B,R=[],[],[]
for f in sorted(glob.glob(T+'jkp/???.zip')):
    c=os.path.basename(f)[:3]
    try: z=zipfile.ZipFile(f)
    except Exception: continue
    d=pd.read_csv(z.open(z.namelist()[0])); d=d[d.date<'2025-07-01'][['location','name','direction','n_stocks','n_stocks_min','date','ret']]
    (A if c in DEV else B).append(d); a=d[d.date>='2005']
    R.append((c,d.date.min(),d.name.nunique(),a.groupby('date').name.nunique().median(),a.n_stocks_min.median(),a.n_stocks.median(),a.date.nunique()))
pd.concat(A).to_parquet(T+'dev.parquet'); pd.concat(B).to_parquet(T+'SEALED_countries.parquet')
print(pd.DataFrame(R,columns='c first names med2005 minstk stk months'.split()).to_string())
d=A[-1]
