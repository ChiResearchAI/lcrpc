"""Refresh data/raw/ from the public federal sources.

Run:  python -m toolkit.fetch
BLS asks automated clients to identify themselves: set CONTACT_EMAIL first, e.g.
      CONTACT_EMAIL=you@example.org python -m toolkit.fetch
Every source is public. The American Community Survey step uses a free Census API key read from the
CENSUS_API_KEY environment variable (https://api.census.gov/data/key_signup.html); without it, that step
is skipped and the shipped snapshot is kept.
"""
import csv, gzip, io, json, os, sys
from collections import defaultdict
from pathlib import Path
import requests
from .config import *

RAW = Path(__file__).resolve().parent.parent / "data" / "raw"
UA = {"User-Agent": f"lincoln-county-econ-toolkit ({os.environ.get('CONTACT_EMAIL', 'contact-not-set')})"}


def get(url, **kw):
    r = requests.get(url, headers=UA, timeout=120, **kw)
    r.raise_for_status()
    return r


def rows(text):
    return list(csv.DictReader(io.StringIO(text)))


def write(name, header, data):
    with open(RAW / name, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(data)
    print(f"  wrote {name} ({len(data)} rows)")


def fetch_pep():
    co = rows(get(SOURCES["pep_county"]).content.decode("latin-1"))
    out = []
    for r in co:
        if r["STATE"] == STATE_FIPS and r["COUNTY"] in ("000", COUNTY_FIPS):
            area = "Maine" if r["COUNTY"] == "000" else "Lincoln County"
            for y in range(2020, YEARS["pep_vintage"] + 1):
                out.append([area, y, r[f"POPESTIMATE{y}"], r[f"NATURALCHG{y}"],
                            r[f"INTERNATIONALMIG{y}"], r[f"DOMESTICMIG{y}"]])
    write("pep_county.csv", ["area", "year", "population", "natural_change",
                             "international_migration", "domestic_migration"], out)

    sub = rows(get(SOURCES["pep_towns"]).content.decode("latin-1"))
    years = list(range(2020, YEARS["pep_vintage"] + 1))
    out = []
    for r in sub:
        code = r["STATE"] + r["COUNTY"] + r["COUSUB"]
        if r["SUMLEV"] == "061" and code in TOWNS:
            out.append([code, TOWNS[code]] + [r[f"POPESTIMATE{y}"] for y in years])
    write("pep_towns.csv", ["ctycsub", "town"] + years, out)

    age = rows(get(SOURCES["pep_age"]).content.decode("latin-1"))
    out = []
    for r in age:
        if r["COUNTY"] == COUNTY_FIPS and int(r["YEAR"]) >= 2:   # YEAR 1 = April 2020 base; 2 = July 2020
            out.append([2018 + int(r["YEAR"]), r["POPESTIMATE"], r["AGE65PLUS_TOT"], r["UNDER5_TOT"],
                        r["AGE513_TOT"], r["AGE1417_TOT"], r["MEDIAN_AGE_TOT"]])
    write("pep_age_county.csv", ["year", "population", "age65plus", "under5", "age5to13",
                                 "age14to17", "median_age"], out)


SUPERSECTORS = {"10": None, "1011": "Natural resources & mining", "1012": "Construction",
                "1013": "Manufacturing", "1021": "Trade, transportation & utilities",
                "1022": "Information", "1023": "Financial activities",
                "1024": "Professional & business services", "1025": "Education & health services",
                "1026": "Leisure & hospitality", "1027": "Other services"}


def fetch_qcew():
    out = []
    for year in YEARS["qcew"]:
        for area in (COUNTY_AREA, STATE_AREA):
            for r in rows(get(SOURCES["qcew"].format(year=year, area=area)).text):
                own, ind = r["own_code"], r["industry_code"]
                if r["size_code"] != "0" or ind not in SUPERSECTORS or own not in ("0", "5"):
                    continue
                if own == "0" and ind != "10":
                    continue
                supp = r["disclosure_code"] == "N"
                name = SUPERSECTORS[ind] or ("Total all industries" if own == "0" else "Total private")
                out.append([area, year, "total" if own == "0" else "private", ind, name,
                            "" if supp else r["annual_avg_emplvl"], "" if supp else r["avg_annual_pay"],
                            "" if supp or ind == "10" else r.get("lq_annual_avg_emplvl", "")])
    write("qcew_annual.csv", ["area", "year", "ownership", "industry_code", "industry",
                              "employment", "avg_annual_pay", "location_quotient"], out)


def fetch_qcew_naics3():
    out = []
    for year in (2019, 2024):
        for area in (COUNTY_AREA, STATE_AREA):
            for r in rows(get(SOURCES["qcew"].format(year=year, area=area)).text):
                if r["own_code"] == "5" and r["agglvl_code"] in ("75", "55") and r["size_code"] == "0":
                    out.append([area, year, r["industry_code"], r["disclosure_code"], r["annual_avg_estabs"],
                                r["annual_avg_emplvl"], r["avg_annual_pay"], r.get("lq_annual_avg_emplvl", "")])
    write("qcew_naics3_private.csv", ["area", "year", "naics3", "disclosure", "estabs", "employment",
                                      "avg_annual_pay", "location_quotient"], out)


def fetch_laus():
    labor, unemp = f"LAUCN{STATE_FIPS}{COUNTY_FIPS}0000000006", f"LAUCN{STATE_FIPS}{COUNTY_FIPS}0000000004"
    vals = defaultdict(dict)
    for start, end in ((2015, 2019), (2020, 2025)):   # v1 API: up to 10 years per request
        body = {"seriesid": [labor, unemp], "startyear": str(start), "endyear": str(end)}
        r = requests.post(SOURCES["laus_api"], json=body, headers=UA, timeout=120).json()
        for s in r["Results"]["series"]:
            for d in s["data"]:
                if d["period"].startswith("M") and d["period"] != "M13" and d["value"] not in ("-", ""):
                    vals[(int(d["year"]), int(d["period"][1:]))][s["seriesID"]] = d["value"]
    out = [[COUNTY_AREA, y, m, v[labor], v[unemp]] for (y, m), v in sorted(vals.items())
           if labor in v and unemp in v]
    write("laus_monthly.csv", ["area", "year", "month", "labor_force", "unemployed"], out)


def fetch_lodes():
    y = YEARS["lodes"]
    gz = lambda p: gzip.decompress(get(SOURCES["lodes"].format(path=p)).content).decode()
    blk2sub = {r["tabblk2020"]: r["ctycsub"] for r in rows(gz("me_xwalk.csv.gz"))}
    for kind, cols in (("wac", None), ("rac", ["C000", "CA01", "CA02", "CA03", "CE01", "CE02", "CE03"])):
        recs = rows(gz(f"{kind}/me_{kind}_S000_JT00_{y}.csv.gz"))
        keep = cols or [c for c in recs[0] if c == "C000" or c[:2] in ("CA", "CE") or c.startswith("CNS")]
        agg = defaultdict(lambda: [0] * len(keep))
        for r in recs:
            s = blk2sub.get(r[f"{'w' if kind == 'wac' else 'h'}_geocode"], "")
            if s in TOWNS:
                for i, c in enumerate(keep):
                    agg[s][i] += int(r[c])
        write(f"lodes{y}_{kind}_by_town.csv", ["ctycsub"] + keep, [[s] + v for s, v in sorted(agg.items())])
    od = defaultdict(lambda: [0, 0, 0, 0, 0])
    pre = STATE_FIPS + COUNTY_FIPS
    for part in ("main", "aux"):
        for r in rows(gz(f"od/me_od_{part}_JT00_{y}.csv.gz")):
            w, h, n = r["w_geocode"], r["h_geocode"], int(r["S000"])
            ws, hs = blk2sub.get(w, ""), blk2sub.get(h, "")
            if h.startswith(pre):
                od[hs][0] += n; od[hs][1] += n if w.startswith(pre) else 0; od[hs][4] += n if ws == hs else 0
            if w.startswith(pre):
                od[ws][2] += n; od[ws][3] += n if h.startswith(pre) else 0
    write(f"lodes{y}_od_by_town.csv", ["ctycsub", "res_workers", "res_work_in_county", "jobs_in_town",
                                      "jobs_held_by_county_res", "res_work_same_town"],
          [[s] + v for s, v in sorted(od.items()) if s in TOWNS])


ACS_VARS = {"B19013_001E": "median_hh_income", "B25077_001E": "median_home_value", "B25003_001E": "occupied_units",
            "B25003_002E": "owner_occupied", "B25004_006E": "seasonal_vacant", "B25002_001E": "housing_units",
            "B19013_001M": "median_hh_income_moe", "B25077_001M": "median_home_value_moe"}


def fetch_acs():
    key = os.environ.get("CENSUS_API_KEY")
    if not key:
        raise RuntimeError("CENSUS_API_KEY not set")
    url = SOURCES["acs"].format(year=YEARS["acs5"])
    get_vars = "NAME," + ",".join(ACS_VARS)
    clean = lambda v: "" if v is None or str(v).startswith("-") else v   # Census codes suppressed values as large negatives
    out = []
    for geo_for, geo_in in (("county subdivision:*", f"state:{STATE_FIPS} county:{COUNTY_FIPS}"),
                            (f"county:{COUNTY_FIPS}", f"state:{STATE_FIPS}"), (f"state:{STATE_FIPS}", None)):
        from urllib.parse import quote
        q = f"?get={get_vars}&for={quote(geo_for, safe=':*')}" + (f"&in={quote(geo_in, safe=':*')}" if geo_in else "") + f"&key={key}"
        data = get(url + q).json()   # spaces sent as %20, the form the Census API documents
        hdr = data[0]
        for row in data[1:]:
            d = dict(zip(hdr, row))
            geo = d["state"] + d.get("county", "") + d.get("county subdivision", "")
            if "county subdivision" in d and geo not in TOWNS:
                continue
            name = TOWNS.get(geo) or ("Lincoln County" if "county" in d else "Maine")
            out.append([geo, name] + [clean(d[v]) for v in ACS_VARS])
    write(f"acs{YEARS['acs5']}_housing_income.csv", ["geo", "name"] + list(ACS_VARS.values()), out)


def main():
    RAW.mkdir(parents=True, exist_ok=True)
    for name, fn in (("Census population estimates", fetch_pep), ("BLS QCEW", fetch_qcew), ("BLS QCEW 3-digit", fetch_qcew_naics3),
                     ("BLS LAUS", fetch_laus), ("Census LEHD LODES", fetch_lodes),
                     ("Census ACS 5-year", fetch_acs)):
        print(name)
        try:
            fn()
        except Exception as e:   # keep the shipped snapshot for any source that fails
            print(f"  FAILED ({e}); keeping the existing file", file=sys.stderr)


if __name__ == "__main__":
    main()
