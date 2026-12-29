(() => {
  const symbols = ["XAUUSD","EURUSD","GBPUSD","USDJPY","USDINR"];
  const ranges = {"1D":7,"1W":14,"1M":45,"3M":100,"1Y":370};
  let liveFeedEnabled = false;
  let selectedRange = "1D";
  const $ = (s, root=document) => root.querySelector(s);
  const $$ = (s, root=document) => [...root.querySelectorAll(s)];
  const esc = value => String(value ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
  const fmt = (value, symbol) => value == null ? "—" : Number(value).toLocaleString(undefined,{minimumFractionDigits:symbol==="XAUUSD"?2:4,maximumFractionDigits:symbol==="XAUUSD"?2:5});
  async function getJson(url){
    const r=await fetch(url,{headers:{Accept:"application/json"}});
    const j=await r.json();
    if(!r.ok)throw new Error(j.detail||("HTTP "+r.status));
    return j;
  }
  function setFeedLabel(text){
    const el=$(".market-state");
    if(el)el.innerHTML='<span class="status-dot amber"></span>'+esc(text);
  }
  async function checkProvider(){
    try {
      const body=await getJson("/api/v1/providers");
      liveFeedEnabled=(body.items||[]).some(p=>p.id==="twelve_data"&&p.state==="ready");
    } catch(e) { liveFeedEnabled=false; }
    if(liveFeedEnabled){
      setFeedLabel("LICENSED PROVIDER");
      await refreshLiveQuotes();
      await loadLiveChart(selectedRange);
    } else {
      setFeedLabel("DAILY REFERENCE DATA");
      await refreshReferenceQuotes();
      await loadReferenceChart(selectedRange);
    }
  }
  const metadata = {
    XAUUSD:["Gold / US Dollar","METALS / REFERENCE","gold"],
    EURUSD:["Euro / US Dollar","FOREX / REFERENCE","blue"],
    GBPUSD:["Pound / US Dollar","FOREX / REFERENCE","green"],
    USDJPY:["US Dollar / Yen","FOREX / REFERENCE","violet"],
    USDINR:["US Dollar / Rupee","FOREX / REFERENCE","blue"]
  };
  function renderQuotes(quotes, statusLabel){
    const cards=$("#market-cards");
    if(cards) cards.innerHTML=Object.entries(metadata).map(([s,m])=>{
      const q=quotes[s],d=q&&q.data,available=q&&d&&d.price!=null;
      const status=available?(q.status==="live"?"LIVE":statusLabel):"UNAVAILABLE";
      return '<article class="market-card '+(s==="XAUUSD"?"featured":"")+'"><div class="market-top"><span class="asset-icon '+m[2]+'">'+(s==="XAUUSD"?"Au":s.slice(0,1))+'</span><span class="asset-label">'+m[1]+'</span><span class="pill '+(available&&q.status==="live"?"pill-green":"pill-muted")+'">'+status+'</span></div><div class="asset-name">'+m[0]+'</div><div class="asset-symbol">'+s+'</div><div class="price-placeholder">'+(available?fmt(d.price,s):"— — —")+(s==="XAUUSD"?' <small>USD / troy oz</small>':"")+'</div><div class="market-foot"><span>'+(available?"Source: "+esc(q.provider):"Reference unavailable")+'</span><span class="dash">'+(d.reference_date?esc(d.reference_date):d.age_seconds!=null?Math.round(d.age_seconds)+"s":"—")+'</span></div></article>';
    }).join("");
    const table=$("#instrument-table");
    if(table) table.innerHTML=symbols.map(s=>{
      const q=quotes[s],d=q&&q.data,available=q&&d&&d.price!=null;
      return '<tr><td><b>'+s+'</b><small>'+metadata[s][0]+'</small></td><td>'+(s==="XAUUSD"?"Metals":"FX")+'</td><td>'+(available?fmt(d.price,s):"—")+'</td><td>—</td><td><span class="pill '+(available&&q.status==="live"?"pill-green":"pill-muted")+'">'+(available?(q.status==="live"?"LIVE":statusLabel):"UNAVAILABLE")+'</span></td></tr>';
    }).join("");
    $$(".watch-row").forEach(row=>{
      const s=row.querySelector(".watch-symbol strong")?.textContent?.trim(),q=quotes[s],d=q&&q.data,available=q&&d&&d.price!=null;
      const price=row.querySelector(".watch-price strong"),status=row.querySelector(".watch-price small");
      if(price)price.textContent=available?fmt(d.price,s):"—";
      if(status)status.textContent=available?(d.reference_date||"Reference"):"Unavailable";
    });
  }
  async function refreshReferenceQuotes(){
    const results=await Promise.allSettled(symbols.map(s=>getJson("/api/v1/markets/reference/"+s)));
    const quotes={};
    results.forEach((r,i)=>{if(r.status==="fulfilled")quotes[symbols[i]]=r.value;});
    renderQuotes(quotes,"REFERENCE");
  }
  async function refreshLiveQuotes(){
    const liveSymbols=["XAUUSD","EURUSD","GBPUSD","USDJPY","BTCUSD"];
    const results=await Promise.allSettled(liveSymbols.map(s=>getJson("/api/v1/markets/quote/"+s)));
    const quotes={};
    results.forEach((r,i)=>{if(r.status==="fulfilled")quotes[liveSymbols[i]]=r.value;});
    renderQuotes(quotes,"UNAVAILABLE");
  }
  function chartPoints(values){
    const min=Math.min(...values),max=Math.max(...values),span=max-min||1;
    return values.map((v,i)=>(i/(values.length-1)*880+10).toFixed(2)+","+(210-(v-min)/span*180).toFixed(2)).join(" ");
  }
  function renderChart(area, values, label, source, interval){
    if(values.length<2)throw new Error("Not enough observations returned");
    area.innerHTML='<svg class="price-chart" viewBox="0 0 900 240" role="img" aria-label="'+esc(label)+' chart"><path d="M10 30H890 M10 120H890 M10 210H890" stroke="#29313a" stroke-width="1" fill="none"/><polyline points="'+chartPoints(values)+'" fill="none" stroke="#d8ad5a" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/></svg>';
    const footer=$(".chart-footer");
    if(footer)footer.innerHTML='<span>Source: <b>'+esc(source)+'</b></span><span>Observations: <b>'+values.length+'</b></span><span>Type: <b>'+esc(interval)+'</b></span>';
  }
  async function loadReferenceChart(range){
    const area=$("#chart-area");if(!area)return;
    area.textContent="Loading daily gold reference history…";
    try{
      const body=await getJson("/api/v1/markets/reference-history/XAUUSD?days="+(ranges[range]||45));
      const rows=body.data.candles||[],values=rows.map(x=>Number(x.close)).filter(Number.isFinite);
      renderChart(area,values,"XAUUSD daily reference",body.provider,"Daily reference");
    }catch(e){area.textContent="Daily reference chart unavailable: "+e.message+". No sample prices have been substituted.";}
  }
  async function loadLiveChart(range){
    const area=$("#chart-area");if(!area)return;
    const cfg={"1D":["5min",200],"1W":["1h",120],"1M":["4h",180],"3M":["1day",90],"1Y":["1week",52]}[range]||["5min",200];
    area.textContent="Loading verified XAUUSD candles…";
    try{
      const body=await getJson("/api/v1/markets/candles/XAUUSD?interval="+cfg[0]+"&outputsize="+cfg[1]);
      const values=(body.data.candles||[]).map(x=>Number(x.close)).filter(Number.isFinite);
      renderChart(area,values,"XAUUSD historical",body.provider,cfg[0]);
    }catch(e){area.textContent="Historical chart unavailable: "+e.message+". No sample candles have been substituted.";}
  }
  document.addEventListener("click",e=>{
    const b=e.target.closest("[data-range]");if(!b)return;
    e.preventDefault();e.stopPropagation();selectedRange=b.dataset.range;
    $$(".range").forEach(x=>x.classList.toggle("active",x===b));
    liveFeedEnabled?loadLiveChart(selectedRange):loadReferenceChart(selectedRange);
  },true);
  window.addEventListener("load",()=>{
    checkProvider();
    $("#refresh-button")?.addEventListener("click",()=>{checkProvider();});
    window.setInterval(()=>liveFeedEnabled?refreshLiveQuotes():refreshReferenceQuotes(),15*60*1000);
  });
})();