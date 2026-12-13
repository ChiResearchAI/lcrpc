"""Build every output from data/raw/.  Add --refresh to download the latest public data first.

    python run_all.py            # build from the data snapshot shipped in data/raw
    python run_all.py --refresh  # re-download from Census and BLS, then build
"""
import sys
from toolkit import baseline, dashboard, towns, workbook

if __name__ == "__main__":
    if "--refresh" in sys.argv:
        from toolkit import fetch
        fetch.main()
    print("Building outputs")
    baseline.build()
    towns.build()
    dashboard.build()
    workbook.build()
    print("Done. Open outputs/metrics_dashboard.html and outputs/town_profiles/index.html in a browser.")
