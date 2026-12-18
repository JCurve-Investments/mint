import sys
p = sys.argv[1]; s = open(p, encoding="utf-8").read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:80]); s = s.replace(a, b)
# 1 CSS: pointer on a marker, focus ring, trade sheet (centered card on desktop, bottom sheet on phones)
rep(".cnote{margin:14px 0 0;", """#chart.onmk #hit{cursor:pointer}
.tip .mk b{color:var(--ink);font-weight:600}.tip .mk small{display:block;color:var(--faint);font-size:11.5px;margin-top:2px}
.sheet{position:fixed;inset:0;z-index:50;display:grid;place-items:center;padding:24px;visibility:hidden}
.sheet.on{visibility:visible}
.sheet .sbg{position:absolute;inset:0;background:rgba(23,25,28,.28);backdrop-filter:blur(6px);-webkit-backdrop-filter:blur(6px);opacity:0;transition:opacity .3s var(--ease)}
.sheet.on .sbg{opacity:1}
.scard{position:relative;width:min(640px,100%);max-height:min(86vh,860px);display:flex;flex-direction:column;background:var(--surface);border-radius:26px;box-shadow:0 40px 90px -30px rgba(23,25,28,.45),0 2px 6px rgba(23,25,28,.06);
 opacity:0;transform:translateY(14px) scale(.985);transition:opacity .32s var(--ease),transform .42s var(--ease)}
.sheet.on .scard{opacity:1;transform:none}
.shead{display:grid;grid-template-columns:auto 1fr auto auto;gap:14px;align-items:center;padding:20px 20px 16px 22px;border-bottom:1px solid var(--line2)}
.shead .tt b{font-size:17px}
.sx{width:36px;height:36px;border-radius:12px;border:1px solid var(--line);background:#fff;display:grid;place-items:center;transition:background .2s,border-color .2s}
.sx:hover{background:#FAF8F3;border-color:#DDD6C9}.sx svg{width:14px;height:14px}
.sbody{overflow-y:auto;overscroll-behavior:contain;padding-top:14px}
.sbody .story{padding:4px 26px 24px 26px}
.sfoot{display:flex;align-items:center;justify-content:space-between;gap:10px;padding:12px 16px;border-top:1px solid var(--line2);color:var(--muted);font-size:13px}
.sfoot button{border:1px solid var(--line);background:#fff;border-radius:12px;padding:7px 13px;font-size:13px;font-weight:500;transition:background .2s,opacity .2s}
.sfoot button:hover{background:#FAF8F3}.sfoot button:disabled{opacity:.35;cursor:default;background:#fff}
.sbody.swap{animation:sw .34s var(--ease)}@keyframes sw{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}
@media (max-width:760px){.sheet{padding:0;place-items:end stretch}.scard{width:100%;max-height:88vh;border-radius:24px 24px 0 0;transform:translateY(100%)}
 .scard::before{content:"";position:absolute;top:8px;left:50%;width:38px;height:4px;margin-left:-19px;border-radius:9px;background:#DDD7CC}
 .shead{padding:24px 16px 14px 18px;gap:12px}.sbody .story{padding:2px 18px 20px}.sfoot{padding:10px 14px calc(10px + env(safe-area-inset-bottom))}}
.cnote{margin:14px 0 0;""")
# 2 markers visible by default, so the trades are on the graph without hunting for a switch
rep('markers:false,', 'markers:true,')
# 3 remember each marker's on-screen position as it is drawn
rep("const x = X(i), y = Y(v), c = by(q.id).hex;", "const x = X(i), y = Y(v), c = by(q.id).hex; q.x = x; q.y = y;")
# 4 hover: the nearest marker under the pointer (bigger hit area for touch); tap or click opens that trade
rep("""    const near = mk.find(q => Math.abs(((q.t - T.t0) / (T.t1 - T.t0) * (N-1)) - idx) < 2.2);""",
"""    const near = HM || mk.find(q => Math.abs(((q.t - T.t0) / (T.t1 - T.t0) * (N-1)) - idx) < 2.2); KM = near || null;
    if (HM) hd.innerHTML += `<circle cx="${HM.x}" cy="${HM.y}" r="11" fill="${by(HM.id).hex}" opacity=".16"/><circle cx="${HM.x}" cy="${HM.y}" r="6.5" fill="${HM.kind === "in" ? by(HM.id).hex : "#fff"}" stroke="${HM.kind === "in" ? "#fff" : by(HM.id).hex}" stroke-width="2.2"/>`;""")
rep("""(near ? `<div class="mk">${near.kind === "in" ? "Entered" : "Exited"}: ${near.tr.side > 0 ? "bought" : "sold"} ${esc(near.tr.asset)} · ${esc(by(near.id).short)}</div>` : "");""",
"""(near ? `<div class="mk"><b>${near.kind === "in" ? (near.tr.side > 0 ? "Bought" : "Sold") : "Closed"} ${esc(near.tr.asset)}</b> · ${esc(by(near.id).short)}${near.tr.status === "closed" ? ` · <span style="color:var(--${near.tr.net_pnl >= 0 ? "up" : "down"})">${usd(near.tr.net_pnl)}</span>` : " · open"}<small>${matchMedia("(pointer:coarse)").matches ? "Tap the dot" : "Click"} to open this trade</small></div>` : "");""")
rep("""  const idxAt = ev => { const r = hit.getBoundingClientRect(); return Math.round((ev.clientX - r.left) / r.width * (N-1)); };
  hit.onpointermove = ev => { clearTimeout(hideT); show(idxAt(ev)); }; hit.onpointerdown = ev => { clearTimeout(hideT); show(idxAt(ev)); };""",
"""  const idxAt = ev => { const r = hit.getBoundingClientRect(); return Math.round((ev.clientX - r.left) / r.width * (N-1)); };
  const mkAt = ev => { const r = svg.getBoundingClientRect(), k = CH.W / r.width, px_ = (ev.clientX - r.left) * k, py = (ev.clientY - r.top) * k, lim = (ev.pointerType === "mouse" ? 14 : 24) * k; let best = null, bd = lim;
    CH.mk.forEach(q => { if (q.x == null) return; const d = Math.hypot(q.x - px_, q.y - py); if (d <= bd) { bd = d; best = q; } }); return best; };
  const track = ev => { HM = mkAt(ev); box.classList.toggle("onmk", !!HM); show(idxAt(ev)); };
  let down = null;
  hit.onpointermove = ev => { clearTimeout(hideT); track(ev); }; hit.onpointerdown = ev => { clearTimeout(hideT); down = {x:ev.clientX, y:ev.clientY, q:mkAt(ev)}; track(ev); };
  hit.onclick = ev => { const q = (ev.pointerType === "mouse" && HM) || mkAt(ev) || (down && down.q); if (q && (!down || Math.hypot(ev.clientX - down.x, ev.clientY - down.y) < 10)) { hide(); openTrade(q.tr, hit); } down = null; };""")
rep("""const hide = () => { tip.classList.remove("on");""", """const hide = () => { HM = null; KM = null; box.classList.remove("onmk"); tip.classList.remove("on");""")
rep("""else if (ev.key === "Escape") hide(); };""", """else if (ev.key === "Escape") hide(); else if ((ev.key === "Enter" || ev.key === " ") && KM) { ev.preventDefault(); const q = KM; hide(); openTrade(q.tr, hit); } };""")
# 5 the trade sheet itself (reuses the same story as the trade list, so the two never disagree)
rep("""// ---------------------------------------------------------------- trades
function tradesUpdate(){""", """// ---------------------------------------------------------------- trade sheet (opened from a dot on the graph)
let HM = null, KM = null, SH = null;
function openTrade(t, from){
  const list = allTrades().filter(x => x.pid === t.pid).sort((a,b) => new Date(a.entry_time) - new Date(b.entry_time));
  let i = list.findIndex(x => tkey(x) === tkey(t)); if (i < 0) { list.push(t); i = list.length - 1; }
  let el = $("#sheet");
  if (!el) { el = document.createElement("div"); el.id = "sheet"; el.className = "sheet"; el.innerHTML = `<div class="sbg" data-close></div><div class="scard" role="dialog" aria-modal="true" aria-labelledby="shT" tabindex="-1"><div class="shead" id="shH"></div><div class="sbody" id="shB"></div><div class="sfoot"><button data-nav="-1">‹ Earlier</button><span id="shN"></span><button data-nav="1">Later ›</button></div></div>`;
    document.body.appendChild(el);
    el.addEventListener("click", e => { if (e.target.closest("[data-close]")) return closeTrade(); const b = e.target.closest("[data-nav]"); if (b && !b.disabled) fillTrade(SH.i + +b.dataset.nav, true); });
    el.addEventListener("keydown", e => { if (e.key === "Escape") { e.preventDefault(); closeTrade(); } else if (e.key === "ArrowLeft" || e.key === "ArrowRight") { const n = SH.i + (e.key === "ArrowRight" ? 1 : -1); if (n >= 0 && n < SH.list.length) fillTrade(n, true); }
      else if (e.key === "Tab") { const f = [...el.querySelectorAll("button:not([disabled])")]; if (!f.length) return; const a = f[0], z = f[f.length - 1]; if (e.shiftKey && document.activeElement === a) { e.preventDefault(); z.focus(); } else if (!e.shiftKey && document.activeElement === z) { e.preventDefault(); a.focus(); } } }); }
  SH = {list, i, from}; fillTrade(i, false);
  document.documentElement.style.overflow = "hidden"; el.classList.add("on"); requestAnimationFrame(() => $(".sx", el).focus({preventScroll:true}));
}
function fillTrade(i, swap){
  SH.i = i; const t = SH.list[i], s = by(t.pid), open = t.status === "open", el = $("#sheet");
  const right = open ? `<span class="chipr live">Open</span>` : `<span style="color:var(--${t.net_pnl >= 0 ? "up" : "down"})">${usd(t.net_pnl)}</span><small>${t.exit_reason === "stop" ? "Stopped" : t.exit_reason === "target" ? "Target hit" : t.exit_reason === "time" ? "Time exit" : "Closed"}</small>`;
  $("#shH").innerHTML = `<span class="ico" style="--c:${s.hex}">${t.asset === "Bitcoin" ? "BTC" : "XAU"}</span><span class="tt" style="--c:${s.hex}"><b id="shT">${t.side > 0 ? "Bought" : "Sold"} ${esc(t.asset)}</b><span><i></i>${esc(s.name)} · ${when(t.entry_time)}</span></span><span class="res">${right}</span>
    <button class="sx" data-close aria-label="Close"><svg viewBox="0 0 14 14" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><path d="M2 2l10 10M12 2L2 12"/></svg></button>`;
  const b = $("#shB"); b.innerHTML = storyHTML(t, s); b.scrollTop = 0; if (swap && !reduce) { b.classList.remove("swap"); void b.offsetWidth; b.classList.add("swap"); }
  $("#shN").textContent = `Trade ${i + 1} of ${SH.list.length} · ${s.short}`;
  $$("[data-nav]", el).forEach(x => x.disabled = (i + +x.dataset.nav) < 0 || (i + +x.dataset.nav) >= SH.list.length);
}
function closeTrade(){ const el = $("#sheet"); if (!el || !el.classList.contains("on")) return; el.classList.remove("on"); document.documentElement.style.overflow = ""; const f = SH && SH.from; SH = null; if (f) f.focus({preventScroll:true}); }

// ---------------------------------------------------------------- trades
function tradesUpdate(){""")
open(p, "w", encoding="utf-8").write(s); print("ok", len(s))
# 6 keys work wherever focus is while the sheet is open; no page shift when the scrollbar is hidden
s = open(p, encoding="utf-8").read()
def rep2(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90]); s = s.replace(a, b)
rep2("""    el.addEventListener("keydown", e => {""", """    document.addEventListener("keydown", e => { if (!SH) return;""")
rep2("""  document.documentElement.style.overflow = "hidden"; el.classList.add("on");""", """  const sw = innerWidth - document.documentElement.clientWidth; document.documentElement.style.overflow = "hidden"; if (sw > 0) document.documentElement.style.paddingRight = sw + "px"; el.classList.add("on");""")
rep2("""el.classList.remove("on"); document.documentElement.style.overflow = "";""", """el.classList.remove("on"); document.documentElement.style.overflow = ""; document.documentElement.style.paddingRight = "";""")
rep2("""  const b = $("#shB"); b.innerHTML = storyHTML(t, s);""", """  const hadF = el.contains(document.activeElement); const b = $("#shB"); b.innerHTML = storyHTML(t, s); if (hadF && !el.contains(document.activeElement)) $(".sx", el).focus({preventScroll:true});""")
# 7 exit reasons are stored as e.g. "time (forecast window ended)": label them by their first word (list, sheet and story)
rep2("""t.exit_reason === "stop" ? "Stopped" : t.exit_reason === "target" ? "Target hit" : t.exit_reason === "time" ? "Time exit" : "Closed\"""", """XR(t) === "stop" ? "Stopped" : XR(t) === "target" ? "Target hit" : XR(t) === "time" ? "Time exit" : "Closed\"""", 2)
rep2("""EXITS[t.exit_reason]""", """EXITS[XR(t)]""")
rep2("""const EXITS = {""", """const XR = t => String(t.exit_reason || "").split(" ")[0];
const EXITS = {""")
open(p, "w", encoding="utf-8").write(s); print("ok2", len(s))
