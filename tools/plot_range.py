#!/usr/bin/env python3
"""Plot the ball-to-player distances (UWB ranging) over time from the CSV snapshot: plots/range_raw.png.

  python3 -I tools/plot_range.py
  python3 -I tools/plot_range.py --dir path/to/snapshots --title "My title"

Reads range_raw.csv (distance to Player 1 = slot 0 and Player 2 = slot 1, about every 200 ms) and accel_raw.csv (only
for the length of the time axis, so it lines up with the other plots) from plots/data_snapshots/. Only the two
ranges: no states, impacts or other annotations (plots/combined_analysis.png has them all).
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # python -I drops the script dir

import matplotlib.pyplot as plt  # noqa: E402

import plot_common as pc  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dir", default=pc.SNAPSHOT_DIR, help="folder with the snapshot CSVs")
    ap.add_argument("--title", default="Distance from the ball to each player")
    ap.add_argument("--out", default=pc.OUT_DIR)
    args = ap.parse_args()

    pc.style()
    _, t, _, _ = pc.load_accel_snapshot(args.dir)
    ranges = pc.load_range_snapshot(args.dir)

    fig, ax = plt.subplots(figsize=(14, 5.5))
    pc.draw_ranges(ax, ranges, xlim=(t[0], t[-1]))
    ax.set_title(args.title, loc="left", pad=12)
    pc.save(fig, "range_raw.png", args.out)


if __name__ == "__main__":
    main()
