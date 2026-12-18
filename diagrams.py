import os
import math
import tempfile

os.environ.setdefault("MPLCONFIGDIR", tempfile.mkdtemp())

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def _setup():
    plt.rcParams["font.family"] = "DejaVu Sans"
    plt.rcParams["axes.unicode_minus"] = False


def render(spec, output_path):
    _setup()
    tipe = spec.get("tipe")
    p = spec.get("parameter", {}) or {}

    fig, ax = plt.subplots(figsize=(4.5, 4))
    ax.set_aspect("equal", adjustable="datalim")
    ax.axis("off")

    if tipe == "segitiga":
        _segitiga(ax, p)
    elif tipe == "lingkaran":
        _lingkaran(ax, p)
    elif tipe == "koordinat":
        _koordinat(ax, p)
    elif tipe == "grafik_linear":
        _grafik_linear(ax, p)
    elif tipe == "grafik_kuadrat":
        _grafik_kuadrat(ax, p)
    elif tipe == "bangun_ruang":
        _bangun_ruang(ax, p)
    else:
        ax.text(0.5, 0.5, f"[Gambar: {tipe}]", ha="center", va="center", fontsize=12)

    fig.savefig(output_path, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return output_path


def _segitiga(ax, p):
    titik = p.get("titik", {"A": [0, 0], "B": [4, 0], "C": [0, 3]})
    pts = {k: np.array(v, dtype=float) for k, v in titik.items()}
    labels = p.get("label_sisi", {}) or {}

    if all(len(k) == 1 for k in pts):
        order = sorted(pts.keys())
    else:
        order = list(pts.keys())

    xs = [pts[k][0] for k in order] + [pts[order[0]][0]]
    ys = [pts[k][1] for k in order] + [pts[order[0]][1]]
    ax.plot(xs, ys, "k-", lw=1.6)

    for k, v in pts.items():
        ax.plot(v[0], v[1], "ko", ms=4.5)
        ax.annotate(k, v, textcoords="offset points", xytext=(6, 7),
                    fontsize=12, fontweight="bold")

    for side, teks in labels.items():
        if len(side) >= 2:
            a, b = side[0], side[1]
            if a in pts and b in pts:
                mid = (pts[a] + pts[b]) / 2
                ax.annotate(teks, mid, textcoords="offset points",
                            xytext=(0, -15), ha="center", fontsize=9)

    ax.autoscale()
    ax.margins(0.22)


def _lingkaran(ax, p):
    r = float(p.get("r", 7))
    sudut = p.get("sudut")
    label = p.get("label", "O")

    ax.plot(0, 0, "ko", ms=4.5)
    ax.annotate(label, (0, 0), textcoords="offset points",
                xytext=(6, 6), fontsize=12, fontweight="bold")

    if sudut:
        th = math.radians(float(sudut))
        theta = np.linspace(0, th, 120)
        ax.plot(r * np.cos(theta), r * np.sin(theta), "k-", lw=1.6)
        ax.plot([0, r], [0, 0], "k--", lw=1.0)
        ax.plot([0, r * math.cos(th)], [0, r * math.sin(th)], "k--", lw=1.0)
        ax.annotate(f"{sudut}°",
                    (r * 0.42 * math.cos(th / 2),
                     r * 0.42 * math.sin(th / 2)),
                    fontsize=9)
        ax.annotate(f"r = {r:g}", (r / 2, 0),
                    textcoords="offset points", xytext=(0, 7),
                    ha="center", fontsize=9)
    else:
        theta = np.linspace(0, 2 * math.pi, 240)
        ax.plot(r * np.cos(theta), r * np.sin(theta), "k-", lw=1.6)
        ax.plot([0, r], [0, 0], "k--", lw=1.0)
        ax.annotate(f"r = {r:g}", (r / 2, 0),
                    textcoords="offset points", xytext=(0, 7),
                    ha="center", fontsize=9)

    ax.autoscale()
    ax.margins(0.18)


def _koordinat(ax, p):
    titik = p.get("titik", {}) or {}
    garis = p.get("garis", []) or []

    ax.axhline(0, color="k", lw=0.8)
    ax.axvline(0, color="k", lw=0.8)
    ax.grid(True, linestyle=":", alpha=0.5)

    pts = {k: np.array(v, dtype=float) for k, v in titik.items()}
    for k, v in pts.items():
        ax.plot(v[0], v[1], "ro", ms=5)
        ax.annotate(f"{k}({v[0]:g}, {v[1]:g})", v,
                    textcoords="offset points", xytext=(6, 6),
                    fontsize=9)

    for seg in garis:
        if len(seg) >= 2:
            a, b = seg[0], seg[1]
            if a in pts and b in pts:
                ax.plot([pts[a][0], pts[b][0]],
                        [pts[a][1], pts[b][1]], "b-", lw=1.2)

    ax.autoscale()
    ax.margins(0.16)


def _grafik_linear(ax, p):
    m = float(p.get("m", 1))
    c = float(p.get("c", 0))
    x = np.linspace(-5, 5, 120)
    ax.plot(x, m * x + c, "b-", lw=1.6)
    ax.axhline(0, color="k", lw=0.8)
    ax.axvline(0, color="k", lw=0.8)
    ax.grid(True, linestyle=":", alpha=0.5)
    ax.set_xlabel("x")
    ax.set_ylabel("y")
    tanda = "+" if c >= 0 else "-"
    ax.set_title(f"y = {m:g}x {tanda} {abs(c):g}")


def _grafik_kuadrat(ax, p):
    a = float(p.get("a", 1))
    b = float(p.get("b", 0))
    c = float(p.get("c", 0))
    x = np.linspace(-6, 6, 240)
    y = a * x**2 + b * x + c
    ax.plot(x, y, "b-", lw=1.6)
    ax.axhline(0, color="k", lw=0.8)
    ax.axvline(0, color="k", lw=0.8)
    ax.grid(True, linestyle=":", alpha=0.5)
    ax.set_xlabel("x")
    ax.set_ylabel("y")
    ax.set_title(f"y = {a:g}x² + {b:g}x + {c:g}")


def _bangun_ruang(ax, p):
    jenis = p.get("jenis", "tabung")
    r = float(p.get("r", 7))
    t = float(p.get("t", 10))

    if jenis == "tabung":
        theta = np.linspace(0, 2 * math.pi, 120)
        ax.plot(r * np.cos(theta), t / 2 + 0.34 * r * np.sin(theta), "k-", lw=1.3)
        ax.plot(r * np.cos(theta), -t / 2 + 0.34 * r * np.sin(theta), "k-", lw=1.3)
        ax.plot([-r, -r], [-t / 2, t / 2], "k-", lw=1.3)
        ax.plot([r, r], [-t / 2, t / 2], "k-", lw=1.3)
        ax.annotate(f"r = {r:g}", (r / 2, t / 2),
                    textcoords="offset points", xytext=(0, 7),
                    ha="center", fontsize=9)
        ax.annotate(f"t = {t:g}", (r * 1.08, 0), fontsize=9)

    elif jenis == "kerucut":
        theta = np.linspace(0, 2 * math.pi, 120)
        ax.plot(r * np.cos(theta), -t / 2 + 0.34 * r * np.sin(theta), "k-", lw=1.3)
        ax.plot([-r, 0], [-t / 2, t / 2], "k-", lw=1.3)
        ax.plot([r, 0], [-t / 2, t / 2], "k-", lw=1.3)
        ax.annotate(f"r = {r:g}", (r / 2, -t / 2),
                    textcoords="offset points", xytext=(0, -15),
                    ha="center", fontsize=9)
        ax.annotate(f"t = {t:g}", (0.35, 0), fontsize=9)

    elif jenis == "bola":
        theta = np.linspace(0, 2 * math.pi, 240)
        ax.plot(r * np.cos(theta), r * np.sin(theta), "k-", lw=1.6)
        ax.plot(r * np.cos(theta), 0.34 * r * np.sin(theta),
                "k--", lw=0.9, alpha=0.5)
        ax.plot([0, r], [0, 0], "k--", lw=1.0)
        ax.annotate(f"r = {r:g}", (r / 2, 0),
                    textcoords="offset points", xytext=(0, 7),
                    ha="center", fontsize=9)

    else:
        ax.text(0.5, 0.5, f"[Bangun: {jenis}]", ha="center", va="center")

    ax.autoscale()
    ax.margins(0.18)
