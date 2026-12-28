const $ = (s, root=document) => root.querySelector(s);
const $$ = (s, root=document) => [...root.querySelectorAll(s)];
const toast = (message) => {
  const el = $("#toast"); el.textContent = message; el.classList.add("show");
  window.clearTimeout(toast.timer); toast.timer = window.setTimeout(()=>el.classList.remove("show"),2600);
};
const names = {overview:"Overview",markets:"Markets",macro:"Macro",news:"News & Calendar",quant:"Quant Lab",watchlist:"Watchlist",settings:"Data connections"};
function navigate(view){
  if(!names[view]) return;
  $$(".view").forEach(v=>v.classList.toggle("active",v.id===`view-${view}`));
  $$(".nav-item").forEach(b=>b.classList.toggle("active",b.dataset.view===view));
  $("#breadcrumb-current").textContent=names[view];
  $("#sidebar").classList.remove("open");$("#menu-toggle").setAttribute("aria-expanded","false");
  window.scrollTo({top:0,behavior:matchMedia("(prefers-reduced-motion: reduce)").matches?"auto":"smooth"});
  if(view==="settings"||view==="overview") loadProviders();
}
document.addEventListener("click",e=>{
  const target=e.target.closest("[data-view]");
  if(target){navigate(target.dataset.view);return;}
  const range=e.target.closest("[data-range]");
  if(range){$$(".range").forEach(b=>b.classList.toggle("active",b===range));toast(`${range.dataset.range} selected. Historical candles are not connected yet.`);}
});
$("#menu-toggle").addEventListener("click",()=>{const open=$("#sidebar").classList.toggle("open");$("#menu-toggle").setAttribute("aria-expanded",String(open));});
function updateClock(){
  const now=new Date();
  $("#clock").textContent=now.toISOString().slice(11,19)+" UTC";
  $("#today-label").textContent=now.toLocaleDateString("en-US",{weekday:"short",day:"2-digit",month:"short",year:"numeric",timeZone:"UTC"}).toUpperCase();
}
updateClock();setInterval(updateClock,1000);

async function loadProviders(){
  const table=$("#provider-table"), strip=$("#provider-strip");
  try{
    const res=await fetch("/api/v1/providers",{headers:{Accept:"application/json"}});
    if(!res.ok)throw new Error(`HTTP ${res.status}`);
    const body=await res.json(), items=body.items||[];
    $("#provider-total").textContent=`${items.length} SOURCES`;
    const ready=items.filter(x=>x.state==="ready").length;
    $("#sidebar-provider-count").textContent=`${ready} adapters implemented`;
    if(table)table.innerHTML=items.map(p=>`<tr><td><b>${esc(p.name)}</b><small>${esc(p.id)}</small></td><td>${esc(p.category)}</td><td>${esc(p.auth)}</td><td>${statePill(p.state)}</td><td>${esc(p.detail)}</td></tr>`).join("");
    if(strip)strip.innerHTML=items.slice(0,6).map(p=>`<div class="provider-chip"><strong>${esc(p.id.toUpperCase())}</strong><small>${esc(p.category)}</small><div class="status-line"><span class="status-dot ${p.state==="ready"?"":"amber"}"></span>${p.state==="ready"?"Adapter implemented":p.state==="planned"?"Planned":"Not configured"}</div></div>`).join("");
  }catch(err){
    $("#sidebar-provider-count").textContent="Registry unavailable";
    if(table)table.innerHTML=`<tr><td colspan="5">Unable to load provider registry: ${esc(err.message)}</td></tr>`;
    if(strip)strip.innerHTML='<div class="provider-loading">Provider registry unavailable. Check the API server.</div>';
  }
}
function statePill(state){
  const label={ready:"Adapter ready",planned:"Planned",blocked:"Not configured"}[state]||state;
  return `<span class="pill ${state==="ready"?"pill-green":"pill-muted"}">${esc(label)}</span>`;
}
function esc(value){return String(value??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));}
$("#refresh-button").addEventListener("click",async()=>{await loadProviders();toast("Source registry refreshed.");});
$("#refresh-providers")?.addEventListener("click",async()=>{await loadProviders();toast("Provider status refreshed.");});
$("#load-providers")?.addEventListener("click",async()=>{await loadProviders();toast("Provider registry refreshed.");});
$("#fred-form")?.addEventListener("submit",async e=>{
  e.preventDefault();
  const id=$("#fred-series").value.trim().toUpperCase(), out=$("#macro-result");
  if(!/^[A-Z0-9._-]{1,32}$/.test(id)){out.textContent="Enter a valid FRED series identifier.";return;}
  out.textContent="Requesting data from FRED…";
  try{
    const res=await fetch(`/api/v1/macro/fred/${encodeURIComponent(id)}`);
    const body=await res.json();
    if(!res.ok)throw new Error(body.detail||`HTTP ${res.status}`);
    out.textContent=JSON.stringify(body,null,2);
  }catch(err){out.textContent=`Data request unavailable: ${err.message}\n\nConfigure FRED_API_KEY on the server. No sample values have been substituted.`;}
});
loadProviders();

$("#calendar-form")?.addEventListener("submit",async e=>{
  e.preventDefault();
  const out=$("#calendar-result"), params=new URLSearchParams();
  const start=$("#calendar-start").value, end=$("#calendar-end").value;
  if(start)params.set("realtime_start",start);if(end)params.set("realtime_end",end);
  out.textContent="Requesting official release-date reference…";
  try{
    const res=await fetch(`/api/v1/calendar/fred/releases?${params.toString()}`,{headers:{Accept:"application/json"}}), body=await res.json();
    if(!res.ok)throw new Error(body.detail||`HTTP ${res.status}`);
    const rows=body.data.release_dates||[];
    out.textContent=rows.length?rows.map(x=>`${x.date||"Date unavailable"}  ·  ${x.release_name||"Unnamed release"}`).join("\\n"):`No release dates returned.\\n\\n${body.note||""}`;
    out.textContent+=`\\n\\nSource: ${body.source_url}\\nRetrieved: ${body.retrieved_at}\\nNote: ${body.note||""}`;
  }catch(err){out.textContent=`Calendar unavailable: ${err.message}\\n\\nConfigure FRED_API_KEY on the server. No release dates have been invented.`;}
});

$("#position-form")?.addEventListener("submit",async e=>{
  e.preventDefault();
  const form=e.currentTarget, out=$("#position-result"), values=Object.fromEntries(new FormData(form).entries());
  for(const key of ["account_equity","risk_percent","entry_price","stop_price","contract_size","quote_to_account_rate","estimated_cost_per_unit"]) values[key]=Number(values[key]);
  values.target_price=values.target_price?Number(values.target_price):null;
  out.textContent="Calculating position size…";
  try{
    const res=await fetch("/api/v1/quant/position-size",{method:"POST",headers:{"Content-Type":"application/json","Accept":"application/json"},body:JSON.stringify(values)});
    const body=await res.json();
    if(!res.ok)throw new Error(body.detail?.[0]?.msg||body.detail||`HTTP ${res.status}`);
    const d=body.data;
    out.textContent=[
      `Risk budget: ${d.account_currency_risk_budget.toLocaleString(undefined,{maximumFractionDigits:2})}`,
      `Position: ${d.units.toLocaleString(undefined,{maximumFractionDigits:4})} units · ${d.lots.toLocaleString(undefined,{maximumFractionDigits:6})} lots`,
      `Estimated total risk: ${d.total_estimated_risk_account_currency.toLocaleString(undefined,{maximumFractionDigits:2})}`,
      `Notional: ${d.notional_account_currency.toLocaleString(undefined,{maximumFractionDigits:2})}`,
      `Reward / risk: ${d.reward_to_risk===null?"Not supplied":`${d.reward_to_risk}:1`}`,
      "",`Assumptions: ${JSON.stringify(d.assumptions,null,2)}`,
      "", "Research calculator only. Verify broker contract size, currency conversion, commissions, slippage, margin and stop execution before trading."
    ].join("\\n");
  }catch(err){out.textContent=`Unable to calculate: ${err.message}`;}
});

if ("serviceWorker" in navigator && location.protocol !== "file:") {
  window.addEventListener("load", () => navigator.serviceWorker.register("/sw.js").catch(() => {}));
}
