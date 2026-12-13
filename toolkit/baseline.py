"""Countywide baseline: the figures and headline numbers in the proposal's Attachment B."""
import matplotlib.ticker as mt
from .common import *
from .config import YEARS

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def headline():
    pc = read("pep_county.csv")
    c = {int(r["year"]): r for r in pc if r["area"] == "Lincoln County"}
    m = {int(r["year"]): r for r in pc if r["area"] == "Maine"}
    age = {int(r["year"]): r for r in read("pep_age_county.csv")}
    q = read("qcew_annual.csv")
    tot = {(r["area"], int(r["year"])): r for r in q if r["ownership"] == "total"}
    y1 = YEARS["pep_vintage"]
    P = lambda d, y: int(d[y]["population"])
    u18 = lambda y: sum(int(age[y][k]) for k in ("under5", "age5to13", "age14to17"))
    h = {
        "pop_2020": P(c, 2020), "pop_now": P(c, y1), "pop_pct": pct(P(c, 2020), P(c, y1)),
        "me_pop_pct": pct(P(m, 2020), P(m, y1)),
        "natural": sum(int(c[y]["natural_change"]) for y in range(2021, y1 + 1)),
        "domestic": sum(int(c[y]["domestic_migration"]) for y in range(2021, y1 + 1)),
        "intl": sum(int(c[y]["international_migration"]) for y in range(2021, y1 + 1)),
        "age65_2020": 100 * int(age[2020]["age65plus"]) / P(c, 2020), "age65_now": 100 * int(age[y1]["age65plus"]) / P(c, y1),
        "u18_2020": 100 * u18(2020) / P(c, 2020), "u18_now": 100 * u18(y1) / P(c, y1),
        "median_age": float(age[y1]["median_age"]),
    }
    qy = YEARS["qcew"]
    e = lambda a, y: float(tot[(a, y)]["employment"]); p = lambda a, y: float(tot[(a, y)]["avg_annual_pay"])
    h.update({"jobs_0": e("23015", qy[0]), "jobs_1": e("23015", qy[-1]), "jobs_pct": pct(e("23015", qy[0]), e("23015", qy[-1])),
              "me_jobs_pct": pct(e("23000", qy[0]), e("23000", qy[-1])),
              "pay_ratio_0": 100 * p("23015", qy[0]) / p("23000", qy[0]), "pay_ratio_1": 100 * p("23015", qy[-1]) / p("23000", qy[-1]),
              "pay_1": p("23015", qy[-1])})
    lm = [r for r in read("laus_monthly.csv")]
    for y in sorted({int(r["year"]) for r in lm}):
        rs = [r for r in lm if int(r["year"]) == y]
        lf = [int(r["labor_force"]) for r in rs]
        h[f"ur_{y}"] = 100 * sum(int(r["unemployed"]) for r in rs) / sum(lf)
        h[f"swing_{y}"] = pct(min(lf), max(lf)); h[f"months_{y}"] = len(rs)
    return h


def figures(outdir):
    outdir.mkdir(parents=True, exist_ok=True)
    y1 = YEARS["pep_vintage"]
    # Figure 1: towns
    t = sorted(read("pep_towns.csv"), key=lambda r: int(r[str(y1)]) / int(r["2020"]))
    c = {int(r["year"]): int(r["population"]) for r in read("pep_county.csv") if r["area"] == "Lincoln County"}
    vals = [pct(int(r["2020"]), int(r[str(y1)])) for r in t]
    fig, ax = plt.subplots(figsize=(6.5, 4.2), dpi=200)
    ax.barh([r["town"] for r in t], vals, color=BLUE, height=0.65)
    for i, (v, r) in enumerate(zip(vals, t)):
        ax.text(v + 0.1, i, f"{v:.1f}%  ({int(r[str(y1)]) - int(r['2020']):+d})", va="center", fontsize=7.5)
    cp = pct(c[2020], c[y1]); ax.axvline(cp, color=SEC, lw=1, ls="--")
    ax.text(cp + 0.1, len(t) - 0.35, f"County {cp:+.1f}%", fontsize=7.5, color=SEC)
    ax.set_xlim(0, max(vals) + 1.7); ax.xaxis.grid(True, color=GRID); ax.set_axisbelow(True); clean(ax); ax.set_xticklabels([])
    fig.suptitle(f"Population change by town, 2020–{y1} (percent and persons)", x=0.01, ha="left", fontsize=10)
    fig.text(0.01, 0.005, f"Source: U.S. Census Bureau, Vintage {y1} subcounty population estimates (July 1).", fontsize=6.5, color=SEC)
    fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig(outdir / "fig1_towns.png"); plt.close(fig)
    # Figure 2: labor force
    lm = read("laus_monthly.csv"); yrs = sorted({int(r["year"]) for r in lm})
    pair = [y for y in (2019, yrs[-1]) if y in yrs]
    fig, ax = plt.subplots(figsize=(6.5, 2.8), dpi=200)
    for y, col in zip(pair, (ORANGE, BLUE)):
        d = {int(r["month"]): int(r["labor_force"]) for r in lm if int(r["year"]) == y}
        ys = [d.get(m, float("nan")) for m in range(1, 13)]
        ax.plot(range(12), ys, color=col, lw=2, marker="o", ms=4)
        ax.text(6, ys[6] + (170 if y == pair[0] else -330), str(y), fontsize=8, ha="center")
    ax.set_xticks(range(12)); ax.set_xticklabels(MONTHS); ax.yaxis.grid(True, color=GRID); clean(ax)
    ax.yaxis.set_major_formatter(mt.FuncFormatter(lambda v, p: f"{v:,.0f}"))
    fig.suptitle(f"Lincoln County civilian labor force by month, {' and '.join(map(str, pair))}", x=0.01, ha="left", fontsize=10)
    fig.text(0.01, 0.01, "Source: BLS Local Area Unemployment Statistics, not seasonally adjusted. Gaps are months BLS did not publish.", fontsize=6.5, color=SEC)
    fig.tight_layout(rect=(0, 0.04, 1, 1)); fig.savefig(outdir / "fig2_labor.png"); plt.close(fig)
    # Figure 3: private jobs by supersector
    q = [r for r in read("qcew_annual.csv") if r["area"] == "23015" and r["ownership"] == "private" and r["industry_code"] != "10"]
    y0, yb = 2019, 2024
    a = {r["industry"]: num(r["employment"]) for r in q if int(r["year"]) == y0}
    b = {r["industry"]: num(r["employment"]) for r in q if int(r["year"]) == yb}
    items = sorted([(k, b[k] - a[k]) for k in a if a[k] is not None and b.get(k) is not None], key=lambda x: x[1])
    fig, ax = plt.subplots(figsize=(6.5, 3.4), dpi=200)
    ch = [v for _, v in items]
    ax.barh([k for k, _ in items], ch, color=[BLUE if v >= 0 else ORANGE for v in ch], height=0.65)
    for i, v in enumerate(ch):
        ax.text(v + (6 if v >= 0 else -6), i, f"{v:+.0f}", va="center", ha="left" if v >= 0 else "right", fontsize=7.5)
    lim = max(abs(v) for v in ch) * 1.3
    ax.axvline(0, color=SEC, lw=0.8); ax.set_xlim(-lim, lim); clean(ax); ax.xaxis.grid(True, color=GRID); ax.set_axisbelow(True)
    fig.suptitle(f"Change in private-sector jobs by industry, {y0}–{yb} (annual average)", x=0.01, ha="left", fontsize=10)
    fig.text(0.01, 0.01, "Source: BLS Quarterly Census of Employment and Wages, Lincoln County, private ownership, NAICS supersectors.", fontsize=6.5, color=SEC)
    fig.tight_layout(rect=(0, 0.04, 1, 1)); fig.savefig(outdir / "fig3_industry.png"); plt.close(fig)


def build():
    outdir = OUT / "baseline"
    figures(outdir)
    h = headline()
    y1 = YEARS["pep_vintage"]; qy = YEARS["qcew"]
    lines = [
        "# Lincoln County baseline: headline numbers", "",
        f"- Population {h['pop_2020']:,} (2020) to {h['pop_now']:,} ({y1}): {h['pop_pct']:+.1f}% (Maine {h['me_pop_pct']:+.1f}%).",
        f"- Components 2021–{y1}: natural change {h['natural']:+,}; domestic migration {h['domestic']:+,}; international migration {h['intl']:+,}.",
        f"- Age 65+: {h['age65_2020']:.1f}% (2020) to {h['age65_now']:.1f}% ({y1}). Under 18: {h['u18_2020']:.1f}% to {h['u18_now']:.1f}%. Median age {h['median_age']:.1f}.",
        f"- Jobs (QCEW, all ownerships) {h['jobs_0']:,.0f} ({qy[0]}) to {h['jobs_1']:,.0f} ({qy[-1]}): {h['jobs_pct']:+.1f}% (Maine {h['me_jobs_pct']:+.1f}%).",
        f"- Average annual pay {h['pay_ratio_0']:.1f}% of Maine's in {qy[0]}; {h['pay_ratio_1']:.1f}% in {qy[-1]} (${h['pay_1']:,.0f}).",
    ] + [f"- Unemployment rate {y}: {h[f'ur_{y}']:.1f}% ({h[f'months_{y}']} months); seasonal labor-force swing {h[f'swing_{y}']:.1f}%."
         for y in sorted(int(k[3:]) for k in h if k.startswith("ur_"))]
    (outdir / "headline_numbers.md").write_text("\n".join(lines) + "\n")
    print(f"  baseline: 3 figures + headline_numbers.md -> {outdir}")
    return h
