"""Preliminary target-industry screen (Task 4 form) from public QCEW data.

For each private 3-digit NAICS industry published for Lincoln County in both years, it reports:
  - concentration: 2024 location quotient (County share of private jobs against the U.S. share)
  - momentum: County job change 2019-2024, against the same industry's change in Maine
  - quality: 2024 average annual pay against the County's private-sector average
and places the industry in one of four screening groups. This is a first filter for discussion,
not a recommendation: Task 4 adds supply-chain, workforce, site, natural-resource and stakeholder evidence.
"""
import csv
from .common import *

TITLES = {
    "112": "Animal production & aquaculture", "236": "Construction of buildings", "237": "Heavy & civil engineering construction",
    "238": "Specialty trade contractors", "311": "Food manufacturing", "312": "Beverage manufacturing",
    "327": "Nonmetallic mineral products", "332": "Fabricated metal products", "336": "Transportation equipment mfg.",
    "339": "Miscellaneous manufacturing", "423": "Wholesale: durable goods", "424": "Wholesale: nondurable goods",
    "441": "Motor vehicle & parts dealers", "444": "Building material & garden dealers", "445": "Food & beverage retailers",
    "484": "Truck transportation", "522": "Credit intermediation (banking)", "524": "Insurance carriers & agencies",
    "541": "Professional, scientific & technical services", "551": "Management of companies", "561": "Administrative & support services",
    "562": "Waste management & remediation", "611": "Educational services", "621": "Ambulatory health care",
    "623": "Nursing & residential care", "713": "Amusement, gambling & recreation", "721": "Accommodation",
    "722": "Food services & drinking places", "811": "Repair & maintenance", "812": "Personal & laundry services",
    "813": "Membership & civic organizations", "814": "Private households",
}
MIN_JOBS = 30          # smaller industries are listed in the CSV but not grouped
STRONG_LQ = 1.2


def group(lq, g_cty, g_me):
    if lq >= STRONG_LQ and g_cty >= 0:
        return "Established and growing"
    if lq >= STRONG_LQ:
        return "Established, losing jobs"
    if g_cty > max(g_me, 0) and g_cty >= 10:
        return "Emerging (outpacing Maine)"
    return "Not flagged by this screen"


def build():
    rows = read("qcew_naics3_private.csv")
    d = {(r["area"], int(r["year"]), r["naics3"]): r for r in rows if r["disclosure"] != "N"}
    q = {(r["area"], int(r["year"])): r for r in read("qcew_annual.csv") if r["ownership"] == "private" and r["industry_code"] == "10"}
    avg_pay = float(q[("23015", 2024)]["avg_annual_pay"])
    out = []
    for code, title in TITLES.items():
        a, b = d.get(("23015", 2019, code)), d.get(("23015", 2024, code))
        ma, mb = d.get(("23000", 2019, code)), d.get(("23000", 2024, code))
        if not (a and b and ma and mb):
            continue
        e0, e1 = float(a["employment"]), float(b["employment"])
        gc, gm = pct(e0, e1), pct(float(ma["employment"]), float(mb["employment"]))
        lq, pay = float(b["location_quotient"]), float(b["avg_annual_pay"])
        out.append({"naics3": code, "industry": title, "jobs_2019": int(e0), "jobs_2024": int(e1), "county_change_pct": round(gc, 1),
                    "maine_change_pct": round(gm, 1), "lq_2024": lq, "avg_pay_2024": int(pay), "pay_vs_county_pct": round(100 * pay / avg_pay),
                    "group": group(lq, gc, gm) if e1 >= MIN_JOBS else "Too small to screen"})
    order = ["Established and growing", "Established, losing jobs", "Emerging (outpacing Maine)", "Not flagged by this screen", "Too small to screen"]
    out.sort(key=lambda r: (order.index(r["group"]), -r["jobs_2024"]))
    od = OUT / "industry_screen"; od.mkdir(parents=True, exist_ok=True)
    with open(od / "industry_screen.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
    # Chart: growth (x) vs concentration (y), one color, size = jobs, labels on grouped industries
    sc = [r for r in out if r["group"] != "Too small to screen"]
    XMAX, YMAX = 65, 3.6   # a few small, fast-moving industries sit off the scale; they are noted on the chart
    fig, ax = plt.subplots(figsize=(6.8, 4.4), dpi=200)
    xs = [min(r["county_change_pct"], XMAX) for r in sc]; ys = [min(r["lq_2024"], YMAX) for r in sc]
    ax.scatter(xs, ys, s=[max(18, r["jobs_2024"] / 4) for r in sc], color=BLUE, alpha=0.75, edgecolor="white", linewidth=1.5)
    for r, x, y in zip(sc, xs, ys):
        rad = (max(18, r["jobs_2024"] / 4) ** 0.5) / 2 + 2
        ax.annotate(r["naics3"], (x, y), xytext=(rad, rad * 0.6), textcoords="offset points", fontsize=6, color=TXT)
    off = [r for r in sc if r["county_change_pct"] > XMAX or r["lq_2024"] > YMAX]
    if off:
        ax.text(0.99, 0.98, "Off scale, shown at edge: " + "; ".join(f"{r['naics3']} ({r['county_change_pct']:+.0f}%, LQ {r['lq_2024']:.1f})" for r in off),
                transform=ax.transAxes, ha="right", va="top", fontsize=6.3, color=SEC)
    ax.set_xlim(-45, XMAX + 5); ax.set_ylim(0, YMAX + 0.3)
    ax.axhline(STRONG_LQ, color=SEC, lw=0.8, ls="--"); ax.axvline(0, color=SEC, lw=0.8)
    ax.text(XMAX + 4, STRONG_LQ + 0.05, f"LQ {STRONG_LQ}", ha="right", fontsize=7, color=SEC)
    ax.set_xlabel("Change in County jobs, 2019–2024 (%)"); ax.set_ylabel("Location quotient, 2024 (U.S. = 1.0)")
    ax.yaxis.grid(True, color=GRID); clean(ax)
    fig.suptitle("Preliminary industry screen: concentration and momentum (bubble size = 2024 jobs)", x=0.01, ha="left", fontsize=9.5)
    fig.text(0.01, 0.01, f"Labels are NAICS codes (see table). Source: BLS QCEW, Lincoln County private industries with at least {MIN_JOBS} jobs, published in both years.", fontsize=6.3, color=SEC)
    fig.tight_layout(rect=(0, 0.035, 1, 1)); fig.savefig(od / "industry_screen.png"); plt.close(fig)
    trs = "".join(f"<tr><td>{r['naics3']} {r['industry']}</td><td>{r['jobs_2024']:,}</td><td>{r['county_change_pct']:+.1f}%</td><td>{r['maine_change_pct']:+.1f}%</td>"
                  f"<td>{r['lq_2024']:.2f}</td><td>${r['avg_pay_2024']:,}</td><td>{r['pay_vs_county_pct']}%</td><td>{r['group']}</td></tr>" for r in out)
    import base64
    img = base64.b64encode((od / "industry_screen.png").read_bytes()).decode()
    body = (f"<p>A first filter of Lincoln County's private industries on three tests: concentration (location quotient), momentum "
            f"(job change against Maine) and job quality (pay against the County private average of ${avg_pay:,.0f}). It is a starting point "
            f"for the Task 4 target-industry work, not a recommendation.</p><img src='data:image/png;base64,{img}' alt='Industry screen scatter'>"
            f"<table><tr><th>Industry (NAICS 3-digit)</th><th>Jobs 2024</th><th>County change 2019–24</th><th>Maine change 2019–24</th><th>LQ 2024</th>"
            f"<th>Avg pay 2024</th><th>Pay vs County avg</th><th>Screening group</th></tr>{trs}</table>"
            "<p class='note'>Source: BLS Quarterly Census of Employment and Wages, private ownership, annual averages. Location quotients are against "
            "the U.S. Industries suppressed by BLS in either year are excluded. NAICS 2022 revised several retail codes, so retail comparisons are approximate. "
            "Task 4 adds what this screen cannot show: supply chains, workforce availability, sites and infrastructure, natural-resource fit and what "
            "residents and businesses say in Task 3.</p>")
    (od / "industry_screen.html").write_text(page("Lincoln County: preliminary target-industry screen", "Built from public BLS data for discussion", body))
    print(f"  industry screen: {len(out)} industries -> {od}")
    return out
