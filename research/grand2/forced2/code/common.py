import json,os,io,time,zipfile,calendar,urllib.request,urllib.error,re,numpy as np,pandas as pd
DD='/home/user/w/data/r2/forced2/';RUN='/home/user/w/run/r2/forced2/';OUT='/home/user/w/r/research/grand2/forced2/out/'
OLD='/home/user/w/data/r2/forced/m1/'
BASE='https://data.binance.vision/data/'
def fetch(u):
    for k in range(5):
        try: return urllib.request.urlopen(u,timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code==404: return None
        except Exception: pass
        time.sleep(1+k)
    raise RuntimeError(u)
def rows(b):
    z=zipfile.ZipFile(io.BytesIO(b));raw=z.read(z.namelist()[0]);return raw if raw[:1].isdigit() else raw[raw.index(b'\n')+1:]
def month_t0(m): y,mo=map(int,m.split('-'));return calendar.timegm((y,mo,1,0,0,0))*1000,calendar.monthrange(y,mo)[1]*1440
