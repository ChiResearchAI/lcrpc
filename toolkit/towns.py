"""One-page profile for each of the 19 towns, plus an index page."""
from .common import *
from .config import TOWNS, LODES_SECTORS, YEARS

FOOT = ("Sources: U.S. Census Bureau, Population Estimates Program (Vintage {pv}, July 1 estimates); "
        "U.S. Census Bureau, LEHD Origin-Destination Employment Statistics (LODES 8, {ly}, all jobs). "
        "LODES figures include statistical noise added by the Census Bureau to protect confidentiality; "
        "treat small-town job counts as approximate. American Community Survey {ay} 5-year estimates "
        "({ay0}–{ay}) carry wide margins of error for small towns; dollar figures show the Census Bureau 90% margin of error (±).")


def load():
    pop = {r["ctycsub"]: r for r in read("pep_towns.csv")}
    county = {int(r["year"]): r for r in read("pep_county.csv") if r["area"] == "Lincoln County"}
    ly = YEARS["lodes"]
    wac = {r["ctycsub"]: r for r in read(f"lodes{ly}_wac_by_town.csv")}
    rac = {r["ctycsub"]: r for r in read(f"lodes{ly}_rac_by_town.csv")}
    od = {r["ctycsub"]: r for r in read(f"lodes{ly}_od_by_town.csv")}
    acs = {r["geo"]: r for r in read(f"acs{YEARS['acs5']}_housing_income.csv")}
    return pop, county, wac, rac, od, acs


def acs_measures(r):
    g = lambda k: float(r[k]) if r.get(k) not in ("", None) else None
    hu, occ = g("housing_units"), g("occupied_units")
    return {"income": g("median_hh_income"), "home": g("median_home_value"),
            "income_moe": g("median_hh_income_moe"), "home_moe": g("median_home_value_moe"),
            "own": 100 * g("owner_occupied") / occ if occ else None,
            "seasonal": 100 * g("seasonal_vacant") / hu if hu else None}


def town_stats(code, pop, county, wac, rac, od):
    p = pop[code]
    y0, y1 = 2020, YEARS["pep_vintage"]
    w, r, o = wac.get(code, {}), rac.get(code, {}), od.get(code, {})
    g = lambda d, k: float(d.get(k, 0) or 0)
    jobs, resw = g(w, "C000"), g(r, "C000")
    sectors = sorted(((LODES_SECTORS[k], g(w, k)) for k in LODES_SECTORS), key=lambda x: -x[1])
    return {
        "name": TOWNS[code], "pop0": int(p[str(y0)]), "pop1": int(p[str(y1)]),
        "chg": int(p[str(y1)]) - int(p[str(y0)]), "pct": pct(int(p[str(y0)]), int(p[str(y1)])),
        "share": 100 * int(p[str(y1)]) / int(county[y1]["population"]),
        "series": [int(p[str(y)]) for y in range(y0, y1 + 1)],
        "jobs": jobs, "resw": resw, "jobs_per_resw": jobs / resw if resw else None,
        "top": [s for s in sectors if s[1] > 0][:3],
        "res_older": 100 * g(r, "CA03") / resw if resw else None,
        "res_highearn": 100 * g(r, "CE03") / resw if resw else None,
        "in_county": 100 * g(o, "res_work_in_county") / g(o, "res_workers") if g(o, "res_workers") else None,
        "same_town": 100 * g(o, "res_work_same_town") / g(o, "res_workers") if g(o, "res_workers") else None,
        "jobs_local": 100 * g(o, "jobs_held_by_county_res") / g(o, "jobs_in_town") if g(o, "jobs_in_town") else None,
    }


def observations(s, c):
    """Rule-based, data-only observations; every sentence is computed from the figures shown."""
    obs = []
    obs.append(f"Estimated population change since 2020: {s['pct']:.1f}%, against {c['pct']:.1f}% for the County.")
    if s["jobs_per_resw"] is not None:
        if s["jobs_per_resw"] >= 1:
            obs.append(f"An employment center: {s['jobs']:,.0f} jobs are located here, more than the "
                       f"{s['resw']:,.0f} employed residents.")
        elif s["jobs_per_resw"] < 0.4:
            obs.append(f"Mainly residential: {s['jobs']:,.0f} jobs for {s['resw']:,.0f} employed residents.")
    if s["in_county"] is not None and c["in_county"] is not None:
        obs.append(f"An estimated {s['in_county']:.0f}% of employed residents work inside Lincoln County "
                   f"(19-town average {c['in_county']:.0f}%).")
    if s["res_older"] is not None and c["res_older"] is not None and s["res_older"] > c["res_older"] + 3:
        obs.append(f"An older workforce: {s['res_older']:.0f}% of employed residents are 55 or older "
                   f"(19-town average {c['res_older']:.0f}%).")
    return obs


def acs_rows(t, c, m):
    def f(v, kind, moe=None):
        if v is None:
            return "n/a"
        if kind == "$":
            return f"<span style='white-space:nowrap'>${v:,.0f}</span>" + (f" <span class='moe'>&plusmn;${moe:,.0f}</span>" if moe else "")
        return f"{v:.0f}%"
    rows = [("Median household income", "income", "$"), ("Median home value (owner-occupied)", "home", "$"),
            ("Homeownership rate (occupied homes)", "own", "%"), ("Seasonal or recreational homes, share of all housing", "seasonal", "%")]
    return "".join(f"<tr><td>{n}</td><td>{f(t.get(k), u, t.get(k + '_moe'))}</td><td>{f(c[k], u, c.get(k + '_moe'))}</td><td>{f(m[k], u, m.get(k + '_moe'))}</td></tr>" for n, k, u in rows)


def acs_obs(name, t, c):
    obs = []
    if t.get("seasonal") is not None and t["seasonal"] > c["seasonal"] + 10:
        obs.append(f"An estimated {t['seasonal']:.0f}% of housing is seasonal or recreational, against {c['seasonal']:.0f}% countywide.")
    if t.get("income") is not None:
        rel = t["income"] / c["income"]
        if rel >= 1.2 or rel <= 0.85:
            m1, m2 = t.get("income_moe"), c.get("income_moe")
            if m1 and m2:
                big = abs(t["income"] - c["income"]) > (m1 ** 2 + m2 ** 2) ** 0.5
                tail = ("; the difference is larger than the combined 90% margin of error" if big
                        else "; the margins of error overlap, so the two may not differ")
            else:
                tail = ""
            obs.append(f"Estimated median household income is ${t['income']:,.0f}"
                       + (f" (&plusmn;${m1:,.0f})" if m1 else "")
                       + f", against ${c['income']:,.0f} countywide{tail}.")
    return obs


def chart(s, county_series):
    years = list(range(2020, 2020 + len(s["series"])))
    fig, ax = plt.subplots(figsize=(5.2, 2.2))
    ix = lambda v: [100 * x / v[0] for x in v]
    ax.plot(years, ix(county_series), color=ORANGE, lw=2, marker="o", ms=3)
    ax.plot(years, ix(s["series"]), color=BLUE, lw=2, marker="o", ms=3)
    ax.text(years[-1] + 0.1, ix(s["series"])[-1], s["name"], color=TXT, fontsize=8, va="center")
    ax.text(years[-1] + 0.1, ix(county_series)[-1], "County", color=TXT, fontsize=8, va="center")
    ax.set_xticks(years); ax.set_xlim(years[0] - 0.2, years[-1] + 1.6); ax.yaxis.grid(True, color=GRID); clean(ax)
    ax.set_title("Population index (2020 = 100)", loc="left", fontsize=9, color=SEC)
    fig.tight_layout()
    return fig_b64(fig)


def build():
    pop, county, wac, rac, od, acs = load()
    A = {k: acs_measures(v) for k, v in acs.items()}
    stats = {c: town_stats(c, pop, county, wac, rac, od) for c in TOWNS}
    y0, y1 = 2020, YEARS["pep_vintage"]
    cs = [int(county[y]["population"]) for y in range(y0, y1 + 1)]
    avg = lambda k: sum(s[k] for s in stats.values() if s[k] is not None) / sum(1 for s in stats.values() if s[k] is not None)
    cref = {"pct": pct(cs[0], cs[-1]), "in_county": avg("in_county"), "res_older": avg("res_older")}
    ranked = sorted(stats.values(), key=lambda s: -s["pct"])
    for i, s in enumerate(ranked, 1):
        s["rank"] = i
    outdir = OUT / "town_profiles"
    outdir.mkdir(parents=True, exist_ok=True)
    pages = []
    for code, s in stats.items():
        f = lambda v, fmt="{:.0f}%": "n/a" if v is None else fmt.format(v)
        top = "; ".join(f"{n} ({v:,.0f})" for n, v in s["top"]) or "n/a"
        body = f"""
<div class='tiles'>
<div class='tile'><div class='k'>Population, {y1}</div><div class='v'>{s['pop1']:,}</div><div class='c'>{s['chg']:+,} since {y0} ({s['pct']:+.1f}%); rank {s['rank']} of 19 by growth</div></div>
<div class='tile'><div class='k'>Share of County population</div><div class='v'>{s['share']:.1f}%</div><div class='c'>County total {cs[-1]:,}</div></div>
<div class='tile'><div class='k'>Jobs located in town ({YEARS['lodes']})</div><div class='v'>{s['jobs']:,.0f}</div><div class='c'>{f(s['jobs_per_resw'], '{:.2f}')} jobs per employed resident</div></div>
<div class='tile'><div class='k'>Employed residents work in County</div><div class='v'>{f(s['in_county'])}</div><div class='c'>{f(s['same_town'])} work in this town</div></div>
</div>
<img src='data:image/png;base64,{chart(s, cs)}' alt='Population index for {s['name']} and Lincoln County, 2020 to {y1}'>
<h2>What the data show</h2><ul>{''.join(f'<li>{o}</li>' for o in observations(s, cref) + acs_obs(s['name'], A.get(code, {}), A['23015']))}</ul>
<table><tr><th>Measure</th><th>{s['name']}</th><th>Average of the 19 towns</th></tr>
<tr><td>Population change {y0}–{y1}</td><td>{s['pct']:+.1f}%</td><td>{cref['pct']:+.1f}% (County)</td></tr>
<tr><td>Employed residents aged 55+</td><td>{f(s['res_older'])}</td><td>{f(cref['res_older'])}</td></tr>
<tr><td>Employed residents earning over $3,333 a month</td><td>{f(s['res_highearn'])}</td><td>{f(avg('res_highearn'))}</td></tr>
<tr><td>Jobs in town held by County residents</td><td>{f(s['jobs_local'])}</td><td>{f(avg('jobs_local'))}</td></tr>
</table>
<h2>Housing and income (American Community Survey, {YEARS['acs5']-4}–{YEARS['acs5']})</h2>
<table><tr><th>Measure</th><th>{s['name']}</th><th>Lincoln County</th><th>Maine</th></tr>
{acs_rows(A.get(code, {}), A['23015'], A['23'])}</table>
<p><b>Largest employment sectors located in town:</b> {top}</p>
<p class='note'>{FOOT.format(pv=YEARS['pep_vintage'], ly=YEARS['lodes'], ay=YEARS['acs5'], ay0=YEARS['acs5']-4)}</p>"""
        html = page(f"{s['name']}: town profile", f"Lincoln County, Maine · baseline built from public federal data", body)
        fn = s["name"].replace(" ", "_") + ".html"
        (outdir / fn).write_text(html)
        pages.append((s, fn, body))
    def ic(s):
        return "n/a" if s["in_county"] is None else f"{s['in_county']:.0f}%"
    rows = "".join(f"<tr><td><a href='{fn}'>{s['name']}</a></td><td>{s['pop1']:,}</td><td>{s['pct']:+.1f}%</td>"
                   f"<td>{s['jobs']:,.0f}</td><td>{ic(s)}</td></tr>"
                   for s, fn, _ in sorted(pages, key=lambda x: x[0]["name"]))
    idx = page("Lincoln County town profiles", "19 towns and plantations · click a town for its profile",
               f"<table><tr><th>Town</th><th>Population {y1}</th><th>Change since {y0}</th><th>Jobs located in town</th><th>Residents working in County</th></tr>{rows}</table>"
               f"<p class='note'>{FOOT.format(pv=YEARS['pep_vintage'], ly=YEARS['lodes'], ay=YEARS['acs5'], ay0=YEARS['acs5']-4)}</p>")
    (outdir / "index.html").write_text(idx)
    combined = "".join(f"<div class='page'><h1>{s['name']}</h1><div class='sub'>Town profile · Lincoln County, Maine</div>{b}</div>"
                       for s, _, b in sorted(pages, key=lambda x: x[0]["name"]))
    (outdir / "all_towns_print.html").write_text(
        f"<!DOCTYPE html><html><head><meta charset='utf-8'><style>{CSS}</style></head><body>{combined}</body></html>")
    print(f"  town profiles: {len(pages)} towns -> {outdir}")
    return stats
