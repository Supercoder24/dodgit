#!/usr/bin/env python3
"""Combined analysis plot, drawn from the CSV snapshots in plots/data_snapshots/ only: plots/combined_analysis.png.

  python3 -I tools/plot_combined.py
  python3 -I tools/plot_combined.py --dir some/snapshots --out some/plots --title "My title"

Four panels on one time axis (seconds from the start of the snapshot), top to bottom:
  accelerometer level   Rest / Held / Spinning, with a purple line at every impact the classifier reported;
                        one of them is labeled with an arrow
  acceleration |a|      the raw capture, each peak of at least 5 g labeled
  ball state            Ready / Thrown / Hit / Unheld (bands narrower than MIN_STATE_WIDTH_S are drawn that wide, so
                        every state shows; not to scale)
  distance              ball to Player 1 and to Player 2 (slot 0 and 1), in metres
A dotted line in the color of the state it enters marks every ball-state change through both graphs.
Files read: accel_raw.csv, range_raw.csv, ball_state_changes.csv, accel_events.csv.
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # python -I drops the script dir

import matplotlib.patheffects as pe  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

import plot_common as pc  # noqa: E402
from plot_accel_raw import IMPACT_COLOR, MIN_STATE_WIDTH_S, draw_signal, draw_strip, find_peaks  # noqa: E402


def pick_labeled_impact(impacts_s, peaks, change_s):
    """The impact farthest from every labeled peak and every state change, so its label and arrow stay clear."""
    others = [tp for tp, _ in peaks] + list(change_s)
    return max(impacts_s, key=lambda x: min(abs(x - o) for o in others))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dir", default=pc.SNAPSHOT_DIR, help="folder with the snapshot CSVs")
    ap.add_argument("--out", default=pc.OUT_DIR)
    ap.add_argument("--title", default="Combined Analysis of Sensors during Two Throws")
    ap.add_argument("--label-min", type=float, default=5.0, help="label peaks of at least this many g")
    ap.add_argument("--label-gap", type=float, default=0.2, help="no label within this many s of a taller one")
    args = ap.parse_args()

    # --- read the snapshots
    up_ms, t, mag, _ = pc.load_accel_snapshot(args.dir)
    up0, up1 = int(up_ms[0]), int(up_ms[-1])
    ranges = pc.load_range_snapshot(args.dir)
    states, changes = pc.load_state_snapshot(args.dir)  # changes: (up_ms, from, to)
    levels, impacts = pc.load_event_snapshot(args.dir)
    impacts_s = [(up - up0) / 1000.0 for up, _ in impacts]
    peaks = find_peaks(t, mag, args.label_min, args.label_gap)

    # --- figure: level strip, |a|, ball state strip, distance
    pc.style()
    fig, axes = plt.subplots(4, 1, figsize=(14, 10), sharex=True,
                             gridspec_kw={"height_ratios": [0.5, 5, 0.5, 2.4], "hspace": 0.06})
    ax_lvl, ax_a, ax_st, ax_r = axes

    draw_strip(ax_lvl, levels, up1, up0, pc.LEVEL_COLORS, "Accelerometer\nlevel", marks=impacts_s)
    draw_strip(ax_st, states, up1, up0, pc.STATE_COLORS, "Ball state", MIN_STATE_WIDTH_S, vertical=("Thrown", "Hit"))

    draw_signal(ax_a, t, mag, None, peaks, ref_x=3.6)
    ax_a.set_ylim(-1.5, max(46, mag.max() * 1.15))  # headroom for the labels above the tallest peaks
    ax_a.set_xlabel("")
    ax_a.tick_params(labelbottom=False)

    pc.draw_ranges(ax_r, ranges, xlim=(t[0], t[-1]))

    # --- dotted line at every ball-state change (true time), through the |a| graph, across the state strip's
    # gaps and through the distance graph; under the data lines, dots and labels
    to_fig = ax_a.transData + fig.transFigure.inverted()
    gaps = [(ax_a.get_position().y0, ax_st.get_position().y1), (ax_st.get_position().y0, ax_r.get_position().y1)]
    for up, _from, name in changes:
        x = (up - up0) / 1000.0
        style = dict(color=pc.STATE_COLORS.get(name, "#cccccc"), lw=1.4, ls=(0, (1, 2.5)))
        for ax in (ax_a, ax_r):
            ax.axvline(x, zorder=1.8, **style)
        xf = to_fig.transform((x, 0))[0]
        for y0, y1 in gaps:
            fig.add_artist(Line2D([xf, xf], [y0, y1], transform=fig.transFigure, **style))

    # --- one impact line named with an arrow, from the free space of the |a| graph up to the level strip
    if impacts_s:
        xi = pick_labeled_impact(impacts_s, peaks, [(up - up0) / 1000.0 for up, _f, _n in changes])
        ax_a.annotate("Impact detected", xy=(xi, 0.0), xycoords=ax_lvl.get_xaxis_transform(),
                      xytext=(xi, 41.5), textcoords="data", ha="center", va="top", fontsize=14, fontweight="bold",
                      color=IMPACT_COLOR, annotation_clip=False, zorder=10,
                      path_effects=[pe.withStroke(linewidth=3, foreground="white")],
                      arrowprops=dict(arrowstyle="-|>", color=IMPACT_COLOR, lw=1.8, shrinkA=3, shrinkB=0))

    ax_lvl.set_title(args.title, loc="left", pad=12)
    pc.save(fig, "combined_analysis.png", args.out)


if __name__ == "__main__":
    main()
