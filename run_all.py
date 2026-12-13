"""Build every output from data/raw/.  Add --refresh to download the latest public data first.

    python run_all.py            # build from the data snapshot shipped in data/raw
    python run_all.py --refresh  # re-download from Census and BLS, then build
"""
import sys
from toolkit import baseline, dashboard, industry_screen, landing, towns, workbook

if __name__ == "__main__":
    if "--refresh" in sys.argv:
        from toolkit import fetch
        fetch.main()
    print("Building outputs")
    baseline.build()
    towns.build()
    industry_screen.build()
    dashboard.build()
    workbook.build()
    landing.build()
    print("Done. Open index.html in a browser.")
