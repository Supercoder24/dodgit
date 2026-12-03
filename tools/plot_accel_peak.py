#!/usr/bin/env python3
"""Plot the shape of one impact (a peak) with a snippet of the calm signal before and after it, from the CSV snapshot.

  python3 -I tools/plot_accel_peak.py
  python3 -I tools/plot_accel_peak.py --dir path/to/snapshots --title "Close up of Throw"

accel_peak.png            |a| in the window around the peak, one dot per sample, time in ms from the peak.
accel_peak_annotated.png  the same, with the peak (max) labeled with its value and a least-squares line fitted to the
                          steady stretch before and the one after the peak. Each side of the plot has a label with the
                          accelerometer level in force there (e.g. spinning), the mean and the slope of its line.

Reads accel_peak.csv (its fit_segment column says which samples each line is fitted to), ball_state_changes.csv and
accel_events.csv from plots/data_snapshots/. Which peak, how wide a window and where the fit stretches are is chosen
when the snapshot is made: tools/export_snapshots.py --peak-around / --before / --after / --gap-before / --gap-after.
The title is "Close up of Player Hit" when the ball went Thrown -> Hit within 1 s of the peak, else "Close up of Throw".
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # python -I drops the script dir

import numpy as np  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

import plot_common as pc  # noqa: E402

BEFORE_COLOR = "#2f855a"
AFTER_COLOR = "#c05621"


def fit(tms, mag, k):
    """Least-squares line over the samples selected by mask k: (x, y of the line, slope g/s, mean, value at the peak)."""
    slope, icpt = np.polyfit(tms[k] / 1000.0, mag[k], 1)
    x = np.array([tms[k].min(), tms[k].max()])
    return x, icpt + slope * x / 1000.0, slope, mag[k].mean(), icpt


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dir", default=pc.SNAPSHOT_DIR, help="folder with the snapshot CSVs")
    ap.add_argument("--title", help="title of plot accel_peak_annotated (default: see above)")
    ap.add_argument("--out", default=pc.OUT_DIR)
    args = ap.parse_args()

    pc.style()
    rows = pc.read_rows(args.dir, "accel_peak.csv")
    up = np.array([int(r["up_ms"]) for r in rows])
    tms = np.array([float(r["t_from_peak_ms"]) for r in rows])
    m = np.array([int(r["mag_mg"]) for r in rows]) / 1000.0
    seg = np.array([r["fit_segment"] for r in rows])
    up_peak = int(up[m.argmax()])

    levels, _ = pc.load_event_snapshot(args.dir)
    _, changes = pc.load_state_snapshot(args.dir)

    def level_at(ms_from_peak):
        name = levels[0][1]
        for tt, n in levels:
            if tt <= up_peak + ms_from_peak:
                name = n
        return name.lower()

    player_hit = any(frm == "Thrown" and to == "Hit" and abs(u - up_peak) <= 1000 for u, frm, to in changes)
    title_d = args.title or ("Close up of Player Hit" if player_hit else "Close up of Throw")

    def base(ax):
        ax.plot(tms, m, lw=1.4, color=pc.SIGNAL, zorder=3)
        ax.plot(tms, m, "o", ms=4, color=pc.SIGNAL, zorder=5)  # dots above the fit lines (zorder 4), the line below
        ax.set_xlim(tms[0], tms[-1])
        ax.set_xlabel("Time from the peak (ms)")
        ax.set_ylabel("Acceleration magnitude |a| (g)")

    fig, ax = plt.subplots(figsize=(11, 6))
    base(ax)
    ax.set_ylim(0, m.max() * 1.1)
    ax.set_title("Shape of one impact", loc="left", pad=12)
    pc.save(fig, "accel_peak.png", args.out)

    # The annotated plot is read small on the poster: all its text is a little larger than the other plots'.
    with plt.rc_context({"axes.labelsize": 21, "axes.titlesize": 25, "xtick.labelsize": 19, "ytick.labelsize": 19}):
        fig, ax = plt.subplots(figsize=(11, 6))
        base(ax)
        ax.set_ylim(-m.max() * 0.06, m.max() * 1.18)
        ax.set_ylabel("Acceleration\nmagnitude |a| (g)")  # two lines, so the larger label stays within the axis

        fb = fit(tms, m, seg == "before")
        fa = fit(tms, m, seg == "after")
        for (x, y, slope, mean, icpt), col, name, side in ((fb, BEFORE_COLOR, "Before", "left"),
                                                           (fa, AFTER_COLOR, "After", "right")):
            ax.axvspan(x[0], x[1], color=col, alpha=0.10, lw=0)
            ax.plot(x, y, color=col, lw=3.2, zorder=4)
            # No legend (too small on a poster): a block of text on the side of the plot, in the line's color, in the
            # empty middle height (clear of the line near the bottom and of the max label at the top).
            ax.text(0.03 if side == "left" else 0.97, 0.50, f"{name} ({level_at(x.mean())})", transform=ax.transAxes,
                    ha=side, va="bottom", fontsize=20, fontweight="bold", color=col, linespacing=1.4)
            ax.text(0.03 if side == "left" else 0.97, 0.495, f"Mean: {mean:.2f} g\nSlope: {slope:+.2f} g/s",
                    transform=ax.transAxes, ha=side, va="top", fontsize=20, color=col, linespacing=1.4)

        imax = m.argmax()
        ax.annotate(f"max {m[imax]:.1f} g", (tms[imax], m[imax]), xytext=(60, -8), textcoords="offset points",
                    fontsize=21, fontweight="bold", va="center",
                    arrowprops=dict(arrowstyle="-", color=pc.INK, lw=1.2))
        ax.plot(tms[imax], m[imax], "o", ms=10, color=pc.INK, zorder=5)
        ax.set_title(title_d, loc="center", pad=12)
        pc.save(fig, "accel_peak_annotated.png", args.out)
    print(f"peak {m[imax]:.2f} g; before mean {fb[3]:.2f} g slope {fb[2]:+.2f} g/s; "
          f"after mean {fa[3]:.2f} g slope {fa[2]:+.2f} g/s; title '{title_d}'")


if __name__ == "__main__":
    main()
