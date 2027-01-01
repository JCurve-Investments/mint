"""One snapshot of GLD option widths. Appends widths.csv. Prints widths in volatility points only, never levels."""
import urllib.request,http.cookiejar,json,time,csv,os,math,numpy as np
from datetime import datetime,timezone
from zoneinfo import ZoneInfo
N=lambda x:.5*(1+math.erf(x/2**.5)); n=lambda x:math.exp(-x*x/2)/(2*math.pi)**.5
def px(F,K,T,v,c):
    s=v*T**.5; a=math.log(F/K)/s+s/2; C=F*N(a)-K*N(a-s); return C if c else C-F+K
def vega(F,K,T,v): s=v*T**.5; return F*n(math.log(F/K)/s+s/2)*T**.5/100
def iv(p,F,K,T,c):
    a,b=.01,3.
    if not px(F,K,T,a,c)<p<px(F,K,T,b,c): return None
    for _ in range(60):
        m=(a+b)/2
        if px(F,K,T,m,c)<p: a=m
        else: b=m
    return m
op=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar())); op.addheaders=[('User-Agent','Mozilla/5.0')]
def get(u): return op.open(u,timeout=30).read()
def widths(ch,T,gvz):
    q={}
    for c,L in((1,ch['calls']),(0,ch['puts'])):
        for o in L:
            b,a=o.get('bid') or 0,o.get('ask') or 0
            if b>0 and a>b: q[(c,o['strike'])]=(b,a)
    Ks=sorted({k for c,k in q if (1-c,k) in q})
    if len(Ks)<8: return None,f'void: {len(Ks)} usable pairs, {len(q)} usable quotes of {len(ch["calls"])+len(ch["puts"])}'
    m=lambda c,k:sum(q[(c,k)])/2
    K0=min(Ks,key=lambda k:abs(m(1,k)-m(0,k))); F=K0+m(1,K0)-m(0,K0)
    v=iv(m(1,K0),F,K0,T,1)
    if not v: return None,'void: no volatility at the price'
    C1=np.mean([(q[(c,K0)][1]-q[(c,K0)][0])/2 for c in(0,1)])/vega(F,K0,T,v)
    sw=v*T**.5; lo,hi=F*math.exp(-2*sw),F*math.exp(2*sw)
    O=[(c,k) for c,k in q if (c and k>=F or not c and k<F) and lo*.97<=k<=hi*1.03]; O.sort(key=lambda z:z[1]); ks=[k for _,k in O]
    if len(O)<8: return None,f'void: {len(O)} strikes in the book'
    w=[((ks[min(i+1,len(ks)-1)]-ks[max(i-1,0)])/2)/k**2 for i,k in enumerate(ks)]
    wp=sum(x for x,(c,k) in zip(w,O) if not c); wc=sum(x for x,(c,k) in zip(w,O) if c); P,C=O[0],O[-1]
    hs=lambda z:(q[z][1]-q[z][0])/2
    loss=sum(x*hs(z) for x,z in zip(w,O))+wp*hs(P)+wc*hs(C)
    def val(dv): return sum(x*px(F,k,T,vv+dv,c) for x,(c,k),vv in zip(w,O,V))-wp*px(F,P[1],T,V[0]+dv,0)-wc*px(F,C[1],T,V[-1]+dv,1)
    V=[iv(m(c,k),F,k,T,c) or v for c,k in O]; d1=val(.01)-val(0)
    flat=sum(x*px(F,k,T,gvz/100,c) for x,(c,k) in zip(w,O))-wp*px(F,P[1],T,gvz/100,0)-wc*px(F,C[1],T,gvz/100,1)
    return dict(atm_half=C1,book_half=loss/d1,index_gap=(flat-val(0))/d1,strikes=len(O),contracts_swing=round(sw*100,0)),''
if __name__=='__main__':
    now=datetime.now(timezone.utc); ny=now.astimezone(ZoneInfo('America/New_York'))
    try: get('https://fc.yahoo.com')
    except Exception: pass
    cr=get('https://query1.finance.yahoo.com/v1/test/getcrumb').decode()
    U='https://query2.finance.yahoo.com/v7/finance/options/GLD?crumb='+urllib.request.quote(cr)
    r=json.loads(get(U))['optionChain']['result'][0]; E=[e for e in r['expirationDates'] if 20<=(e-now.timestamp())/86400<=45]
    e=min(E,key=lambda e:abs((e-now.timestamp())/86400-30)); ch=json.loads(get(U+f'&date={e}'))['optionChain']['result'][0]['options'][0]
    g=json.loads(get('https://query1.finance.yahoo.com/v8/finance/chart/%5EGVZ?interval=1d&range=5d'))['chart']['result'][0]['meta']['regularMarketPrice']
    T=(e+16*3600+5*3600-now.timestamp())/86400/365; R,why=widths(ch,T,g); live=ny.weekday()<5 and 945<=ny.hour*100+ny.minute<=1545 and r['quote'].get('marketState')=='REGULAR'
    row=dict(utc=now.strftime('%Y-%m-%d %H:%M'),counted=int(bool(live and R)),state=r['quote'].get('marketState'),days=round(T*365,1),note=why,**{k:(round(float(R[k]),3) if R else '') for k in('atm_half','book_half','index_gap','strikes')})
    f=os.path.join(os.path.dirname(os.path.abspath(__file__)),'widths.csv'); new=not os.path.exists(f)
    with open(f,'a',newline='') as h:
        z=csv.DictWriter(h,row); new and z.writeheader(); z.writerow(row)
    print(row)
