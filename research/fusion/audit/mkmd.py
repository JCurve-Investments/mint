import pandas as pd,os
D=os.path.dirname(os.path.abspath(__file__))+'/'; r=lambda f:pd.read_csv(D+f)
def md(x): return '| '+' | '.join(map(str,x.columns))+' |\n|'+'---|'*x.shape[1]+'\n'+'\n'.join('| '+' | '.join(str(v) for v in q)+' |' for q in x.values)
V=['refined MINT','GROWTH','CORE','Full Trend','Full Trend gentler','Best MINT']
A=r('assumptions.csv'); A['c']=A.d_ret.map('{:+.2f}'.format)+' / '+A.d_fall.map('{:+.2f}'.format)
def at(s): q=A[A.start==s]; return md(q.pivot(index='assumption',columns='version',values='c').reindex(q.assumption.unique())[V].fillna('not used').reset_index())
S=r('measures.csv'); 
def ms(s):
    q=S[S.start==s]; f=lambda c,n=1:[('' if v!=v else f'{v:.{n}f}') for v in q[c]]
    return md(pd.DataFrame({'':q.name,'Return a year':f('ret'),'Worst fall, daily closes':f('fall'),'Worst fall, inside the day':f('intraday'),'Yearly swing':f('swing'),'Sharpe':f('sharpe',2),'Sortino':f('sortino',2),'Longest days under water':['' if n=='T-bills' else int(v) for n,v in zip(q.name,q.under_days)],'Worst full calendar year':[f'{a:.1f} ({b})' for a,b in zip(q.worst_year,q.worst)],'Worst 365 days':f('worst_12m'),'Trades':f('trades',0),'Ten best trades, % of net profit':f('top10_share',0)}))
Y=r('years.csv').round(1).rename(columns={'name':'','2015':'2015 (Oct to Dec)','2025':'2025 (to 26 June)'})
B=r('rebuild.csv'); b=B.assign(c=B.ret.map('{:.1f}'.format)+' / '+B.fall.map('{:.1f}'.format),e=B.ret_2015.map('{:.1f}'.format)+' / '+B.fall_2015.map('{:.1f}'.format)); b=md(pd.DataFrame({'Run of the own account':b.run[::2].values,'Full Trend, 2020':b.c[::2].values,'Gentler entry, 2020':b.c[1::2].values,'Full Trend, Oct 2015':b.e[::2].values,'Gentler entry, Oct 2015':b.e[1::2].values}))
G=r('gap.csv'); g=md(pd.DataFrame({'Version':G.version,'Compared':G.comparison,'Engine':G.engine.map('{:.2f}'.format)+' / '+G.engine_fall.map('{:.2f}'.format),'Own account':G.own.map('{:.2f}'.format)+' / '+G.own_fall.map('{:.2f}'.format),'Gap in return':G.gap.map('{:+.2f}'.format)}))
H=r('hours.csv'); h=md(pd.DataFrame({'Trading hours moved by':[f'{k} h' for k in range(6)]}|{f'{v}, {s}':[f'{x:.1f} / {y:.1f}' for x,y in zip(H[H.version==v][a],H[H.version==v][c])] for v in('Full Trend','gentler') for s,a,c in(('2020','ret','fall'),('Oct 2015','ret15','fall15'))}))
t=open(D+'text.txt').read()
for k,v in dict(ASSUME20=at('2020'),ASSUME15=at('2015-10'),MEAS20=ms('2020'),MEAS15=ms('2015-10'),YEARS=md(Y),REBUILD=b,GAP=g,HOURS=h).items(): assert t.count('{{'+k+'}}')==1; t=t.replace('{{'+k+'}}',v)
assert '\u2014' not in t; open(D+'AUDIT.md','w').write(t)
