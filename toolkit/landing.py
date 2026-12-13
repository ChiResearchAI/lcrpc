"""Build index.html: the interactive landing page for the toolkit (works offline and on GitHub Pages).

All numbers come from data/raw/ and outputs/industry_screen/industry_screen.csv; nothing is typed in by hand.
"""
import csv, json
from .common import ROOT, OUT, read, num
from .config import TOWNS, LODES_SECTORS


def _towns():
    pep = {r["ctycsub"]: r for r in read("pep_towns.csv")}
    wac = {r["ctycsub"]: r for r in read("lodes2024_wac_by_town.csv")}
    rac = {r["ctycsub"]: r for r in read("lodes2024_rac_by_town.csv")}
    od = {r["ctycsub"]: r for r in read("lodes2024_od_by_town.csv")}
    acs = {r["geo"]: r for r in read("acs2024_housing_income.csv")}
    out = []
    for code, name in TOWNS.items():
        p, w, r, o, a = pep.get(code, {}), wac.get(code, {}), rac.get(code, {}), od.get(code, {}), acs.get(code, {})
        pops = [int(p[str(y)]) for y in range(2020, 2026) if p.get(str(y))]
        sectors = sorted(((LODES_SECTORS[k], int(w[k])) for k in LODES_SECTORS if w.get(k)), key=lambda t: -t[1])
        hu = num(a.get("housing_units")) or 0
        res = num(r.get("C000")) or 0
        out.append({
            "code": code, "name": name, "pop": pops,
            "jobs": int(w["C000"]) if w.get("C000") else 0,
            "jobs55": int(w["CA03"]) if w.get("CA03") else 0,
            "residents_employed": int(res),
            "res55": int(r["CA03"]) if r.get("CA03") else 0,
            "res_work_in_county": int(o["res_work_in_county"]) if o.get("res_work_in_county") else None,
            "res_workers_od": int(o["res_workers"]) if o.get("res_workers") else None,
            "res_work_same_town": int(o["res_work_same_town"]) if o.get("res_work_same_town") else None,
            "income": num(a.get("median_hh_income")), "home_value": num(a.get("median_home_value")),
            "housing_units": hu, "seasonal": num(a.get("seasonal_vacant")),
            "owner": num(a.get("owner_occupied")), "occupied": num(a.get("occupied_units")),
            "sectors": [s for s in sectors if s[1] > 0][:5],
        })
    return out


def _county():
    pep = [r for r in read("pep_county.csv")]
    age = read("pep_age_county.csv")
    laus = [r for r in read("laus_monthly.csv")]
    q = read("qcew_annual.csv")
    sectors = {}
    for r in q:
        if r["ownership"] == "private" and r["industry_code"] != "10" and r["employment"]:
            sectors.setdefault(r["industry"], {})[f'{r["area"]}_{r["year"]}'] = {
                "emp": int(r["employment"]), "pay": int(r["avg_annual_pay"]),
                "lq": num(r["location_quotient"])}
    totals = {f'{r["area"]}_{r["year"]}': {"emp": int(r["employment"]), "pay": int(r["avg_annual_pay"])}
              for r in q if r["ownership"] == "total" and r["employment"]}
    return {
        "pep": [{"area": r["area"], "year": int(r["year"]), "pop": int(r["population"]),
                 "natural": int(r["natural_change"]), "intl": int(r["international_migration"]),
                 "domestic": int(r["domestic_migration"])} for r in pep],
        "age": [{"year": int(r["year"]), "pop": int(r["population"]), "a65": int(r["age65plus"]),
                 "median": float(r["median_age"])} for r in age],
        "laus": [{"year": int(r["year"]), "month": int(r["month"]), "lf": int(r["labor_force"]),
                  "unemp": int(r["unemployed"])} for r in laus],
        "sectors": sectors, "totals": totals,
    }


def _screen():
    p = OUT / "industry_screen" / "industry_screen.csv"
    with open(p, newline="") as f:
        rows = list(csv.DictReader(f))
    keep = []
    for r in rows:
        keep.append({"naics": r["naics3"], "name": r["industry"], "j19": int(r["jobs_2019"]),
                     "j24": int(r["jobs_2024"]), "cty": num(r["county_change_pct"]),
                     "me": num(r["maine_change_pct"]), "lq": num(r["lq_2024"]),
                     "pay": int(r["avg_pay_2024"]), "payrel": num(r["pay_vs_county_pct"]), "group": r["group"]})
    return keep


def build():
    data = {"towns": _towns(), "county": _county(), "screen": _screen()}
    html = TEMPLATE.replace("/*__DATA__*/null", json.dumps(data, separators=(",", ":")))
    (ROOT / "index.html").write_text(html, encoding="utf-8")
    print("  index.html (interactive landing page)")


TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Lincoln County, Maine — Economic Baseline Explorer (working example)</title>
<style>
:root{--surface:#ffffff;--surface2:#f6f7f9;--ink:#191919;--ink2:#5c5c5c;--grid:#e6e6e6;--line:#d9dce1;
--s1:#257de0;--s2:#f47230;--s3:#00b894;--s4:#f2a600;--muted:#b4b4b4;--accent:#1757ac}
@media (prefers-color-scheme: dark){:root{--surface:#191919;--surface2:#222326;--ink:#efefef;--ink2:#a3a3a3;--grid:#333;--line:#3a3d42;
--s1:#338ced;--s2:#e76624;--s3:#00a888;--s4:#d28e05;--muted:#6b6b6b;--accent:#84b9f3}}
*{box-sizing:border-box}
body{margin:0;font:15px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;background:var(--surface2);color:var(--ink)}
a{color:var(--accent)}
header{background:var(--surface);border-bottom:1px solid var(--line);padding:22px 28px 16px}
.banner{display:inline-block;font-size:12px;letter-spacing:.02em;color:var(--ink2);border:1px solid var(--line);border-radius:999px;padding:2px 10px;margin-bottom:8px}
h1{font-size:26px;margin:0 0 4px;font-weight:650}
h2{font-size:18px;margin:0 0 2px;font-weight:620}
.sub{color:var(--ink2);margin:0}
nav{display:flex;gap:6px;flex-wrap:wrap;margin-top:14px}
nav a{font-size:13px;text-decoration:none;border:1px solid var(--line);border-radius:6px;padding:5px 10px;background:var(--surface2);color:var(--ink)}
nav a:hover{border-color:var(--accent)}
main{max-width:1240px;margin:0 auto;padding:20px 20px 60px}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px;margin-bottom:18px}
.kpi{background:var(--surface);border:1px solid var(--line);border-radius:10px;padding:14px 16px}
.kpi .v{font-size:28px;font-weight:650;line-height:1.1}
.kpi .l{color:var(--ink2);font-size:13px}
.kpi .d{font-size:13px;margin-top:4px;color:var(--ink2)}
.card{background:var(--surface);border:1px solid var(--line);border-radius:10px;padding:18px;margin-bottom:18px}
.row{display:grid;grid-template-columns:1fr 1fr;gap:18px}
@media(max-width:900px){.row{grid-template-columns:1fr}}
.controls{display:flex;gap:10px;flex-wrap:wrap;align-items:center;margin:10px 0}
select,button{font:inherit;font-size:14px;padding:5px 8px;border:1px solid var(--line);border-radius:6px;background:var(--surface);color:var(--ink)}
button.seg{border-radius:0;margin-left:-1px}button.seg:first-child{border-radius:6px 0 0 6px}button.seg:last-child{border-radius:0 6px 6px 0}
button.seg.on{background:var(--ink);color:var(--surface);border-color:var(--ink)}
.src{color:var(--ink2);font-size:12px;margin-top:8px}
svg text{fill:var(--ink2);font-size:11px}
svg .lbl{fill:var(--ink);font-size:12px}
.tt{position:fixed;pointer-events:none;background:var(--surface);color:var(--ink);border:1px solid var(--line);box-shadow:0 4px 14px rgba(0,0,0,.12);border-radius:8px;padding:8px 10px;font-size:13px;display:none;z-index:10;max-width:280px}
.tt b{display:block;margin-bottom:2px}
.town-grid{display:grid;grid-template-columns:minmax(300px,1fr) 1.15fr;gap:18px}
@media(max-width:900px){.town-grid{grid-template-columns:1fr}}
.facts{display:grid;grid-template-columns:repeat(2,1fr);gap:10px;margin:12px 0}
.fact{border:1px solid var(--line);border-radius:8px;padding:9px 11px}
.fact .v{font-size:20px;font-weight:620}.fact .l{font-size:12px;color:var(--ink2)}.fact .c{font-size:12px;color:var(--ink2)}
table{border-collapse:collapse;width:100%;font-size:13px}
th,td{padding:6px 8px;border-bottom:1px solid var(--grid);text-align:right;white-space:nowrap}
th:first-child,td:first-child,th.t,td.t{text-align:left}
td:first-child{white-space:normal;min-width:180px}
th{cursor:pointer;user-select:none;color:var(--ink2);font-weight:600;position:sticky;top:0;background:var(--surface)}
th:hover{color:var(--ink)}
.tablewrap{max-height:460px;overflow:auto;border:1px solid var(--grid);border-radius:8px}
.chip{display:inline-flex;align-items:center;gap:6px;font-size:12px;color:var(--ink)}
.sw{width:10px;height:10px;border-radius:50%;display:inline-block}
.legend{display:flex;gap:14px;flex-wrap:wrap;margin:6px 0}
.note{font-size:13px;color:var(--ink2)}
footer{max-width:1240px;margin:0 auto;padding:0 20px 40px;color:var(--ink2);font-size:12px}
</style>
</head>
<body>
<header>
  <div class="banner">Working example · prepared by ChiResearch Technologies, LLC for the LCRPC Economic Development Study &amp; Strategy proposal · December 2026 · not an LCRPC product</div>
  <h1>Lincoln County, Maine — Economic Baseline Explorer</h1>
  <p class="sub">Population, jobs, pay, seasonality and a first-pass target-industry screen for the county and its 19 towns, built entirely from public Census Bureau and BLS data. Every chart is interactive; hover for values, click a town to see its profile.</p>
  <nav>
    <a href="#towns">Towns</a><a href="#people">Population</a><a href="#work">Jobs &amp; pay</a><a href="#season">Seasonality</a><a href="#screen">Industry screen</a>
    <a href="outputs/town_profiles/index.html">19 town profiles</a>
    <a href="outputs/Town_Profiles_All_19.pdf">Town profiles (PDF)</a>
    <a href="outputs/metrics_dashboard.html">Metrics dashboard</a>
    <a href="outputs/industry_screen/industry_screen.html">Industry screen (full)</a>
    <a href="outputs/action_plan_workbook.xlsx">Action-plan workbook (Excel)</a>
    <a href="#method">How it is built</a>
  </nav>
</header>
<main>
  <section class="kpis" id="kpis"></section>

  <section class="card" id="towns">
    <h2>The 19 towns</h2>
    <p class="note">Pick a measure to rank the towns. Click any bar (or use the list) to open that town's snapshot.</p>
    <div class="controls">
      <label>Measure <select id="metric"></select></label>
      <label>Town <select id="townSel"></select></label>
    </div>
    <div class="town-grid">
      <div id="rank"></div>
      <div id="townPanel"></div>
    </div>
    <div class="src">Sources: Census Bureau Population Estimates (Vintage 2025, subcounty); LEHD LODES 8 (2024, jobs by workplace and residence); ACS 5-year 2020–2024 (income, home value, housing). Small towns carry wide ACS margins of error; read town ACS values as indicative.</div>
  </section>

  <section class="row" id="people">
    <div class="card">
      <h2>Population, 2020–2025</h2>
      <p class="note">Indexed to 2020 = 100, so the county and Maine sit on one scale.</p>
      <div id="popChart"></div>
      <div class="src">Source: Census Bureau Population Estimates, Vintage 2025.</div>
    </div>
    <div class="card">
      <h2>Where growth comes from</h2>
      <p class="note">Annual components of change, Lincoln County. Deaths outnumber births; people moving in from elsewhere in the U.S. carry the growth.</p>
      <div id="compChart"></div>
      <div class="src">Source: Census Bureau Population Estimates, Vintage 2025 (components of change).</div>
    </div>
  </section>

  <section class="card" id="work">
    <h2>Jobs and pay by sector</h2>
    <div class="controls">
      <span>Show</span>
      <button class="seg on" data-m="emp">Jobs</button><button class="seg" data-m="pay">Average annual pay</button><button class="seg" data-m="lq">Concentration (LQ)</button>
      <label style="margin-left:10px">Year <select id="sectYear"><option>2024</option><option>2019</option></select></label>
    </div>
    <div id="sectChart"></div>
    <div class="src">Source: BLS Quarterly Census of Employment and Wages, annual averages, private ownership. Location quotient (LQ) compares the sector's share of county jobs with its national share; above 1 means more concentrated than the U.S.</div>
  </section>

  <section class="row" id="season">
    <div class="card">
      <h2>Unemployment rate by month</h2>
      <p class="note">The winter peak and summer trough show how seasonal the county's labor market is.</p>
      <div class="legend" id="lausLegend"></div>
      <div id="urChart"></div>
      <div class="src">Source: BLS Local Area Unemployment Statistics, not seasonally adjusted. 2025 runs through the latest month published.</div>
    </div>
    <div class="card">
      <h2>Labor force by month</h2>
      <p class="note">Seasonal swing: the gap between the largest and smallest monthly labor force in each year.</p>
      <div class="legend" id="lfLegend"></div>
      <div id="lfChart"></div>
      <div id="swing" class="note"></div>
      <div class="src">Source: BLS Local Area Unemployment Statistics, not seasonally adjusted.</div>
    </div>
  </section>

  <section class="card" id="screen">
    <h2>Target-industry screen (first pass)</h2>
    <p class="note">Each dot is a private industry (3-digit NAICS) with at least 30 county jobs. Right means faster job growth 2019–2024; up means more concentrated than the nation. This is a starting filter for the Task 4 discussion, not a recommendation.</p>
    <div class="legend" id="scrLegend"></div>
    <div id="scatter"></div>
    <div class="controls"><label>Filter <select id="grpSel"><option value="">All screened industries</option></select></label><span class="note">Click a column header to sort.</span></div>
    <div class="tablewrap"><table id="scrTable"></table></div>
    <div class="src">Source: BLS QCEW, private ownership, annual averages 2019 and 2024, Lincoln County and Maine. Industries with suppressed data are omitted.</div>
  </section>

  <section class="card" id="method">
    <h2>How it is built</h2>
    <p>One command, <code>python run_all.py</code>, rebuilds this page, the 19 town profiles, the metrics dashboard, the industry screen and the action-plan workbook from the data snapshot in <code>data/raw/</code>. <code>python run_all.py --refresh</code> re-downloads the latest releases from the Census Bureau and BLS first, so the same outputs update when new data is published. The code, data and every output are in this repository, and the County would own its copy outright.</p>
  </section>
</main>
<footer>Working example prepared by ChiResearch Technologies, LLC to show the Lincoln County Regional Planning Commission the kind of baseline the Study would produce. Figures are public statistics as published; they are not LCRPC findings.</footer>
<div class="tt" id="tt"></div>
<script>
const D=/*__DATA__*/null;
const $=s=>document.querySelector(s), NS="http://www.w3.org/2000/svg";
const fmt=n=>n==null?"—":Math.round(n).toLocaleString("en-US");
const money=n=>n==null?"—":"$"+Math.round(n).toLocaleString("en-US");
const pc=(n,d=1)=>n==null?"—":(n>0?"+":"")+n.toFixed(d)+"%";
const css=v=>getComputedStyle(document.documentElement).getPropertyValue(v).trim();
const tt=$("#tt");
function showTT(e,h){tt.innerHTML=h;tt.style.display="block";const x=Math.min(e.clientX+14,innerWidth-300);tt.style.left=x+"px";tt.style.top=(e.clientY+14)+"px"}
function hideTT(){tt.style.display="none"}
function el(t,a={},p){const n=document.createElementNS(NS,t);for(const k in a)n.setAttribute(k,a[k]);if(p)p.appendChild(n);return n}
function svg(host,w,h){host.innerHTML="";const s=el("svg",{viewBox:`0 0 ${w} ${h}`,width:"100%",role:"img"});host.appendChild(s);return s}
function niceTicks(lo,hi,n=4){const span=hi-lo||1,step0=span/n,mag=Math.pow(10,Math.floor(Math.log10(step0)));const step=[1,2,2.5,5,10].map(m=>m*mag).find(s=>s>=step0);const t=[];for(let v=Math.ceil(lo/step)*step;v<=hi+1e-9;v+=step)t.push(+v.toFixed(6));return t}

/* ---------- KPIs ---------- */
(function(){
  const c=D.county, pepC=c.pep.filter(r=>r.area==="Lincoln County"), pepM=c.pep.filter(r=>r.area==="Maine");
  const p0=pepC[0], p1=pepC[pepC.length-1], m0=pepM[0], m1=pepM[pepM.length-1];
  const a1=c.age[c.age.length-1];
  const ys=Object.keys(c.totals).filter(k=>k.startsWith("23015_")).map(k=>+k.split("_")[1]).sort();
  const yA=ys[0], yB=ys[ys.length-1], tA=c.totals["23015_"+yA], tB=c.totals["23015_"+yB], mB=c.totals["23000_"+yB], mA=c.totals["23000_"+yA];
  const k=[
    [fmt(p1.pop),`Residents, ${p1.year}`,`${pc(100*(p1.pop/p0.pop-1))} since ${p0.year} (Maine ${pc(100*(m1.pop/m0.pop-1))})`],
    [(100*a1.a65/a1.pop).toFixed(1)+"%",`Age 65 and over, ${a1.year}`,`Median age ${a1.median}`],
    [fmt(tB.emp),`Jobs located in the county, ${yB}`,`${pc(100*(tB.emp/tA.emp-1))} since ${yA} (Maine ${pc(100*(mB.emp/mA.emp-1))})`],
    [money(tB.pay),`Average annual pay, ${yB}`,`${(100*tB.pay/mB.pay).toFixed(1)}% of the Maine average`],
  ];
  $("#kpis").innerHTML=k.map(x=>`<div class="kpi"><div class="v">${x[0]}</div><div class="l">${x[1]}</div><div class="d">${x[2]}</div></div>`).join("");
})();

/* ---------- Towns ---------- */
const T=D.towns;
const metrics={
  pop:{label:"Population, 2025",f:t=>t.pop[t.pop.length-1],fmt:fmt},
  popchg:{label:"Population change 2020–2025 (%)",f:t=>100*(t.pop[t.pop.length-1]/t.pop[0]-1),fmt:v=>pc(v),signed:true},
  jobs:{label:"Jobs located in town, 2024",f:t=>t.jobs,fmt:fmt},
  res:{label:"Employed residents, 2024",f:t=>t.residents_employed,fmt:fmt},
  income:{label:"Median household income",f:t=>t.income,fmt:money},
  home:{label:"Median home value",f:t=>t.home_value,fmt:money},
  seasonal:{label:"Seasonal homes (% of housing units)",f:t=>t.housing_units?100*t.seasonal/t.housing_units:null,fmt:v=>v==null?"—":v.toFixed(0)+"%"},
  older:{label:"Workers aged 55+ (% of employed residents)",f:t=>t.residents_employed?100*t.res55/t.residents_employed:null,fmt:v=>v==null?"—":v.toFixed(0)+"%"},
};
let curMetric="pop", curTown="2301587075";
$("#metric").innerHTML=Object.entries(metrics).map(([k,m])=>`<option value="${k}">${m.label}</option>`).join("");
$("#townSel").innerHTML=[...T].sort((a,b)=>a.name.localeCompare(b.name)).map(t=>`<option value="${t.code}">${t.name}</option>`).join("");
$("#metric").onchange=e=>{curMetric=e.target.value;drawRank()};
$("#townSel").onchange=e=>{curTown=e.target.value;drawRank();drawTown()};
function drawRank(){
  const m=metrics[curMetric], rows=T.map(t=>({t,v:m.f(t)})).filter(r=>r.v!=null).sort((a,b)=>b.v-a.v);
  const W=460,rh=22,L=130,R=70,H=rows.length*rh+10;const s=svg($("#rank"),W,H);
  const lo=Math.min(0,...rows.map(r=>r.v)),hi=Math.max(0,...rows.map(r=>r.v));const x=v=>L+(v-lo)/(hi-lo||1)*(W-L-R);
  el("line",{x1:x(0),x2:x(0),y1:0,y2:H,stroke:css("--line")},s);
  rows.forEach((r,i)=>{const y=i*rh+4,sel=r.t.code===curTown;
    const g=el("g",{style:"cursor:pointer"},s);
    el("rect",{x:0,y:y-2,width:W,height:rh,fill:"transparent"},g);
    const x0=Math.min(x(0),x(r.v)),w=Math.max(2,Math.abs(x(r.v)-x(0)));
    el("rect",{x:x0,y:y+3,width:w,height:rh-8,rx:3,fill:sel?css("--s2"):css("--s1"),opacity:sel?1:.85},g);
    const n=el("text",{x:L-8,y:y+rh/2+2,"text-anchor":"end",class:sel?"lbl":""},g);n.textContent=r.t.name;if(sel)n.setAttribute("font-weight","700");
    const v=el("text",{x:Math.max(x(r.v),x(0))+5,y:y+rh/2+2},g);v.textContent=m.fmt(r.v);
    g.onmousemove=e=>showTT(e,`<b>${r.t.name}</b>${m.label}: ${m.fmt(r.v)}<br><span class="note">Click to open snapshot</span>`);g.onmouseleave=hideTT;
    g.onclick=()=>{curTown=r.t.code;$("#townSel").value=curTown;drawRank();drawTown()};
  });
}
function median(a){a=a.filter(v=>v!=null).sort((x,y)=>x-y);const n=a.length;return n?(n%2?a[(n-1)/2]:(a[n/2-1]+a[n/2])/2):null}
function drawTown(){
  const t=T.find(x=>x.code===curTown), p=t.pop, chg=100*(p[p.length-1]/p[0]-1);
  const med=k=>median(T.map(metrics[k].f));
  const fact=(v,l,c)=>`<div class="fact"><div class="v">${v}</div><div class="l">${l}</div>${c?`<div class="c">${c}</div>`:""}</div>`;
  const inCounty=t.res_workers_od?100*t.res_work_in_county/t.res_workers_od:null;
  const sameTown=t.res_workers_od?100*t.res_work_same_town/t.res_workers_od:null;
  const seas=metrics.seasonal.f(t);
  $("#townPanel").innerHTML=`<h2>${t.name}</h2>
   <div class="facts">
    ${fact(fmt(p[p.length-1]),"Residents, 2025",`${pc(chg)} since 2020 · town median ${pc(med("popchg"))}`)}
    ${fact(fmt(t.jobs),"Jobs located in town, 2024",`${fmt(t.residents_employed)} employed residents`)}
    ${fact(money(t.income),"Median household income",`19-town median ${money(med("income"))}`)}
    ${fact(seas==null?"—":seas.toFixed(0)+"%","Seasonal homes, share of housing units",`19-town median ${metrics.seasonal.fmt(med("seasonal"))}`)}
    ${fact(inCounty==null?"—":inCounty.toFixed(0)+"%","Employed residents working inside the county",sameTown==null?"":`${sameTown.toFixed(0)}% work in ${t.name} itself`)}
    ${fact(money(t.home_value),"Median home value",`19-town median ${money(med("home"))}`)}
   </div>
   <div id="townPop"></div>
   <div id="townSect"></div>
   <p class="note"><a href="outputs/town_profiles/${t.name.replace(/ /g,"_")}.html">Open the full ${t.name} profile →</a></p>`;
  // population line
  const W=520,H=130,L=44,R=16,Tp=14,B=22,s=svg($("#townPop"),W,H);
  const lo=Math.min(...p),hi=Math.max(...p),pad=(hi-lo)*.25||5,y0=lo-pad,y1=hi+pad;
  const X=i=>L+i*(W-L-R)/(p.length-1),Y=v=>Tp+(1-(v-y0)/(y1-y0))*(H-Tp-B);
  niceTicks(y0,y1,3).forEach(v=>{el("line",{x1:L,x2:W-R,y1:Y(v),y2:Y(v),stroke:css("--grid")},s);const tx=el("text",{x:L-6,y:Y(v)+4,"text-anchor":"end"},s);tx.textContent=fmt(v)});
  el("polyline",{points:p.map((v,i)=>X(i)+","+Y(v)).join(" "),fill:"none",stroke:css("--s1"),"stroke-width":2},s);
  p.forEach((v,i)=>{const tx=el("text",{x:X(i),y:H-6,"text-anchor":"middle"},s);tx.textContent=2020+i;
    const c=el("circle",{cx:X(i),cy:Y(v),r:4,fill:css("--s1"),stroke:css("--surface"),"stroke-width":2},s);
    const hit=el("circle",{cx:X(i),cy:Y(v),r:12,fill:"transparent"},s);hit.onmousemove=e=>showTT(e,`<b>${t.name}, ${2020+i}</b>${fmt(v)} residents`);hit.onmouseleave=hideTT});
  const cap=el("text",{x:L,y:10,class:"lbl"},s);cap.textContent="Residents, 2020–2025";
  // sectors
  if(t.sectors.length){const W2=520,rh=20,L2=200,H2=t.sectors.length*rh+24,s2=svg($("#townSect"),W2,H2);
    const cap2=el("text",{x:0,y:12,class:"lbl"},s2);cap2.textContent="Largest employers by sector (jobs located in town, 2024)";
    const mx=Math.max(...t.sectors.map(x=>x[1]));
    t.sectors.forEach((x,i)=>{const y=22+i*rh;const n=el("text",{x:L2-8,y:y+13,"text-anchor":"end"},s2);n.textContent=x[0];
      const w=Math.max(2,(x[1]/mx)*(W2-L2-60));el("rect",{x:L2,y:y+3,width:w,height:rh-7,rx:3,fill:css("--s3")},s2);
      const v=el("text",{x:L2+w+5,y:y+13},s2);v.textContent=fmt(x[1])+` (${(100*x[1]/t.jobs).toFixed(0)}%)`;});
  } else $("#townSect").innerHTML=`<p class="note">LODES reports too few jobs located in ${t.name} to break out by sector.</p>`;
}
$("#townSel").value=curTown;drawRank();drawTown();

/* ---------- Population index ---------- */
function lineChart(host,series,{yfmt=v=>v,xlabels,ylabel,H=240,endLabels=true,tip}){
  const W=560,L=46,R=endLabels?92:16,Tp=12,B=24,s=svg(host,W,H);
  const all=series.flatMap(sr=>sr.v.filter(v=>v!=null));let lo=Math.min(...all),hi=Math.max(...all);const pad=(hi-lo)*.1||1;lo-=pad;hi+=pad;
  const n=xlabels.length,X=i=>L+i*(W-L-R)/(n-1),Y=v=>Tp+(1-(v-lo)/(hi-lo))*(H-Tp-B);
  niceTicks(lo,hi,4).forEach(v=>{el("line",{x1:L,x2:W-R,y1:Y(v),y2:Y(v),stroke:css("--grid")},s);const tx=el("text",{x:L-6,y:Y(v)+4,"text-anchor":"end"},s);tx.textContent=yfmt(v)});
  xlabels.forEach((l,i)=>{if(n>8&&i%2)return;const tx=el("text",{x:X(i),y:H-6,"text-anchor":"middle"},s);tx.textContent=l});
  const placed=[];
  series.forEach(sr=>{const pts=sr.v.map((v,i)=>v==null?null:[X(i),Y(v)]).filter(Boolean);
    el("polyline",{points:pts.map(p=>p.join(",")).join(" "),fill:"none",stroke:sr.c,"stroke-width":2,"stroke-linejoin":"round"},s);
    const last=pts[pts.length-1];el("circle",{cx:last[0],cy:last[1],r:4,fill:sr.c,stroke:css("--surface"),"stroke-width":2},s);
    if(endLabels){let y=last[1];while(placed.some(q=>Math.abs(q-y)<13))y+=13;placed.push(y);const tx=el("text",{x:last[0]+8,y:y+4,class:"lbl"},s);tx.textContent=sr.name}});
  const cross=el("line",{y1:Tp,y2:H-B,stroke:css("--ink2"),"stroke-dasharray":"3 3",opacity:0},s);
  const ov=el("rect",{x:L,y:Tp,width:W-L-R,height:H-Tp-B,fill:"transparent"},s);
  ov.onmousemove=e=>{const r=s.getBoundingClientRect(),sx=(e.clientX-r.left)*W/r.width;const i=Math.max(0,Math.min(n-1,Math.round((sx-L)/((W-L-R)/(n-1)))));
    cross.setAttribute("x1",X(i));cross.setAttribute("x2",X(i));cross.setAttribute("opacity",.6);
    showTT(e,`<b>${xlabels[i]}</b>`+series.map(sr=>`<span class="chip"><span class="sw" style="background:${sr.c}"></span>${sr.name}: ${tip?tip(sr,i):yfmt(sr.v[i])}</span>`).join("<br>"))};
  ov.onmouseleave=()=>{cross.setAttribute("opacity",0);hideTT()};
}
(function(){const c=D.county.pep;const C=c.filter(r=>r.area==="Lincoln County"),M=c.filter(r=>r.area==="Maine");
  lineChart($("#popChart"),[{name:"Lincoln County",c:css("--s1"),v:C.map(r=>100*r.pop/C[0].pop),raw:C},{name:"Maine",c:css("--s2"),v:M.map(r=>100*r.pop/M[0].pop),raw:M}],
   {xlabels:C.map(r=>r.year),yfmt:v=>v.toFixed(1),tip:(sr,i)=>`${(sr.v[i]).toFixed(1)} (${fmt(sr.raw[i].pop)} residents)`});
})();
/* ---------- Components bars ---------- */
(function(){const C=D.county.pep.filter(r=>r.area==="Lincoln County"&&r.year>2020);
  const keys=[["natural","Births minus deaths",css("--s2")],["domestic","Domestic migration",css("--s1")],["intl","International migration",css("--s3")]];
  const W=560,H=240,L=46,R=10,Tp=26,B=24,s=svg($("#compChart"),W,H);
  const vals=C.flatMap(r=>keys.map(k=>r[k[0]]));const lo=Math.min(0,...vals)*1.1,hi=Math.max(...vals)*1.1;const Y=v=>Tp+(1-(v-lo)/(hi-lo))*(H-Tp-B);
  niceTicks(lo,hi,4).forEach(v=>{el("line",{x1:L,x2:W-R,y1:Y(v),y2:Y(v),stroke:v===0?css("--ink2"):css("--grid")},s);const tx=el("text",{x:L-6,y:Y(v)+4,"text-anchor":"end"},s);tx.textContent=fmt(v)});
  const gw=(W-L-R)/C.length,bw=Math.min(22,(gw-16)/3);
  keys.forEach((k,j)=>{const lx=L+j*170,g=el("g",{},s);el("circle",{cx:lx+5,cy:10,r:5,fill:k[2]},g);const tx=el("text",{x:lx+14,y:14,class:"lbl"},g);tx.textContent=k[1]});
  C.forEach((r,i)=>{const gx=L+i*gw+(gw-3*bw-4)/2;keys.forEach((k,j)=>{const v=r[k[0]],x=gx+j*(bw+2),y=Math.min(Y(v),Y(0)),h=Math.max(1,Math.abs(Y(v)-Y(0)));
     const b=el("rect",{x,y,width:bw,height:h,rx:3,fill:k[2]},s);b.onmousemove=e=>showTT(e,`<b>${r.year}</b>${k[1]}: ${v>0?"+":""}${fmt(v)}`);b.onmouseleave=hideTT});
    const tx=el("text",{x:L+i*gw+gw/2,y:H-6,"text-anchor":"middle"},s);tx.textContent=r.year});
})();
/* ---------- Sectors ---------- */
let sectMode="emp";
document.querySelectorAll("button.seg").forEach(b=>b.onclick=()=>{document.querySelectorAll("button.seg").forEach(x=>x.classList.remove("on"));b.classList.add("on");sectMode=b.dataset.m;drawSect()});
$("#sectYear").onchange=drawSect;
function drawSect(){const yr=$("#sectYear").value,S=D.county.sectors;
  const rows=Object.entries(S).map(([n,o])=>({n,c:o["23015_"+yr],m:o["23000_"+yr],c19:o["23015_2019"]})).filter(r=>r.c&&r.c[sectMode]!=null).sort((a,b)=>b.c[sectMode]-a.c[sectMode]);
  const W=1100,rh=28,L=230,R=230,H=rows.length*rh+30,s=svg($("#sectChart"),W,H);
  const showM=sectMode!=="emp";const mx=Math.max(...rows.map(r=>Math.max(r.c[sectMode],showM&&r.m&&r.m[sectMode]!=null?r.m[sectMode]:0)));
  const X=v=>L+v/mx*(W-L-R);
  if(sectMode==="lq"){el("line",{x1:X(1),x2:X(1),y1:16,y2:H,stroke:css("--ink2"),"stroke-dasharray":"3 3"},s);const tx=el("text",{x:X(1)+4,y:12},s);tx.textContent="U.S. average = 1.0"}
  if(showM){const g=el("g",{},s);el("rect",{x:W-R+20,y:4,width:12,height:8,rx:2,fill:css("--s1")},g);let t=el("text",{x:W-R+36,y:12,class:"lbl"},g);t.textContent="Lincoln County";
    el("rect",{x:W-R+20,y:18,width:12,height:4,rx:2,fill:css("--muted")},g);t=el("text",{x:W-R+36,y:24,class:"lbl"},g);t.textContent="Maine";}
  const f=sectMode==="emp"?fmt:sectMode==="pay"?money:v=>v.toFixed(2);
  rows.forEach((r,i)=>{const y=30+i*rh,v=r.c[sectMode];const n=el("text",{x:L-10,y:y+12,"text-anchor":"end",class:"lbl"},s);n.textContent=r.n;
    const b=el("rect",{x:L,y:y+2,width:Math.max(2,X(v)-L),height:showM?11:16,rx:3,fill:css("--s1")},s);
    if(showM&&r.m&&r.m[sectMode]!=null)el("rect",{x:L,y:y+15,width:Math.max(2,X(r.m[sectMode])-L),height:5,rx:2,fill:css("--muted")},s);
    const tx=el("text",{x:X(v)+6,y:y+12},s);let extra="";
    if(sectMode==="emp"&&yr==="2024"&&r.c19){extra=`  ${pc(100*(v/r.c19.emp-1))} vs 2019`}
    tx.textContent=f(v)+extra;
    const hit=el("rect",{x:0,y,width:W,height:rh,fill:"transparent"},s);
    hit.onmousemove=e=>showTT(e,`<b>${r.n}, ${yr}</b>Jobs: ${fmt(r.c.emp)}<br>Average pay: ${money(r.c.pay)}${r.m&&r.m.pay?` (Maine ${money(r.m.pay)})`:""}<br>Location quotient: ${r.c.lq!=null?r.c.lq.toFixed(2):"—"}`);hit.onmouseleave=hideTT});
}
drawSect();
/* ---------- LAUS ---------- */
(function(){const L=D.county.laus,yrs=[...new Set(L.map(r=>r.year))].sort(),cols=["--s1","--s2","--s3","--s4"].map(css);
  const mon=["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"];
  const ser=f=>yrs.map((y,i)=>({name:String(y),c:cols[i%4],v:mon.map((_,m)=>{const r=L.find(q=>q.year===y&&q.month===m+1);return r?f(r):null})}));
  $("#lfLegend").innerHTML=$("#lausLegend").innerHTML=yrs.map((y,i)=>`<span class="chip"><span class="sw" style="background:${cols[i%4]}"></span>${y}</span>`).join("");
  lineChart($("#urChart"),ser(r=>100*r.unemp/r.lf),{xlabels:mon,yfmt:v=>v==null?"—":v.toFixed(1)+"%",endLabels:false});
  lineChart($("#lfChart"),ser(r=>r.lf),{xlabels:mon,yfmt:v=>v==null?"—":fmt(v),endLabels:false});
  $("#swing").innerHTML="Seasonal swing (peak month vs low month): "+yrs.map(y=>{const v=L.filter(r=>r.year===y).map(r=>r.lf);return `<b>${y}</b> ${(100*(Math.max(...v)/Math.min(...v)-1)).toFixed(1)}%${v.length<12?" ("+v.length+" months)":""}`}).join(" · ");
})();
/* ---------- Industry screen ---------- */
const G=["Established and growing","Established, losing jobs","Emerging (outpacing Maine)","Not flagged by this screen"];
const GC={"Established and growing":"--s1","Established, losing jobs":"--s2","Emerging (outpacing Maine)":"--s3","Not flagged by this screen":"--muted"};
const SC=D.screen.filter(r=>G.includes(r.group));
$("#scrLegend").innerHTML=G.map(g=>`<span class="chip"><span class="sw" style="background:${css(GC[g])}"></span>${g} (${SC.filter(r=>r.group===g).length})</span>`).join("");
$("#grpSel").innerHTML+=G.map(g=>`<option>${g}</option>`).join("");
(function(){const W=1100,H=420,L=56,R=24,Tp=16,B=40,s=svg($("#scatter"),W,H);
  const xs=SC.map(r=>r.cty),ys=SC.map(r=>r.lq);
  const xc=v=>Math.max(-60,Math.min(80,v)),yc=v=>Math.min(6,v);
  const x0=-60,x1=80,y0=0,y1=6;const X=v=>L+(xc(v)-x0)/(x1-x0)*(W-L-R),Y=v=>Tp+(1-(yc(v)-y0)/(y1-y0))*(H-Tp-B);
  niceTicks(x0,x1,7).forEach(v=>{el("line",{x1:X(v),x2:X(v),y1:Tp,y2:H-B,stroke:v===0?css("--ink2"):css("--grid")},s);const t=el("text",{x:X(v),y:H-B+16,"text-anchor":"middle"},s);t.textContent=(v>0?"+":"")+v+"%"});
  niceTicks(y0,y1,6).forEach(v=>{el("line",{x1:L,x2:W-R,y1:Y(v),y2:Y(v),stroke:v===1?css("--ink2"):css("--grid"),"stroke-dasharray":v===1?"4 3":""},s);const t=el("text",{x:L-8,y:Y(v)+4,"text-anchor":"end"},s);t.textContent=v.toFixed(0)});
  let t=el("text",{x:(L+W-R)/2,y:H-4,"text-anchor":"middle"},s);t.textContent="County job change, 2019–2024 (axis capped at −60% and +80%)";
  t=el("text",{x:14,y:(Tp+H-B)/2,"text-anchor":"middle",transform:`rotate(-90 14 ${(Tp+H-B)/2})`},s);t.textContent="Location quotient, 2024 (capped at 6)";
  const mxj=Math.max(...SC.map(r=>r.j24));
  [...SC].sort((a,b)=>b.j24-a.j24).forEach(r=>{const rad=4+10*Math.sqrt(r.j24/mxj);
    const c=el("circle",{cx:X(r.cty),cy:Y(r.lq),r:rad,fill:css(GC[r.group]),"fill-opacity":.85,stroke:css("--surface"),"stroke-width":2},s);
    const capped=(r.cty!==xc(r.cty)||r.lq!==yc(r.lq))?"<br><i>Off the chart's scale; plotted at the edge</i>":"";
    c.onmousemove=e=>showTT(e,`<b>${r.name} (NAICS ${r.naics})</b>${r.group}<br>Jobs ${fmt(r.j19)} → ${fmt(r.j24)} (${pc(r.cty)}; Maine ${pc(r.me)})<br>LQ ${r.lq.toFixed(2)} · Avg pay ${money(r.pay)} (${r.payrel}% of county avg)${capped}`);
    c.onmouseleave=hideTT;r._x=X(r.cty);r._y=Y(r.lq);r._r=rad;});
  // label the larger flagged industries after all dots are drawn; skip any label that would collide
  const boxes=SC.map(r=>[r._x-r._r,r._y-r._r,r._x+r._r,r._y+r._r]),hit=(b)=>boxes.some(q=>b[0]<q[2]&&b[2]>q[0]&&b[1]<q[3]&&b[3]>q[1]);
  SC.filter(r=>r.group!=="Not flagged by this screen"&&r.j24>=200).sort((a,b)=>b.j24-a.j24).forEach(r=>{
    const w=r.name.length*6.2+4;
    for(const side of [1,-1]){const x=side>0?r._x+r._r+4:r._x-r._r-4-w;const b=[x,r._y-8,x+w,r._y+6];
      if(x<L||x+w>W-R)continue;
      const own=[r._x-r._r,r._y-r._r,r._x+r._r,r._y+r._r];const others=boxes.filter(q=>q.join()!==own.join());
      if(!others.some(q=>b[0]<q[2]&&b[2]>q[0]&&b[1]<q[3]&&b[3]>q[1])){const tx=el("text",{x,y:r._y+4,class:"lbl"},s);tx.textContent=r.name;boxes.push(b);break}}});
})();
const cols=[["name","Industry","t"],["naics","NAICS","t"],["j19","Jobs 2019"],["j24","Jobs 2024"],["cty","County change"],["me","Maine change"],["lq","LQ 2024"],["pay","Avg pay 2024"],["payrel","Pay vs county avg"],["group","Screening group","t"]];
let sortK="j24",sortD=-1;
function drawTable(){const g=$("#grpSel").value;const rows=SC.filter(r=>!g||r.group===g).sort((a,b)=>{const x=a[sortK],y=b[sortK];return (typeof x==="string"?x.localeCompare(y):x-y)*sortD});
  const f={j19:fmt,j24:fmt,cty:v=>pc(v),me:v=>pc(v),lq:v=>v.toFixed(2),pay:money,payrel:v=>v+"%"};
  $("#scrTable").innerHTML=`<thead><tr>${cols.map(c=>`<th class="${c[2]||""}" data-k="${c[0]}">${c[1]}${sortK===c[0]?(sortD<0?" ▼":" ▲"):""}</th>`).join("")}</tr></thead><tbody>`+
   rows.map(r=>`<tr>${cols.map(c=>`<td class="${c[2]||""}">${c[0]==="group"?`<span class="chip"><span class="sw" style="background:${css(GC[r.group])}"></span>${r.group}</span>`:(f[c[0]]?f[c[0]](r[c[0]]):r[c[0]])}</td>`).join("")}</tr>`).join("")+"</tbody>";
  document.querySelectorAll("#scrTable th").forEach(th=>th.onclick=()=>{const k=th.dataset.k;if(sortK===k)sortD*=-1;else{sortK=k;sortD=["name","naics","group"].includes(k)?1:-1}drawTable()});
}
$("#grpSel").onchange=drawTable;drawTable();
matchMedia("(prefers-color-scheme: dark)").addEventListener("change",()=>location.reload());
</script>
</body>
</html>
"""
