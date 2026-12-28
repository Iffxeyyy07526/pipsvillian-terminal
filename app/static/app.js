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

if ("serviceWorker" in navigator && location.protocol !== "file:") {
  window.addEventListener("load", () => navigator.serviceWorker.register("/sw.js").catch(() => {}));
}
