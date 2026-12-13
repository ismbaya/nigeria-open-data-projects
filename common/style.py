"""Shared chart style, matching simonmbaya.com (navy, teal, brass, slate)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

NAVY, TEAL, BRASS, SLATE, LIGHT = "#163247", "#0F766E", "#B8862B", "#64748B", "#CBD5E1"

def setup():
    plt.rcParams.update({
        "font.family": "DejaVu Sans", "font.size": 10,
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.edgecolor": LIGHT, "axes.labelcolor": "#1E293B",
        "xtick.color": "#475569", "ytick.color": "#475569",
        "axes.titleweight": "bold", "axes.titlesize": 12, "axes.titlecolor": NAVY,
        "axes.titlelocation": "left", "figure.dpi": 150, "savefig.bbox": "tight",
        "axes.grid": True, "axes.axisbelow": True, "grid.color": "#EEF2F6", "grid.linewidth": 0.8,
    })

def source(fig, text):
    fig.text(0.01, -0.02, text, fontsize=7.5, color=SLATE, ha="left")
