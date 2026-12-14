"""Page HTML du dashboard de tests — servie par FastAPI."""

DASHBOARD_HTML = r"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Tests — LA CASE BLEUE</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:wght@500;600;700&family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.min.js"></script>
<style>
:root{--navy:#102b35;--teal:#176b63;--gold:#c99c55;--cream:#f7f5ef;--ink:#24343a;--muted:#78878a;--line:#e4e9e5;--red:#b74e43;--serif:'Playfair Display',Georgia,serif;--shadow:0 12px 32px rgba(16,43,53,.08)}
*{box-sizing:border-box}
body{margin:0;background:var(--cream);color:var(--ink);font:14px Inter,system-ui,sans-serif;-webkit-font-smoothing:antialiased}
button{font:inherit;cursor:pointer;border:0}
a{color:inherit;text-decoration:none}
[hidden]{display:none!important}
.t-header{background:linear-gradient(120deg,#0b2028,#143a45);color:#fff;position:sticky;top:0;z-index:10;box-shadow:0 6px 22px rgba(0,0,0,.15)}
.t-header-in{max-width:1280px;margin:auto;padding:18px 28px;display:flex;justify-content:space-between;align-items:center;gap:20px;flex-wrap:wrap}
.t-brand{display:flex;gap:11px;align-items:center}
.t-brand .mark{width:40px;height:40px;border-radius:12px;background:linear-gradient(135deg,#d9b06a,#c99c55);color:#122e36;display:grid;place-items:center;font:900 22px Georgia,serif;box-shadow:0 6px 16px rgba(201,156,85,.35)}
.t-brand b{display:block;font:700 15px var(--serif);letter-spacing:1.6px}
.t-brand small{display:block;font-size:9px;letter-spacing:2px;text-transform:uppercase;color:#93aaa5;margin-top:4px}
.t-header-actions{display:flex;gap:10px;align-items:center;flex-wrap:wrap}
.t-meta{font-size:11.5px;color:#a9bfba}
.t-meta b{color:var(--gold);font-weight:700}
.t-btn{background:var(--gold);color:#142a31;border-radius:9px;padding:11px 16px;font-size:11px;font-weight:700;letter-spacing:1.2px;text-transform:uppercase;transition:.2s;display:inline-flex;align-items:center;gap:6px}
.t-btn:hover{background:#dbb06b;transform:translateY(-1px)}
.t-btn:disabled{opacity:.6;cursor:not-allowed;transform:none}
.t-btn.ghost{background:rgba(255,255,255,.08);color:#d7e3e0;border:1px solid rgba(255,255,255,.18)}
.t-btn.ghost:hover{background:rgba(255,255,255,.14)}
.t-wrap{max-width:1280px;margin:auto;padding:26px 28px 60px}
.t-loader{text-align:center;padding:70px 20px;color:var(--muted);font-size:13px}
.t-empty{text-align:center;padding:70px 30px;background:#fff;border-radius:22px;box-shadow:var(--shadow);max-width:560px;margin:40px auto}
.t-empty-icon{font-size:56px;margin-bottom:12px}
.t-empty h2{font:600 26px var(--serif);color:var(--navy);margin:0 0 8px}
.t-empty p{color:var(--muted);font-size:13.5px;line-height:1.6;margin:0 0 22px}
.t-stats{display:grid;grid-template-columns:repeat(4,1fr);gap:16px;margin-bottom:22px}
.t-stat{background:#fff;border:1px solid var(--line);border-radius:16px;padding:20px;box-shadow:var(--shadow);position:relative;overflow:hidden;transition:.25s}
.t-stat:hover{transform:translateY(-2px)}
.t-stat::before{content:"";position:absolute;left:0;top:0;bottom:0;width:4px;background:var(--navy)}
.t-stat.total::before{background:var(--navy)}
.t-stat.pass::before{background:var(--teal)}
.t-stat.fail::before{background:var(--red)}
.t-stat.time::before{background:var(--gold)}
.t-stat-label{font-size:10px;letter-spacing:1.6px;text-transform:uppercase;color:var(--muted);font-weight:700}
.t-stat-value{font:700 38px/1 var(--serif);color:var(--navy);margin:8px 0 6px}
.t-stat.pass .t-stat-value{color:var(--teal)}
.t-stat.fail .t-stat-value{color:var(--red)}
.t-stat.time .t-stat-value{color:#a37a33}
.t-stat-sub{font-size:11.5px;color:var(--muted)}
.t-grid{display:grid;grid-template-columns:1fr 1fr;gap:18px;margin-bottom:18px}
.t-card{background:#fff;border:1px solid var(--line);border-radius:18px;padding:22px;box-shadow:var(--shadow);margin-bottom:18px}
.t-card-wide{grid-column:1/-1}
.t-card-head{display:flex;justify-content:space-between;align-items:baseline;margin-bottom:14px;flex-wrap:wrap;gap:8px}
.t-card-head h3{font:600 19px var(--serif);color:var(--navy);margin:0}
.t-card-sub{font-size:11px;letter-spacing:1px;text-transform:uppercase;color:var(--muted);font-weight:600}
.t-chart-wrap{position:relative;height:280px}
.t-chart-tall{height:420px}
canvas{max-width:100%}
.t-failed-list{display:grid;gap:10px}
.t-fail-item{border-left:3px solid var(--red);background:#fdf3f1;padding:12px 14px;border-radius:10px;font-size:12.5px}
.t-fail-item b{color:#a34c42;display:block;margin-bottom:6px}
.t-fail-item code{font-family:ui-monospace,Consolas,monospace;font-size:11px;color:#5c3a35;display:block;white-space:pre-wrap;word-break:break-word;background:#fff;padding:8px 10px;border-radius:6px;max-height:120px;overflow:auto;margin-top:6px}
.t-tests{display:grid;gap:10px}
.t-module{border:1px solid var(--line);border-radius:12px;overflow:hidden}
.t-module-head{display:flex;align-items:center;justify-content:space-between;padding:12px 14px;background:#fafbf9;cursor:pointer;font-weight:700;font-size:13px;color:var(--navy);transition:.15s;user-select:none}
.t-module-head:hover{background:#f2f5f1}
.t-module-name{display:flex;align-items:center;gap:8px}
.t-module-name .chev{color:var(--muted);font-size:11px;transition:.2s;display:inline-block}
.t-module.open .chev{transform:rotate(90deg)}
.t-module-count{display:flex;gap:8px;font-size:11px;color:var(--muted);font-weight:500}
.t-module-count .ok{color:var(--teal);font-weight:700}
.t-module-count .ko{color:var(--red);font-weight:700}
.t-module-body{display:none;background:#fff}
.t-module.open .t-module-body{display:block}
.t-test{display:flex;justify-content:space-between;align-items:center;padding:9px 14px;border-top:1px solid #f0f2ef;font-size:12.5px;gap:14px}
.t-test:first-child{border-top:0}
.t-test-left{display:flex;align-items:center;gap:10px;min-width:0}
.t-test-dot{width:9px;height:9px;border-radius:50%;flex-shrink:0}
.t-test.passed .t-test-dot{background:var(--teal)}
.t-test.failed .t-test-dot{background:var(--red)}
.t-test.skipped .t-test-dot{background:var(--gold)}
.t-test-name{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.t-test-marker{font-size:9.5px;letter-spacing:.8px;text-transform:uppercase;padding:2px 7px;border-radius:10px;background:#eef4f0;color:var(--teal);font-weight:700;margin-left:4px}
.t-test-marker.integration{background:#fff2df;color:#a36c21}
.t-test-marker.functional{background:#edf1fa;color:#526ba3}
.t-test-duration{font-size:11px;color:var(--muted);font-variant-numeric:tabular-nums;flex-shrink:0}
.t-card-footer{padding:18px 22px;background:#0b2028;color:#a9bfba;border:0}
.t-footer{display:flex;justify-content:space-between;align-items:center;gap:14px;flex-wrap:wrap;font-size:11.5px}
.t-footer b{color:#fff;font-family:var(--serif);letter-spacing:1.4px}
.t-sep{color:#4b6168;margin:0 6px}
.t-link{color:var(--gold);font-weight:600;text-decoration:none}
.t-link:hover{text-decoration:underline}
.t-toast{position:fixed;left:50%;bottom:26px;transform:translate(-50%,20px);background:var(--navy);color:#fff;padding:13px 22px;border-radius:30px;font-size:12.5px;font-weight:600;box-shadow:0 16px 40px rgba(0,0,0,.3);opacity:0;pointer-events:none;transition:.3s;z-index:100}
.t-toast.show{opacity:1;transform:translate(-50%,0)}
@media(max-width:900px){.t-stats{grid-template-columns:repeat(2,1fr)}.t-grid{grid-template-columns:1fr}.t-stat-value{font-size:32px}}
@media(max-width:600px){.t-wrap{padding:16px 16px 40px}.t-header-in{padding:14px 16px}.t-btn{padding:9px 12px;font-size:10px}.t-chart-wrap{height:240px}.t-chart-tall{height:340px}}
</style>
</head>
<body>
<header class="t-header">
  <div class="t-header-in">
    <div class="t-brand">
      <div class="mark">C</div>
      <div><b>LA CASE BLEUE</b><small>Suite de tests · Tableau de bord</small></div>
    </div>
    <div class="t-header-actions">
      <span class="t-meta" id="tMeta">Chargement...</span>
      <button class="t-btn ghost" id="tRefresh">Actualiser</button>
      <button class="t-btn" id="tRun">Lancer les tests</button>
    </div>
  </div>
</header>
<main class="t-wrap">
  <div class="t-loader" id="tLoader">Chargement des résultats...</div>
  <div class="t-empty" id="tEmpty" hidden>
    <div class="t-empty-icon">🧪</div>
    <h2>Aucun résultat pour l'instant</h2>
    <p>Lance la suite de tests pour voir les résultats s'afficher ici.</p>
    <button class="t-btn" onclick="runTests()">Lancer les tests</button>
  </div>
  <div id="tContent" hidden>
    <section class="t-stats">
      <div class="t-stat total"><div class="t-stat-label">Total</div><div class="t-stat-value" id="statTotal">—</div><div class="t-stat-sub">tests collectés</div></div>
      <div class="t-stat pass"><div class="t-stat-label">Réussis</div><div class="t-stat-value" id="statPassed">—</div><div class="t-stat-sub" id="statPassedPct">—</div></div>
      <div class="t-stat fail"><div class="t-stat-label">Échoués</div><div class="t-stat-value" id="statFailed">—</div><div class="t-stat-sub" id="statFailedPct">—</div></div>
      <div class="t-stat time"><div class="t-stat-label">Durée</div><div class="t-stat-value" id="statDuration">—</div><div class="t-stat-sub">secondes</div></div>
    </section>
    <section class="t-grid">
      <div class="t-card"><div class="t-card-head"><h3>Répartition</h3><span class="t-card-sub">Pass / Fail / Skip</span></div><div class="t-chart-wrap"><canvas id="chartDonut"></canvas></div></div>
      <div class="t-card"><div class="t-card-head"><h3>Par type de test</h3><span class="t-card-sub">unit · integration · functional</span></div><div class="t-chart-wrap"><canvas id="chartMarker"></canvas></div></div>
    </section>
    <section class="t-card t-card-wide"><div class="t-card-head"><h3>Par module</h3><span class="t-card-sub">Nombre de tests par fichier</span></div><div class="t-chart-wrap t-chart-tall"><canvas id="chartModule"></canvas></div></section>
    <section class="t-card" id="failedSection" hidden><div class="t-card-head"><h3>Tests en échec</h3><span class="t-card-sub" id="failedCount">—</span></div><div class="t-failed-list" id="failedList"></div></section>
    <section class="t-card"><div class="t-card-head"><h3>Tous les tests</h3><span class="t-card-sub">Clique sur un module pour le déplier</span></div><div class="t-tests" id="tTests"></div></section>
    <section class="t-card t-card-footer">
      <div class="t-footer">
        <div><b>LA CASE BLEUE</b> · Suite de tests <span class="t-sep">·</span> <span id="tFooterTimestamp">—</span></div>
        <div><a href="/" class="t-link">← Retour au site</a><span class="t-sep">·</span><a href="/admin.html" class="t-link">Espace gérant</a></div>
      </div>
    </section>
  </div>
</main>
<div id="tToast" class="t-toast"></div>
<script>
let chartDonut, chartMarker, chartModule;
const $ = s => document.querySelector(s);
function showToast(msg){const t=$('#tToast');t.textContent=msg;t.classList.add('show');clearTimeout(showToast._t);showToast._t=setTimeout(()=>t.classList.remove('show'),3000);}
function fmtDate(iso){if(!iso)return '—';return new Date(iso).toLocaleString('fr-FR',{day:'2-digit',month:'2-digit',year:'numeric',hour:'2-digit',minute:'2-digit'});}
function destroyCharts(){[chartDonut,chartMarker,chartModule].forEach(c=>c&&c.destroy());chartDonut=chartMarker=chartModule=null;}
function escapeHtml(s){return String(s).replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]));}
async function loadResults(){
  $('#tLoader').hidden=false;$('#tEmpty').hidden=true;$('#tContent').hidden=true;
  try{
    const r=await fetch('/api/tests/results');
    if(r.status===404){$('#tLoader').hidden=true;$('#tEmpty').hidden=false;$('#tMeta').textContent='Aucun résultat';return;}
    if(!r.ok)throw new Error('HTTP '+r.status);
    renderDashboard(await r.json());
  }catch(e){$('#tLoader').hidden=true;$('#tEmpty').hidden=false;$('#tMeta').textContent='Erreur : '+e.message;console.error(e);}
}
function renderDashboard(d){
  const s=d.summary;
  $('#tMeta').innerHTML='Dernier run : <b>'+fmtDate(d.timestamp)+'</b> · <b>'+d.duration+'s</b>';
  $('#statTotal').textContent=s.total;$('#statPassed').textContent=s.passed;$('#statFailed').textContent=s.failed;$('#statDuration').textContent=d.duration;
  const pct=n=>s.total?Math.round(n/s.total*100)+' %':'—';
  $('#statPassedPct').textContent=pct(s.passed)+' du total';
  $('#statFailedPct').textContent=s.failed?pct(s.failed)+' du total':'Aucun échec';
  destroyCharts();renderDonut(s);renderMarkerChart(d.by_marker);renderModuleChart(d.by_module);
  const failed=d.tests.filter(t=>t.outcome==='failed');
  if(failed.length){
    $('#failedSection').hidden=false;
    $('#failedCount').textContent=failed.length+' test'+(failed.length>1?'s':'');
    $('#failedList').innerHTML=failed.map(t=>'<div class="t-fail-item"><b>'+escapeHtml(t.module)+' → '+escapeHtml(t.name)+'</b>'+(t.error?'<code>'+escapeHtml(t.error)+'</code>':'')+'</div>').join('');
  }else{$('#failedSection').hidden=true;}
  const byModule={};d.tests.forEach(t=>{(byModule[t.module]=byModule[t.module]||[]).push(t);});
  $('#tTests').innerHTML=Object.keys(byModule).sort().map(mod=>{
    const tests=byModule[mod],p=tests.filter(t=>t.outcome==='passed').length,f=tests.filter(t=>t.outcome==='failed').length;
    return '<div class="t-module"><div class="t-module-head" onclick="this.parentElement.classList.toggle(\'open\')"><span class="t-module-name"><span class="chev">▶</span> '+escapeHtml(mod)+'</span><span class="t-module-count"><span class="ok">✓ '+p+'</span>'+(f?'<span class="ko">✗ '+f+'</span>':'')+'<span>· '+tests.length+' total</span></span></div><div class="t-module-body">'+tests.map(t=>'<div class="t-test '+t.outcome+'"><div class="t-test-left"><span class="t-test-dot"></span><span class="t-test-name">'+escapeHtml(t.name)+'</span>'+t.markers.map(m=>'<span class="t-test-marker '+m+'">'+m+'</span>').join('')+'</div><span class="t-test-duration">'+t.duration.toFixed(3)+'s</span></div>').join('')+'</div></div>';
  }).join('');
  $('#tFooterTimestamp').textContent=fmtDate(d.timestamp);
  $('#tLoader').hidden=true;$('#tContent').hidden=false;
}
function renderDonut(s){
  chartDonut=new Chart($('#chartDonut'),{type:'doughnut',data:{labels:['Réussis','Échoués','Ignorés'],datasets:[{data:[s.passed,s.failed,s.skipped],backgroundColor:['#176b63','#b74e43','#c99c55'],borderWidth:0,hoverOffset:8}]},options:{responsive:true,maintainAspectRatio:false,cutout:'66%',plugins:{legend:{position:'bottom',labels:{padding:16,font:{family:'Inter',size:12},usePointStyle:true,pointStyle:'circle'}},tooltip:{callbacks:{label:c=>' '+c.label+' : '+c.raw+' ('+(s.total?Math.round(c.raw/s.total*100):0)+'%)'}}}}});
}
function renderMarkerChart(byMarker){
  const order=['unit','integration','functional','load'],labels=order.filter(m=>byMarker[m]);
  chartMarker=new Chart($('#chartMarker'),{type:'bar',data:{labels,datasets:[{label:'Réussis',data:labels.map(m=>byMarker[m].passed),backgroundColor:'#176b63',borderRadius:6},{label:'Échoués',data:labels.map(m=>byMarker[m].failed),backgroundColor:'#b74e43',borderRadius:6}]},options:{responsive:true,maintainAspectRatio:false,scales:{x:{stacked:true,grid:{display:false}},y:{stacked:true,beginAtZero:true,ticks:{precision:0},grid:{color:'#eef1ed'}}},plugins:{legend:{position:'bottom',labels:{font:{family:'Inter',size:12},usePointStyle:true,pointStyle:'circle',padding:14}}}}});
}
function renderModuleChart(byModule){
  const entries=Object.entries(byModule).sort((a,b)=>b[1].total-a[1].total).slice(0,12);
  chartModule=new Chart($('#chartModule'),{type:'bar',data:{labels:entries.map(([m])=>m.replace('.py','')),datasets:[{label:'Tests',data:entries.map(([,v])=>v.total),backgroundColor:'#102b35',borderRadius:6,barThickness:20}]},options:{indexAxis:'y',responsive:true,maintainAspectRatio:false,plugins:{legend:{display:false},tooltip:{callbacks:{afterLabel:c=>'Durée cumulée : '+entries[c.dataIndex][1].duration.toFixed(2)+' s'}}},scales:{x:{beginAtZero:true,ticks:{precision:0},grid:{color:'#eef1ed'}},y:{grid:{display:false}}}}});
}
async function runTests(){
  const btn=$('#tRun');btn.disabled=true;const old=btn.innerHTML;btn.innerHTML='Exécution...';showToast('Tests en cours...');
  try{
    const r=await fetch('/api/tests/run',{method:'POST'});
    const body=await r.json().catch(()=>({}));
    if(!r.ok)showToast('Erreur : '+(body.detail||r.status));
    else if(body.ok)showToast('Tous les tests ont réussi');
    else showToast('Certains tests ont échoué');
    await loadResults();
  }catch(e){showToast('Erreur réseau : '+e.message);}
  finally{btn.disabled=false;btn.innerHTML=old;}
}
document.addEventListener('DOMContentLoaded',()=>{$('#tRefresh').addEventListener('click',loadResults);$('#tRun').addEventListener('click',runTests);loadResults();});
</script>
</body>
</html>
"""