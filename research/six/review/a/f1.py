# own rebuild from raw zips; python zoneinfo per timestamp; NYSE days from SPY
import zipfile,io,glob,datetime as dt,numpy as np,pandas as pd
from zoneinfo import ZoneInfo
NY=ZoneInfo('America/New_York');U=dt.timezone.utc
def raw(sym):
    P=[]
    for f in sorted(glob.glob(f'/tmp/bk/flows/{sym}/*.zip')):
        z=zipfile.ZipFile(f)
        for l in z.read(z.namelist()[0]).decode().split('\n'):
            c=l.split(',')
            if len(c)>5 and c[0].isdigit():
                t=int(c[0]); t=t//1000000 if t>10**14 else t//1000
                if t<1751328000: P.append((t,float(c[1]),float(c[4])))
    a=np.array(sorted(set(P))); return dict(zip(a[:,0].astype(np.int64).tolist(),a[:,1])),dict(zip(a[:,0].astype(np.int64).tolist(),a[:,2]))
if __name__=='__main__':
    import pickle
    O,C=raw('btc'); print(len(O),min(O),max(O)); pickle.dump((O,C),open('/tmp/bk/aud_a_btc.pkl','wb'))
