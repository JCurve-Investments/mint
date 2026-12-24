"""Coin events: 3-hour abnormal moves of 3 sigma or more, and whether news named the coin first. Uses past prices only; forward returns are added by t2.py."""
import pandas as pd,numpy as np,re
NM=dict(AAVE='Aave',ALGO='Algorand',ANKR='Ankr',APE='ApeCoin',APT='Aptos',ARB='Arbitrum',ARKM='Arkham',AR='Arweave',ASTR='Astar',ATOM='Cosmos',AXS='Axie',BAL='Balancer',BAT='Basic Attention',BCH='Bitcoin Cash',BLUR='Blur',BONK='BONK|Bonk',LUNC='Terra Classic|LUNC',LUNA2='Terra 2|LUNA',BNX='BinaryX',CAKE='PancakeSwap',CELO='Celo',CFX='Conflux',CHZ='Chiliz',CKB='Nervos',COMP='Compound Finance',CRV='Curve',DASH='Dash',DYDX='dYdX|DYDX',EGLD='MultiversX|Elrond',EIGEN='EigenLayer|Eigenlayer',ENJ='Enjin',ENS='Ethereum Name Service',ETC='Ethereum Classic',ETHFI='ether\\.fi|Ether\\.fi',FET='Fetch\\.ai|Artificial Superintelligence Alliance',FLOKI='Floki|FLOKI',FLOW='Flow blockchain',FTM='Fantom',FXS='Frax',GALA='Gala Games|GALA',GMT='STEPN|Stepn',GRT='The Graph',HBAR='Hedera',HNT='Helium',ICP='Internet Computer|Dfinity',IMX='Immutable',INJ='Injective',IOTA='IOTA|Iota',JASMY='Jasmy',JTO='Jito',JUP='Jupiter',KAVA='Kava',KLAY='Klaytn',KNC='Kyber',KSM='Kusama',LDO='Lido',LRC='Loopring',MANA='Decentraland',MASK='Mask Network',MINA='Mina',MKR='MakerDAO|Maker',NEAR='NEAR Protocol|Near Protocol|NEAR',NEO='Neo',NOT='Notcoin',OCEAN='Ocean Protocol',OM='MANTRA|Mantra',ONDO='Ondo',ONE='Harmony',OP='Optimism',PENDLE='Pendle',PENGU='Pudgy Penguins|PENGU',PEOPLE='ConstitutionDAO',POL='Polygon',PYTH='Pyth',QNT='Quant',RDNT='Radiant',REN='Ren Protocol',RENDER='Render',RNDR='Render',ROSE='Oasis',RUNE='THORChain|Thorchain',S='Sonic Labs',SAND='The Sandbox|Sandbox',SEI='Sei',SNX='Synthetix',SRM='Serum',SSV='SSV',STORJ='Storj',STRK='Starknet|StarkNet',STX='Stacks',SUSHI='SushiSwap|Sushi',TAO='Bittensor',THETA='Theta',TIA='Celestia',TON='Toncoin|TON',TRB='Tellor',TRX='TRON|Tron',UMA='UMA',UNI='Uniswap',VET='VeChain|Vechain',VIRTUAL='Virtuals Protocol',W='Wormhole',WAVES='Waves',WOO='WOO',XLM='Stellar',XMR='Monero',XTZ='Tezos',YFI='Yearn',YGG='Yield Guild',ZEC='Zcash',ZEN='Horizen',ZIL='Zilliqa',ZK='zkSync|ZKsync',ZRO='LayerZero',XEM='NEM',DYM='Dymension',MANTA='Manta',ALT='AltLayer',TURBO='Turbo',MELANIA='Melania|MELANIA',XVS='Venus Protocol',EOS='EOS',CELR='Celer',QTUM='Qtum',ICX='ICON',OMG='OMG Network',SXP='Swipe|Solar',AGIX='SingularityNET',CTK='CertiK',BTT='BitTorrent')
NM={**NM,'1INCH':'1inch|1INCH'}
WORD=set('ONE GAS HOT THE ID IO AI W S OP HIGH SUPER MOVE NOT ACE MEME DOGS MAGIC PEOPLE PORTAL GMT GAL JOE ARK LIT BAND MASK SAND FLOW BLUR OM AR APE COMP DAR DENT EDU FRONT HOOK KEEP LINA LOOM SAGA TRU USUAL VANA BB BEL ANT ALICE ALPHA ALT ACT ANIME AUCTION BLZ BIGTIME CYBER CATI GOAT GRASS NEO NEAR WAVES DASH TURBO SPX UMA REN POL TROY COW SUN SOLV RATS SATS NFP FIL'.split())
def tag():
    x=pd.read_parquet('/tmp/e8/raw/grand_news/heads.parquet',columns=['t','title','price','prev','source']);out=[]
    syms=pd.read_parquet('/tmp/e8/raw/p226/income/h1.parquet',columns=['s']).s.unique()
    for s in sorted(syms):
        b=re.sub(r'^(1000|1M)','',s[:-4]) if s!='1INCHUSDT' else '1INCH'
        b={'RAYSOL':'RAY','NEIROETH':'NEIRO'}.get(b,b)
        if b=='BTC': continue
        p=[r'\$'+re.escape(b)+r'\b',r'\('+re.escape(b)+r'\b']
        if b not in WORD and len(b)>=3: p.append(r'\b'+re.escape(b)+r'\b')
        if b in NM: p.append(r'\b(?:'+NM[b]+r')\b')
        k=x[x.title.str.contains('|'.join(p),regex=True,na=False)]
        out.append(k.assign(s=s))
    y=pd.concat(out);return y
def panel():
    h=pd.read_parquet('/tmp/e8/raw/grand_news/spot1h.parquet',columns=['s','h','c']);h=h[h.h<486168]     # 2025-07-01
    return h.pivot(index='h',columns='s',values='c').pipe(lambda d:d.reindex(range(d.index[0],d.index[-1]+1)))
def events(P,zmin=3.,win=3):
    L=np.log(P);R=L.diff();MKT=R.drop(columns='BTC',errors='ignore').median(axis=1)
    mv=MKT.rolling(720,min_periods=360).var();b=R.rolling(720,min_periods=360).cov(MKT).div(mv,axis=0)
    b=(.5*b+.5).clip(.3,2).shift(win)
    m3=MKT.rolling(win).sum();A=R.rolling(win,min_periods=win).sum()-b.mul(m3,axis=0)
    sd=R.sub(b.mul(MKT,axis=0)).rolling(720,min_periods=360).std().shift(win)*win**.5
    Z=A/sd;ev=[]
    for s in P.columns:
        if s=='BTC':continue
        z=Z[s].values;last=-99
        for i in np.flatnonzero(np.abs(z)>=zmin):
            if i-last<24: continue
            last=i;ev.append((s,int(P.index[i]),z[i],sd[s].values[i],b[s].values[i],A[s].values[i]))
    return pd.DataFrame(ev,columns=['s','h','z','sd','b','A']),MKT
def label(ev,y,hrs=6,delay=10):
    """h = opening hour of the last candle, so the decision is at (h+1):00."""
    g={s:(d.t.values.astype('datetime64[s]').astype('int64'),d.price.values) for s,d in y.sort_values('t').groupby('s')};nr=[];na=[]
    for s,h in zip(ev.s,ev.h):
        if s not in g: nr.append(0);na.append(0);continue
        e=(h+1)*3600;t,p=g[s];i,j=np.searchsorted(t,[e-hrs*3600,e-delay*60],side='right');na.append(j-i);nr.append(int((~p[i:j]).sum()))
    ev=ev.copy();ev['nreal']=nr;ev['nany']=na;return ev
def half(P): 
    c=sorted(s for s in P.columns if s!='BTC');return {s:('disc' if i%2==0 else 'untouched') for i,s in enumerate(c)}
if __name__=='__main__':
    y=pd.read_parquet('/tmp/e8/raw/grand_news/coin_tags.parquet');P=panel();H=half(P)
    for z in(2,2.5,3):
        ev,_=events(P,z);ev['half']=ev.s.map(H);ev=label(ev,y);ev['t']=pd.to_datetime((ev.h+1)*3600,unit='s');ev=ev[ev.t<'2025-01-26']   # leaves 72 h
        ev.to_parquet(f'/tmp/e8/raw/grand_news/coin_ev{int(z*10)}.parquet')
        ev['g']=np.where(ev.nreal>0,'real',np.where(ev.nany>0,'recap','none'));ev['wk']=ev.t.dt.to_period('W')
        print(z,ev.groupby(['half','g']).agg(n=('h','size'),coins=('s','nunique'),weeks=('wk','nunique'),absz=('z',lambda v:v.abs().median()),sd24=('sd',lambda v:v.median()*8**.5)))
    print({k:[c for c in H if H[c]==k] for k in('disc','untouched')})
