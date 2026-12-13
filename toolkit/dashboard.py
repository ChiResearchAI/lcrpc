"""Progress-metrics dashboard (Task 5 form): each measure with its baseline, source and refresh method.
Targets are left for LCRPC and the advisory committee to set; the build fills baselines only."""
from .common import *
from .config import YEARS


def spark(points, label_fmt="{:,.0f}"):
    """Inline SVG sparkline with a hover tooltip on each point."""
    if len(points) < 2:
        return ""
    w, h, pad = 180, 44, 5
    xs = [p[0] for p in points]; ys = [p[1] for p in points]
    lo, hi = min(ys), max(ys); hi = hi if hi > lo else lo + 1
    X = lambda x: pad + (x - xs[0]) / (xs[-1] - xs[0]) * (w - 2 * pad)
    Y = lambda y: h - pad - (y - lo) / (hi - lo) * (h - 2 * pad)
    path = " ".join(f"{'M' if i == 0 else 'L'}{X(x):.1f},{Y(y):.1f}" for i, (x, y) in enumerate(points))
    dots = "".join(f"<circle cx='{X(x):.1f}' cy='{Y(y):.1f}' r='4' fill='{BLUE}' stroke='#fff' stroke-width='2'><title>{x}: {label_fmt.format(y)}</title></circle>" for x, y in points)
    return f"<svg width='{w}' height='{h}' role='img' aria-label='trend'><path d='{path}' fill='none' stroke='{BLUE}' stroke-width='2'/>{dots}</svg>"


def build():
    y1 = YEARS["pep_vintage"]
    pc = {int(r["year"]): r for r in read("pep_county.csv") if r["area"] == "Lincoln County"}
    age = {int(r["year"]): r for r in read("pep_age_county.csv")}
    q = read("qcew_annual.csv")
    tot = {(r["area"], int(r["year"]), r["ownership"]): r for r in q if r["industry_code"] == "10"}
    sup = {(r["area"], int(r["year"]), r["industry"]): r for r in q if r["industry_code"] != "10"}
    lm = read("laus_monthly.csv")
    od = read(f"lodes{YEARS['lodes']}_od_by_town.csv")
    years = list(range(2020, y1 + 1))
    u18 = lambda y: sum(int(age[y][k]) for k in ("under5", "age5to13", "age14to17"))
    ur = {}
    for y in sorted({int(r["year"]) for r in lm}):
        rs = [r for r in lm if int(r["year"]) == y]
        ur[y] = 100 * sum(int(r["unemployed"]) for r in rs) / sum(int(r["labor_force"]) for r in rs)
    qy = YEARS["qcew"]
    sumk = lambda k: sum(float(r[k]) for r in od)
    M = [  # (goal area, measure, value text, baseline year, trend points, fmt, source)
        ("People", "Total population", f"{int(pc[y1]['population']):,}", y1, [(y, int(pc[y]["population"])) for y in years], "{:,.0f}", "Census PEP"),
        ("People", "Share of residents 65 and over", f"{100*int(age[y1]['age65plus'])/int(age[y1]['population']):.1f}%", y1,
         [(y, 100 * int(age[y]["age65plus"]) / int(age[y]["population"])) for y in years], "{:.1f}%", "Census PEP"),
        ("People", "Share of residents under 18", f"{100*u18(y1)/int(age[y1]['population']):.1f}%", y1,
         [(y, 100 * u18(y) / int(age[y]["population"])) for y in years], "{:.1f}%", "Census PEP"),
        ("People", "Net domestic in-migration", f"{int(pc[y1]['domestic_migration']):+,}", y1,
         [(y, int(pc[y]["domestic_migration"])) for y in years[1:]], "{:+,.0f}", "Census PEP"),
        ("Jobs", "Jobs located in the County (all ownerships)", f"{float(tot[('23015', qy[-1], 'total')]['employment']):,.0f}", qy[-1],
         [(y, float(tot[('23015', y, 'total')]["employment"])) for y in qy], "{:,.0f}", "BLS QCEW"),
        ("Jobs", "Private-sector jobs", f"{float(tot[('23015', qy[-1], 'private')]['employment']):,.0f}", qy[-1],
         [(y, float(tot[('23015', y, 'private')]["employment"])) for y in qy], "{:,.0f}", "BLS QCEW"),
        ("Jobs", "Professional & business services jobs", f"{float(sup[('23015', 2024, 'Professional & business services')]['employment']):,.0f}", 2024,
         [(y, float(sup[('23015', y, 'Professional & business services')]["employment"])) for y in (2019, 2024)], "{:,.0f}", "BLS QCEW"),
        ("Jobs", "Leisure & hospitality jobs", f"{float(sup[('23015', 2024, 'Leisure & hospitality')]['employment']):,.0f}", 2024,
         [(y, float(sup[('23015', y, 'Leisure & hospitality')]["employment"])) for y in (2019, 2024)], "{:,.0f}", "BLS QCEW"),
        ("Wages", "Average annual pay", f"${float(tot[('23015', qy[-1], 'total')]['avg_annual_pay']):,.0f}", qy[-1],
         [(y, float(tot[('23015', y, 'total')]["avg_annual_pay"])) for y in qy], "${:,.0f}", "BLS QCEW"),
        ("Wages", "Average pay as a share of Maine's", f"{100*float(tot[('23015', qy[-1], 'total')]['avg_annual_pay'])/float(tot[('23000', qy[-1], 'total')]['avg_annual_pay']):.1f}%", qy[-1],
         [(y, 100 * float(tot[('23015', y, 'total')]["avg_annual_pay"]) / float(tot[('23000', y, 'total')]["avg_annual_pay"])) for y in qy], "{:.1f}%", "BLS QCEW"),
        ("Workforce", "Unemployment rate (annual average)", f"{ur[max(ur)]:.1f}%", max(ur), sorted(ur.items()), "{:.1f}%", "BLS LAUS"),
        ("Workforce", "Employed residents working inside the County", f"{100*sumk('res_work_in_county')/sumk('res_workers'):.0f}%", YEARS["lodes"], [], "", "Census LEHD LODES"),
        ("Workforce", "County jobs held by County residents", f"{100*sumk('jobs_held_by_county_res')/sumk('jobs_in_town'):.0f}%", YEARS["lodes"], [], "", "Census LEHD LODES"),
    ]
    tiles, rows = "", ""
    for area, name, val, by, pts, fmt, src in M:
        tiles += f"<div class='tile'><div class='k'>{area} · {name}</div><div class='v'>{val}</div><div class='c'>Baseline {by} · {src}</div>{spark(pts, fmt)}</div>"
        rows += f"<tr><td>{name}</td><td>{val}</td><td>{by}</td><td>To be set with LCRPC</td><td>{src}</td></tr>"
    body = (f"<div class='tiles'>{tiles}</div><h2>Metrics register</h2>"
            f"<table><tr><th>Measure</th><th>Baseline</th><th>Year</th><th>2032 target</th><th>Source</th></tr>{rows}</table>"
            "<p class='note'>Hover over a trend point for its value. Baselines and future values come from the same "
            "source and method, so progress is measured like for like. To refresh: run <code>python run_all.py --refresh</code> "
            "after each federal release; targets are added once LCRPC adopts them. Goal-specific measures from the strategy "
            "are added to this register in Task 5.</p>")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "metrics_dashboard.html").write_text(page("Lincoln County economic strategy: progress metrics",
                                                     "Baseline dashboard · refreshable from public federal data", body))
    print(f"  dashboard: {len(M)} measures -> {OUT / 'metrics_dashboard.html'}")
