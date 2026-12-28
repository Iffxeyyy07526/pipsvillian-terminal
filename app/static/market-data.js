(() => {
  const symbols = ["XAUUSD","EURUSD","GBPUSD","USDJPY","BTCUSD"];
  const ranges = {"1D":["5min",200],"1W":["1h",120],"1M":["4h",180],"3M":["1day",90],"1Y":["1week",52]};
  let enabled = false;
  let selectedRange = "1D";
  const $ = (s, root=document) => root.querySelector(s);
  const $$ = (s, root=document) => [...root.querySelectorAll(s)];
  const esc = value => String(value ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
  const fmt = (value, symbol) => value == null ? "—" : Number(value).toLocaleString(undefined,{minimumFractionDigits:symbol==="XAUUSD"?2:4,maximumFractionDigits:symbol==="XAUUSD"?2:5});
  async function getJson(url){const r=await fetch(url,{headers:{Accept:"application/json"}});const j=await r.json();if(!r.ok)throw new Error(j.detail||("HTTP "+r.status));return j;}
  async function checkProvider(){
    try { const body=await getJson("/api/v1/providers"); enabled=(body.items||[]).some(p=>p.id==="twelve_data"&&p.state==="ready"); if(enabled){await refreshQuotes();await loadChart(selectedRange);} }
    catch(e){enabled=false;}
  }
  async function refreshQuotes(){
    if(!enabled)return;
    const results=await Promise.allSettled(symbols.map(s=>getJson("/api/v1/markets/quote/"+s)));
    const quotes={};results.forEach((r,i)=>{if(r.status==="fulfilled")quotes[symbols[i]]=r.value;});
    const meta={XAUUSD:["Gold / US Dollar","METALS / SPOT","gold"],EURUSD:["Euro / US Dollar","FOREX / MAJORS","blue"],GBPUSD:["Pound / US Dollar","FOREX / MAJORS","green"],USDJPY:["US Dollar / Yen","FOREX / MAJORS","violet"]};
    const cards=$("#market-cards");
    if(cards) cards.innerHTML=Object.entries(meta).map(([s,m])=>{const q=quotes[s],d=q&&q.data,live=q&&q.status==="live"&&d&&d.price!=null;return '<article class="market-card '+(s==="XAUUSD"?"featured":"")+'"><div class="market-top"><span class="asset-icon '+m[2]+'">'+(s==="XAUUSD"?"Au":s.slice(0,1))+'</span><span class="asset-label">'+m[1]+'</span><span class="pill '+(live?"pill-green":"pill-muted")+'">'+(live?"LIVE":esc(q?q.status:"unavailable").toUpperCase())+'</span></div><div class="asset-name">'+m[0]+'</div><div class="asset-symbol">'+s+'</div><div class="price-placeholder">'+(live?fmt(d.price,s):"— — —")+(s==="XAUUSD"?' <small>USD</small>':"")+'</div><div class="market-foot"><span>'+(live?"Source: "+esc(q.provider):"Awaiting fresh licensed quote")+'</span><span class="dash">'+(live?Math.round(d.age_seconds)+"s":"—")+'</span></div></article>';}).join("");
    const table=$("#instrument-table");
    if(table) table.innerHTML=symbols.map(s=>{const q=quotes[s],d=q&&q.data,live=q&&q.status==="live"&&d&&d.price!=null;const label={XAUUSD:"Gold / US Dollar",EURUSD:"Euro / US Dollar",GBPUSD:"Pound / US Dollar",USDJPY:"US Dollar / Yen",BTCUSD:"Bitcoin / US Dollar"}[s];return '<tr><td><b>'+s+'</b><small>'+label+'</small></td><td>'+(s==="XAUUSD"?"Metals":s==="BTCUSD"?"Crypto":"FX")+'</td><td>'+(live?fmt(d.price,s):"—")+'</td><td>—</td><td><span class="pill '+(live?"pill-green":"pill-muted")+'">'+(live?"LIVE":esc(q?q.status:"unavailable").toUpperCase())+'</span></td></tr>';}).join("");
    $$(".watch-row").forEach(row=>{const s=row.querySelector(".watch-symbol strong")?.textContent?.trim(),q=quotes[s],d=q&&q.data,live=q&&q.status==="live"&&d&&d.price!=null;const price=row.querySelector(".watch-price strong"),status=row.querySelector(".watch-price small");if(price)price.textContent=live?fmt(d.price,s):"—";if(status)status.textContent=live?"LIVE":q?q.status:"Unavailable";});
  }
  async function loadChart(range){
    if(!enabled)return;const area=$("#chart-area"),cfg=ranges[range]||ranges["1D"];if(!area)return;area.textContent="Loading verified XAUUSD candles…";
    try{const body=await getJson("/api/v1/markets/candles/XAUUSD?interval="+cfg[0]+"&outputsize="+cfg[1]);const values=(body.data.candles||[]).map(x=>Number(x.close)).filter(Number.isFinite);if(values.length<2)throw new Error("Not enough candles returned");const min=Math.min(...values),max=Math.max(...values),span=max-min||1;const pts=values.map((v,i)=>(i/(values.length-1)*880+10).toFixed(2)+","+(210-(v-min)/span*180).toFixed(2)).join(" ");area.innerHTML='<svg class="price-chart" viewBox="0 0 900 240" role="img" aria-label="XAUUSD historical close price chart"><path d="M10 30H890 M10 120H890 M10 210H890" stroke="#29313a" stroke-width="1" fill="none"/><polyline points="'+pts+'" fill="none" stroke="#d8ad5a" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/><text x="12" y="18" fill="#8e9aa5" font-size="11">'+fmt(min,"XAUUSD")+" – "+fmt(max,"XAUUSD")+' USD</text></svg>';const footer=$(".chart-footer");if(footer)footer.innerHTML='<span>Source: <b>'+esc(body.provider)+'</b></span><span>Candles: <b>'+values.length+'</b></span><span>Interval: <b>'+cfg[0]+'</b></span>';}
    catch(e){area.textContent="Historical chart unavailable: "+e.message+". No sample candles have been substituted.";}
  }
  document.addEventListener("click",e=>{const b=e.target.closest("[data-range]");if(!b)return;e.preventDefault();e.stopPropagation();selectedRange=b.dataset.range;$$(".range").forEach(x=>x.classList.toggle("active",x===b));loadChart(selectedRange);},true);
  window.addEventListener("load",()=>{checkProvider();window.setInterval(()=>{if(enabled)refreshQuotes();else checkProvider();},60000);});
})();