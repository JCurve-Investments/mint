import json,os,html,re
els=[];n=0
def add(o):
    global n;n+=1;els.append(('e%d'%n,o));return 'e%d'%n
def box(x,y,w,h,t,c='gray',**k): return add(dict(type='shape',kind='rounded',x=x,y=y,w=w,h=h,color=c,size='body',text=t,**k))
def txt(x,y,t,**k): return add(dict(type='text',x=x,y=y,text=t,**k))
def ar(a,b): add({'type':'arrow','from':a,'to':b,'fromSide':'right','toSide':'left'})
O,B,G,P='orange','blue','green','purple'
txt(0,-330,'Solving Ideal MINT',size='title')
txt(0,-254,'Five causes hold MINT back. Five tests come next (green). Together they may add about 1 point a year, and half of that is already in the plan. That takes MINT from about 14.5% to about 15%, not to 30%. The larger prize is an income we have not found yet.',wrap=800)
for i,(t,c) in enumerate([('Market limit',O),('MINT’s own limit',B),('Test next, 1 to 5',G),('Later, A to D',P)]): box(880+(i%2)*232,-322+(i//2)*56,216,44,t,c)
add(dict(type='link',x=880,y=-196,href='https://claude.ai/artifact/Np2spp6TZhBi1JUHavaZS6',kind='whiteboard'))
X=[0,254,538,842,1146];W=[190,220,240,240,270]
for x,t in zip(X,['Root cause','Why it hurts MINT','Way forward','Why it may fail','Test that decides']): txt(x,-52,'**%s**'%t)
R=[
('**Traders compete**\nEvery visible edge gets used up',O,[
 (B,'Rivals are faster. But they skip small jobs and step back in a panic',G,'**3. Take what big firms leave**\nCrash orders, careless event bets','Faster traders may leave us only the bad orders','Record 165 orders and 5 crashes. 80% must fill and still earn'),
 (B,'MINT pays more for each trade than rivals do',G,'**2. Pay less to trade**\nRight exchange, patient orders','Patient orders can miss the best moves','Compare fee lists first. Then 196 pairs of orders, about 3 months')]),
('**The future is not decided yet**\nSome of it nobody can know',O,[
 (B,'Some selling is known months ahead. MINT has hardly tested it',G,'**4. Watch scheduled selling**\nCoin unlocks, new listings','Everyone knows the date, and a sudden rise can hurt badly','Count separate dates first. Under 150, stop. If not, one look'),
 (B,'Big slow buyers leave traces, but MINT sees them late',P,'**A. Record slow money**\nFunds, central banks','Money may follow the price, not lead it','Keep recording. Judge it on many markets, not on Bitcoin alone')]),
('**Pay is the price of risk**\nTrading smaller cuts both',O,[
 (B,'One broker or exchange failing could hurt most of the account',G,'**1. Limit any single failure**\nNo extra profit, but safer','Some links show up only in a crisis','List every failure and its cost. 2 weeks, no trading')]),
('**Markets share money and fears**\nSome incomes fall together',O,[
 (B,'Our past incomes were mostly separate, but none is proven strong',P,'**B. Find different payers**\nDisaster insurance, company buyback offers','Quiet years look safe until a disaster comes','Check access, fees and minimums first. No money test yet'),
 (B,'MINT follows trends in two markets only',P,'**C. Trends in small markets**\nRising and falling','They are small because they cost more to trade','Set a stricter pass mark first. Then one look')]),
('**MINT sees and does little**\nToo few lessons to learn from',B,[
 (B,'Markets move alike: 416 of them teach like about 9',G,'**5. Write it down first**\nEvery forecast, also for skipped trades','A record alone earns nothing','3 months. 99% must be stamped before the outcome'),
 (B,'MINT studies direction, the slowest lesson of all',P,'**D. Learn fast lessons first**\nCosts, fills, size of swings','Helps costs, not direction','Uses the same orders as tests 2 and 3')]),
]
y=-16;H=104
for t,c,rows in R:
    hh=len(rows)*H+(len(rows)-1)*20
    a=box(X[0],y,W[0],hh,t,c,stroke='ink')
    for i,(wc,w,sc,s,f,e) in enumerate(rows):
        yy=y+i*(H+20); q=[box(X[1],yy,W[1],H,w,wc),box(X[2],yy,W[2],H,s,sc),box(X[3],yy,W[3],H,f),box(X[4],yy,W[4],H,e)]
        ar(a,q[0]); [ar(q[j],q[j+1]) for j in range(3)]
    y+=hh+44
y+=20
txt(0,y,'Which test could help most?',size='large')
txt(0,y+44,'More dots, more help if it works. Our own judgement, not a measurement. A to D are not ranked yet.',wrap=640)
S=[('1. Limit any single failure',0,3,2,0,1),('2. Pay less to trade',1,0,1,0,1),('3. Take what big firms leave',1,1,1,0,2),('4. Watch scheduled selling',1,0,0,2,1),('5. Write it down first',0,0,1,1,3)]
hd=['Test','Profit','Smaller falls','Steady years','Prediction','Learning'];cw=[250,80,96,96,110,100]
hd=['Test','Profit','Falls','Steady','Predict','Learn'];cw=[250,90,84,94,98,90]
cols={'c%d'%(i+1):dict(at=i+1,w=w) for i,w in enumerate(cw)}
rows={'r1':dict(at=1,**{'c%d'%(i+1):h for i,h in enumerate(hd)})};fills={}
for k,s in enumerate(S):
    r='r%d'%(k+2);rows[r]=dict(at=k+2,c1=s[0],**{'c%d'%(j+2):'●'*v or '–' for j,v in enumerate(s[1:])})
    f={'c%d'%(j+2):'green' for j,v in enumerate(s[1:]) if v==max(q[j+1] for q in S)};
    if f: fills[r]=f
add(dict(type='table',x=0,y=y+100,cols=cols,rows=rows,fills=fills,size='body'))
x0=800
txt(x0,y,'What moves the price?',size='large')
txt(x0,y+44,'Share of an average week’s move, explained in that same week. None of these showed us the next week’s direction. Only dates are known early, not results.',wrap=616)
def bars(x,yy,name,d):
    txt(x,yy,'**%s**'%name)
    for i,(t,v) in enumerate(d):
        q=yy+32+i*34; box(x,q,max(8,v*2.0),22,'',"gray") if i else box(x,q,v*2.0,22,'',"gray",stroke='ink')
        txt(x+max(8,v*2.0)+10,q,'%s %d%%'%(t,v))
bars(x0,y+130,'Bitcoin',[('Unexplained',61),('Borrowed money*',13),('US tech shares',8),('Expected inflation',7),('Market fear',4),('US dollar',3)])
bars(x0+330,y+130,'Gold',[('Unexplained',70),('US dollar',16),('Interest after inflation',5),('Two-year interest rate',3),('Oil',2)])
txt(x0,y+376,'*Mostly follows the price. Small drivers are left out.',size='small')
order=[k for k,_ in els]
json.dump(dict(v=1,title='Solving Ideal MINT',order=order),open('out/meta.json','w'))
for k,o in els: json.dump(o,open('out/%s.json'%k,'w'),ensure_ascii=False)
D='/home/user/wb2/out/';F=[dict(op='set',path='board/meta',file_path=D+'meta.json')]+[dict(op='set',path='elements/'+k,file_path=D+k+'.json') for k in order]
print(len(F),y)
for i in range(0,len(F),50): print(json.dumps(F[i:i+50],separators=(',',':')))
col=dict(gray='#e5e7eb',orange='#f6ad6b',blue='#8ec5ff',purple='#c9b0ff',green='#8fdca8')
md=lambda t:re.sub(r'\*\*(.+?)\*\*',r'<b>\1</b>',html.escape(t)).replace('\n','<br>')
Z=dict(small=14,body=16,large=28,title=48);H='';A='';M=dict(els)
for k,o in els:
    T=o['type']
    if T in('shape','link'):
        w,h=o.get('w',320),o.get('h',56);H+=f"<div class=b style='left:{o['x']}px;top:{o['y']}px;width:{w}px;height:{h}px;background:{col.get(o.get('color'),'#fff')};{'border:2px solid #222' if o.get('stroke') or T=='link' else ''}'><span>{md(o.get('text','link'))}</span></div>"
    elif T=='text': H+=f"<div style='position:absolute;line-height:1.35;left:{o['x']}px;top:{o['y']}px;font-size:{Z[o.get('size','body')]}px;{'width:%dpx'%o['wrap'] if 'wrap' in o else 'white-space:nowrap'}'>{md(o['text'])}</div>"
    elif T=='table': H+=f"<table border=1 style='position:absolute;left:{o['x']}px;top:{o['y']}px;border-collapse:collapse'>"+''.join('<tr>'+''.join(f"<td style='width:{o['cols'][c]['w']}px;box-sizing:border-box;padding:8px;background:{'#bfe' if c in o['fills'].get(r,{}) else ''}'>{v[c]}" for c in o['cols']) for r,v in o['rows'].items())+'</table>'
    else:
        a,b=M[o['from']],M[o['to']];p=(a['x']+a['w'],a['y']+a['h']/2);q=(b['x'],b['y']+b['h']/2);m=(p[0]+q[0])/2
        A+="<polyline marker-end='url(#a)' points='%g,%g %g,%g %g,%g %g,%g'/>"%(*p,m,p[1],m,q[1],*q)
open('p.html','w').write(f"<meta charset=utf8><style>body{{margin:0;font-family:Inter,Arial}}.b{{position:absolute;box-sizing:border-box;border-radius:14px;padding:8px;display:grid;place-items:center;text-align:center;line-height:1.3}}</style><div style='position:absolute;left:60px;top:360px'><svg style='position:absolute;overflow:visible' width=1 height=1 fill=none stroke=#222 stroke-width=2><defs><marker id=a orient=auto markerWidth=8 markerHeight=8 refX=7 refY=4><path d='M0 0L8 4L0 8z' fill=#222 stroke=none /></marker></defs>{A}</svg>{H}</div>")
