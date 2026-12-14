import base64, csv, io
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
RAW, OUT = ROOT / "data" / "raw", ROOT / "outputs"
BLUE, ORANGE, TXT, SEC, GRID = "#257de0", "#f47230", "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "text.color": TXT, "axes.labelcolor": SEC,
                     "xtick.color": SEC, "ytick.color": SEC, "axes.edgecolor": GRID})


def read(name):
    with open(RAW / name, newline="") as f:
        return list(csv.DictReader(f))


def num(x):
    return float(x) if x not in ("", None) else None


def clean(ax):
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.tick_params(length=0)


def fig_b64(fig):
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=160)
    plt.close(fig)
    return base64.b64encode(buf.getvalue()).decode()


def pct(a, b):
    return 100.0 * (b / a - 1)


CSS = """
body{font-family:-apple-system,Segoe UI,Helvetica,Arial,sans-serif;color:#191919;max-width:960px;margin:24px auto;padding:0 20px;line-height:1.45}
h1{font-size:24px;margin:0 0 4px} h2{font-size:17px;margin:28px 0 8px;border-bottom:1px solid #e6e6e6;padding-bottom:4px}
.sub{color:#666;font-size:13px;margin-bottom:18px} .tiles{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:12px}
.tile{border:1px solid #e6e6e6;border-radius:8px;padding:12px} .tile .k{font-size:12px;color:#666} .tile .v{font-size:24px;font-weight:600;margin:4px 0}
.tile .c{font-size:12px;color:#666} table{border-collapse:collapse;width:100%;font-size:13px} th,td{padding:6px 8px;border-bottom:1px solid #eee;text-align:right}
th:first-child,td:first-child{text-align:left} th{color:#666;font-weight:600} img{max-width:100%} .note{font-size:12px;color:#666} .moe{white-space:nowrap;color:#666;font-size:0.9em}
ul{padding-left:20px} a{color:#257de0} @page{size:letter;margin:12mm} @media print{body{font-size:10px;line-height:1.3;margin:0;max-width:none} .tiles{grid-template-columns:repeat(4,1fr);gap:8px} .tile{break-inside:avoid;padding:8px} .tile .v{font-size:20px} img{max-height:150px;display:block} h2{margin:8px 0 4px;font-size:13px} td,th{padding:2px 6px} ul{margin:4px 0} .page{break-after:page}}
"""


def page(title, sub, body):
    return f"<!DOCTYPE html><html lang='en'><head><meta charset='utf-8'><title>{title}</title><style>{CSS}</style></head><body><h1>{title}</h1><div class='sub'>{sub}</div>{body}</body></html>"
