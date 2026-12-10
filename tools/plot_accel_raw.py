#!/usr/bin/env python3
"""Plot the raw accelerometer capture (|a| over time) from the CSV snapshot: plots/accel_raw.png.

  python3 -I tools/plot_accel_raw.py
  python3 -I tools/plot_accel_raw.py --dir path/to/snapshots --xyz --title "My title"

Reads accel_raw.csv from plots/data_snapshots/ (written by tools/export_snapshots.py, which is where a recording and
a section of it are chosen). Every peak of at least --label-min g is labeled with its value. This module also holds
the drawing helpers (peak labels, state strips) that tools/plot_combined.py uses.
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # python -I drops the script dir

import matplotlib.patheffects as pe  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

import plot_common as pc  # noqa: E402


def find_peaks(t, mag, min_g, min_gap_s):
    """Local maxima of |a| (the largest sample within +-50 ms) of at least min_g, tallest first, dropping any that
    is closer than min_gap_s to a taller one already kept (so the labels do not overlap). Returns [(t, g)]."""
    kept = []
    order = sorted((i for i in range(len(mag)) if mag[i] >= min_g), key=lambda i: -mag[i])
    for i in order:
        near = (abs(t - t[i]) <= 0.05)
        if mag[i] < mag[near].max():
            continue  # not a local maximum
        if all(abs(t[i] - tk) >= min_gap_s for tk, _ in kept):
            kept.append((t[i], mag[i]))
    return sorted(kept)


def label_peaks(ax, peaks):
    """Small value labels at each peak, like the markers of a spectrum plot. Centered above the peak; if a taller
    peak stands just before it (its line would run through the text) the label goes to the right of the peak."""
    for tp, g in peaks:
        after_taller = any(0 < tp - t2 < 0.45 and g2 > g for t2, g2 in peaks)
        ax.annotate(f"{g:.1f} g", (tp, g), xytext=(4 if after_taller else 0, 4), textcoords="offset points",
                    ha="left" if after_taller else "center", va="bottom", fontsize=11, color=pc.INK, zorder=6,
                    path_effects=[pe.withStroke(linewidth=2.5, foreground="white")])


def draw_signal(ax, t, mag, xyz=None, peaks=(), ref_x=None):
    """ref_x: put the "1 g" label inside the plot at this time (s) instead of past the right edge."""
    if xyz is not None:
        for k, (name, col) in enumerate(zip("xyz", ("#e0a030", "#2f855a", "#6b46c1"))):
            ax.plot(t, xyz[:, k], lw=0.8, alpha=0.55, color=col, label=name)
    ax.plot(t, mag, lw=1.6, color=pc.SIGNAL, label="|a|")
    ax.axhline(1.0, color=pc.INK, lw=0.8, ls=(0, (4, 4)), alpha=0.6)
    if ref_x is None:
        ax.text(t[-1], 1.0, " 1 g", va="center", ha="left", fontsize=13, alpha=0.8)
    else:
        ax.text(ref_x, 1.3, "1 g", va="bottom", ha="center", fontsize=13, alpha=0.8)
    label_peaks(ax, peaks)
    ax.set_xlim(t[0], t[-1])
    ax.set_xlabel("Time (s)")
    ax.set_ylabel("Acceleration magnitude |a| (g)")
    if xyz is not None:
        ax.legend(loc="upper right", ncol=4)


IMPACT_COLOR = "#8e44ad"
MIN_STATE_WIDTH_S = 0.22  # narrowest a Ball state band is drawn, so a 50 ms Hit is still a visible color


def draw_strip(ax, trans, end_ms, up0, colors, title, min_width=0.0, marks=(), vertical=()):
    """Colored bands for the transitions [(t_up_ms, name)]. A band narrower than min_width (s) is drawn min_width
    wide, centered on its true position and on top of its neighbors (not to scale, but every state is visible).
    marks: times (s) of vertical purple impact lines drawn over the bands; the band names avoid them.
    vertical: names written small and rotated 90 degrees in the middle of their band (for narrow bands)."""
    spans = [((a - up0) / 1000.0, (b - up0) / 1000.0, name) for a, b, name in pc.bands(trans, end_ms)]
    for z, (x0, x1, name) in enumerate(sorted(spans, key=lambda sp: -(sp[1] - sp[0]))):  # narrow ones on top
        width = x1 - x0
        if width < min_width:
            mid = (x0 + x1) / 2
            x0, x1 = mid - min_width / 2, mid + min_width / 2
        # each band and its white edges get their own z level, so a wide band's edge never shows through a narrow one
        ax.axvspan(x0, x1, color=colors.get(name, "#cccccc"), lw=0, alpha=1.0, zorder=2 + z)
        for x in (x0, x1):
            ax.axvline(x, color="white", lw=1.5, zorder=2 + z + 0.5)
        label = name.capitalize() if name.isupper() else name  # SPINNING -> Spinning, like the Ball state names
        if name in vertical:
            ax.text((x0 + x1) / 2, 0.5, label, rotation=90, ha="center", va="center", color="white", fontsize=7.5,
                    fontweight="bold", transform=ax.get_xaxis_transform(), zorder=20)
            continue
        need = 0.075 * len(label) + 0.1  # rough width of the bold 14 pt name in seconds
        cuts = [x0] + [m for m in sorted(marks) if x0 < m < x1] + [x1]
        gaps = sorted(zip(cuts, cuts[1:]), key=lambda g: g[0] - g[1])  # widest free stretch first
        if width >= min_width and gaps[0][1] - gaps[0][0] >= need:
            ax.text(sum(gaps[0]) / 2, 0.5, label, ha="center", va="center", color="white", fontsize=14,
                    fontweight="bold", transform=ax.get_xaxis_transform(), zorder=20)
    for x in marks:
        ax.axvline(x, color="white", lw=4.5, zorder=30)  # casing, so the line shows on any level color
        ax.axvline(x, color=IMPACT_COLOR, lw=2.5, zorder=31)
    ax.set_yticks([])
    ax.set_ylabel(title, rotation=0, ha="right", va="center", fontsize=15)
    ax.grid(False)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.tick_params(bottom=False, labelbottom=False)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dir", default=pc.SNAPSHOT_DIR, help="folder with the snapshot CSVs")
    ap.add_argument("--xyz", action="store_true", help="also draw the x, y, z components")
    ap.add_argument("--label-min", type=float, default=5.0, help="label peaks of at least this many g (default 5)")
    ap.add_argument("--label-gap", type=float, default=0.2, help="no label within this many s of a taller one")
    ap.add_argument("--title", default="Raw accelerometer data: two throws and their impacts")
    ap.add_argument("--out", default=pc.OUT_DIR)
    args = ap.parse_args()

    pc.style()
    _, t, mag, xyz = pc.load_accel_snapshot(args.dir)
    peaks = find_peaks(t, mag, args.label_min, args.label_gap)

    fig, ax = plt.subplots(figsize=(14, 5.5))
    draw_signal(ax, t, mag, xyz if args.xyz else None, peaks)
    ax.set_ylim(-1.5, max(46, mag.max() * 1.15))  # headroom for the labels above the tallest peaks
    ax.set_title(args.title, loc="left", pad=12)
    pc.save(fig, "accel_raw.png", args.out)


if __name__ == "__main__":
    main()
