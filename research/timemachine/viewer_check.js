// Browser check for docs/timemachine (serve docs/ on :8791 first: cd docs && python3 -m http.server 8791). Usage: node viewer_check.js <screenshot dir>
const {chromium,devices}=require('playwright');
(async()=>{const b=await chromium.launch();const out=process.argv[2];
 const errs=[];
 const p=await b.newPage({viewport:{width:1280,height:900},deviceScaleFactor:1});
 p.on('pageerror',e=>errs.push('pageerror '+e.message));p.on('console',m=>{if(m.type()==='error')errs.push('console '+m.text())});
 await p.goto('http://localhost:8791/timemachine/#btc');await p.waitForTimeout(1500);
 // set speed 3m/s and play 6s
 await p.click('#speed button[data-s="91"]');await p.click('#bPlay');await p.waitForTimeout(6000);await p.click('#bPlay');
 const st=await p.evaluate(()=>({date:document.querySelector('#hDate').textContent,eq:document.querySelector('#hEq').textContent,feed:document.querySelectorAll('.ev').length,marks:S.marks.length,cps:document.querySelectorAll('.cp').length,badge:document.querySelector('.badge').textContent}));
 console.log(JSON.stringify(st));
 await p.screenshot({path:out+'/desk1.png',fullPage:true});
 // open the latest trade whose exit is in the future (should be locked) and an older closed trade
 const r=await p.evaluate(()=>{const now=S.D._t[S.idx];const open=S.D.trades.filter(t=>t._te<=now&&t._tx&&t._tx>now).pop();const closed=S.D.trades.filter(t=>t._tx&&t._tx<=now).slice(-2)[0];
   openTrade(closed);const a=document.querySelector('#dBody').innerText.toLowerCase().includes('days later');const lessonA=document.querySelector('#dBody').innerText.toLowerCase().includes('what it learnt');
   let b=null;if(open){openTrade(open);b=document.querySelector('#dBody').innerText.includes('Unlocks on');}
   // future leakage: no marker beyond now
   const leak=S.D.trades.some(t=>t._te>now&&S.marks.some(m=>m.o===t));
   return {closedShowsResult:a,lesson:lessonA,openLocked:b,leak};});
 console.log(JSON.stringify(r));
 await p.evaluate(()=>{const now=S.D._t[S.idx];openTrade(S.D.trades.filter(t=>t._tx&&t._tx<=now).pop());});await p.waitForTimeout(600);
 await p.screenshot({path:out+'/desk_trade.png'});
 await p.evaluate(()=>{closeDrawer();openCp(S.D.checkpoints.filter(c=>c._t<=S.D._t[S.idx]&&c.adopted).pop());});await p.waitForTimeout(600);
 await p.screenshot({path:out+'/desk_cp.png'});
 await p.evaluate(()=>closeDrawer());
 // gold tab
 await p.click('#tabs button[data-a="gold"]');await p.waitForTimeout(800);await p.click('#bPlay');await p.waitForTimeout(4000);await p.click('#bPlay');
 console.log(await p.evaluate(()=>document.querySelector('#hDate').textContent+' '+S.D.meta.asset));
 await p.screenshot({path:out+'/desk_gold.png'});
 // phone
 const ctx=await b.newContext({...devices['iPhone 13']});const m=await ctx.newPage();m.on('pageerror',e=>errs.push('m '+e.message));
 await m.goto('http://localhost:8791/timemachine/#btc');await m.waitForTimeout(1200);await m.evaluate(()=>setSpeed(30));await m.click('#bPlay');await m.waitForTimeout(5000);await m.click('#bPlay');
 await m.screenshot({path:out+'/phone.png'});
 await m.evaluate(()=>{const now=S.D._t[S.idx];openTrade(S.D.trades.filter(t=>t._tx&&t._tx<=now).pop());});await m.waitForTimeout(700);
 await m.screenshot({path:out+'/phone_trade.png'});
 console.log('errors',JSON.stringify(errs));await b.close();})();
