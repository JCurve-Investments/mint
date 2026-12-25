"""Frontier picture: income against the largest single loss (SVG by hand; hover shows the name; the table is out/designs.csv)."""
import csv
D='/home/user/mint/research/refine/safe/out/'; R=[r for r in csv.DictReader(open(D+'designs.csv')) if r['design']!='x']; W,H=920,560; x=lambda v:70+(v-8)*(W-110)/52; y=lambda v:H-60-(v+.6)*(H-185)/2.15
o=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="system-ui,Arial,sans-serif" font-size="12"><rect width="{W}" height="{H}" fill="#fff"/><text x="20" y="28" font-size="17" font-weight="600" fill="#191919">Spreading the keepers cuts the largest single loss from 58 to 17 points for .02 points of income a year</text><text x="20" y="48" fill="#666">Income is against MINT as recorded (mean of four cells), the .02 against the best form at one exchange; loss is beyond the trend\'s own.</text>']
for v in(10,20,30,40,50,60): o.append(f'<line x1="{x(v):.0f}" x2="{x(v):.0f}" y1="112" y2="{H-60}" stroke="#e7e7e7"/><text x="{x(v):.0f}" y="{H-42}" fill="#666" text-anchor="middle">{v}</text>')
for v in(-.5,0,.5,1,1.5): o.append(f'<line x1="70" x2="{W-40}" y1="{y(v):.0f}" y2="{y(v):.0f}" stroke="#e7e7e7"/><text x="62" y="{y(v)+4:.0f}" fill="#666" text-anchor="end">{v:+.1f}</text>')
o.append(f'<text x="{(W+30)/2}" y="{H-20}" fill="#666" text-anchor="middle">Largest single loss, points of the account</text><text x="20" y="100" fill="#666">Extra income, points a year</text>')
i=0
for t,c,s in(('Planned beforehand','#f47230',''),('Repair found after looking','#257de0',''),('Thrown out by the rule (closed by force in history, or hourly checks)','none','#9c9c9c')): o.append(f'<circle cx="{76+i}" cy="68" r="5" fill="{c}" stroke="{s or c}" stroke-width="1.5"/><text x="{86+i}" y="72" fill="#191919">{t}</text>'); i+=(150,195,0)[('Pl','Re','Th').index(t[:2])]
def key(r): return 3 if r['chosen']=='True' else 0 if r['out_by_rule']=='True' else 1 if r['repair']=='False' else 2
for r in sorted(R,key=key):
    L,I=float(r['L']),float(r['income']); k=key(r)
    if I<-.6: continue
    f,s=[('#fff','#9c9c9c'),('#f47230','#fff'),('#257de0','#fff'),('#257de0','#fff')][k]; ch=r['chosen']=='True'; o.append(f'<circle cx="{x(L):.1f}" cy="{y(I):.1f}" r="{8 if ch else 5}" fill="{f}" stroke="{"#191919" if ch else s}" stroke-width="{2.5 if ch else 1.5}"><title>{r["design"].replace("<","")}: income {I:+.2f}, largest loss {L:.1f}</title></circle>')
g={r['design']:r for r in R}
for n,t,dx,dy,a in(('RECORD (one exchange, coins and cash)','MINT as recorded',-10,-10,'end'),('X-1','coins and short at one exchange',-2,-12,'middle'),('S-2 k0.16 fund2 trigger 5','CHOSEN',-14,5,'end'),('M','CME future, no crypto exchange',-10,4,'end'),('H-2 k0.16 fund2 pair0.375','half-size pair',0,-12,'middle'),('P-3 mu0.33 24h','no pair, contracts, three exchanges',0,22,'middle'),('B-fund','no pair, US coin funds',10,4,'start'),('O-1 mu0.33 24h','own custody, cash margin, one exchange',0,-10,'middle')):
    r=g[n]; o.append(f'<text x="{x(float(r["L"]))+dx:.0f}" y="{y(float(r["income"]))+dy:.0f}" fill="#191919" text-anchor="{a}" font-weight="{600 if t=="CHOSEN" else 400}">{t}</text>')
open(D+'frontier.svg','w').write('\n'.join(o)+'\n</svg>'); print(sum(float(r['income'])<-.6 for r in R),'designs below the picture:',[r['design'] for r in R if float(r['income'])<-.6])
