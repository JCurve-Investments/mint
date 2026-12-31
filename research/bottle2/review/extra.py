"""money ready or not, later hours, dearer fund leg, how alike the two exchanges are"""
from s2rev import *; import gap
O={e:load(e) for e in('bin','kr')}; r={}
for e in O:
    x=signal(O[e]); a,s,tr,_=run(O[e],x); r[e]=a; print(e); show(' fund leg .05%',run(O[e],x,fund=.0005)); w=tr.w; k=np.minimum(w,1-w)/w; print('  only the gold half own idle cash can pay for the token: %.2f of %.2f points'%(25200*(tr.g*k).sum()/len(a),25200*tr.g.sum()/len(a)),'| t of trades %.1f'%((tr.g/w).mean()/(tr.g/w).std()*len(tr)**.5))
    show(' signal from the OTHER exchange',run(O[e],signal(O['kr' if e=='bin' else 'bin'])))
print('daily gains of the two exchanges, link %.2f; gaps link %.2f'%(r['bin'].corr(r['kr']),signal(O['bin']).corr(signal(O['kr']))))
u=O['bin'].copy(); g=lambda n:np.log(O['kr'].p16/O['bin'].p16); print('Kraken dollars against Binance tether price times my tether rate: swing %.2f%%'%(100*np.log(O['kr'].p16/O['bin'].p16/O['bin'].u16).std()))
for hm in('16:15:00','18:00:00','20:00:00','23:00:00'):
    t=gap.build('bin',late=hm); t['held']=E.held.reindex(t.index); show('Binance, token at '+hm,run(t,signal(t)))
gap.build('bin')
