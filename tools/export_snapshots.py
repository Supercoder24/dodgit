#!/usr/bin/env python3
"""Snapshot a selected section of a ball recording to CSV files in plots/data_snapshots/ (the input of every plot).

  python3 -I tools/export_snapshots.py --list                    which RAW captures a log has, and their big peaks
  python3 -I tools/export_snapshots.py                           the default: ball_20261202_164221.csv RAW #2, all of it
  python3 -I tools/export_snapshots.py --file data/ball_X.csv --seq 3
  python3 -I tools/export_snapshots.py --start 6 --end 12 --peak-around 8.95     only seconds 6-12, close-up of the 8.95 s peak

Choosing what is plotted:
  --file, --seq   the log (data/ball_*.csv, made by tools/ball_monitor.py) and the number of its RAW capture
                  (LOG_ACCEL_RAW; --list shows them)
  --start, --end  keep only this section of the capture, in seconds from the capture's start (default: all of it)
  --peak-around   about when the impact of the close-up plots is (s from the capture's start); it snaps to the largest
                  sample within 150 ms. Default 1.43 for the whole default capture, else the tallest sample of the section
  --before, --after              how much of the signal is in the close-up (s, default 0.32 and 0.30)
  --gap-before, --gap-after      the impact and its ring-down that the fit lines skip (s, default 0.02 and 0.04)

Written (times are the ball's uptime in ms; "t_s" is seconds from the first sample of the section):
  accel_raw.csv           the section: up_ms, t_s, x_mg, y_mg, z_mg, mag_mg (|a|)
  accel_peak.csv          the close-up: up_ms, t_s, t_from_peak_ms, mag_mg, fit_segment ("before" and "after" are the
                          stretches the fit lines are fitted to)
  range_raw.csv           RANGE lines inside the section: up_ms, t_s, slot, player, distance_mm (Player 1 = slot 0)
  ball_state_changes.csv  kind ("start" = the state when the section opens, "change"), up_ms, t_s, from_state, to_state
  accel_events.csv        kind ("level_start", "level_change", "impact"), up_ms, t_s, from_level, to_level, impact_mg
                          (the value in the ACCEL hit line: the first sample over the threshold, not the peak)
                          and level_at_impact
  snapshot_info.txt       where the data came from and the options used

The ball's uptime is the only clock the log lines share (the laptop's receive times are bunched by Bluetooth), so
that is the timestamp. Run the plot scripts (tools/plot_*.py) afterwards; see plots/PLOTS.md.
"""
import argparse
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # python -I drops the script dir

import numpy as np  # noqa: E402

import accel_trace  # noqa: E402
import plot_common as pc  # noqa: E402
from plot_accel_raw import find_peaks  # noqa: E402

DEFAULT_PEAK_AROUND = 1.43  # s: the Thrown -> Hit impact (38.9 g) of the default capture
PEAK_SNAP_S = 0.15


def write(out_dir, name, header, rows):
    path = os.path.join(out_dir, name)
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    print(f"wrote {os.path.relpath(path, pc.ROOT)} ({len(rows)} rows)")


def list_captures(path):
    for c in accel_trace.parse_raw_captures(path):
        if not c["complete"]:
            print(f"RAW #{c['seq']}: incomplete ({len(c['samples'])} of {c['expected']} samples), skipped")
            continue
        s = np.array(c["samples"], dtype=float)
        t = (s[:, 0] - s[0, 0]) / 1000.0
        peaks = find_peaks(t, s[:, 1] / 1000.0, 10.0, 0.3)
        text = ", ".join(f"{g:.1f} g at {tp:.2f} s" for tp, g in peaks) or "none"
        print(f"RAW #{c['seq']}: starts at ball uptime {c['up'] / 1000:.1f} s, {t[-1]:.1f} s long; peaks >= 10 g: {text}")


def select_snippet(t, mag, around, before, after, gap_before, gap_after):
    """The close-up window around the largest sample within PEAK_SNAP_S of `around` (s). Returns (index of the peak in
    t, mask of the window over t, ms from the peak for every sample, fit segment of each windowed sample: "before",
    "after" or "" for the impact itself and its ring-down)."""
    near = np.where(np.abs(t - around) <= PEAK_SNAP_S)[0]
    if len(near) == 0:
        sys.exit(f"no samples within {PEAK_SNAP_S * 1000:.0f} ms of --peak-around {around} s in this section "
                 f"({t[0]:.2f}-{t[-1]:.2f} s)")
    ip = near[mag[near].argmax()]
    tms_all = (t - t[ip]) * 1000.0
    w = (tms_all >= -before * 1000) & (tms_all <= after * 1000)
    tw = tms_all[w]
    seg = np.where((tw >= -before * 1000) & (tw <= -gap_before * 1000), "before",
                   np.where((tw >= gap_after * 1000) & (tw <= after * 1000), "after", ""))
    return ip, w, tms_all, seg


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--file", default=pc.DEFAULT_FILE, help="ball log (default: the poster recording)")
    ap.add_argument("--seq", type=int, default=pc.DEFAULT_SEQ, help="RAW capture number in the log")
    ap.add_argument("--list", action="store_true", help="list the RAW captures of --file and exit")
    ap.add_argument("--start", type=float, help="section start, s from the capture's start (default: 0)")
    ap.add_argument("--end", type=float, help="section end, s from the capture's start (default: the end)")
    ap.add_argument("--peak-around", type=float, help="about when the close-up impact is, s from the capture's start")
    ap.add_argument("--before", type=float, default=0.32)
    ap.add_argument("--after", type=float, default=0.30)
    ap.add_argument("--gap-before", type=float, default=0.02)
    ap.add_argument("--gap-after", type=float, default=0.04)
    ap.add_argument("--out", default=pc.SNAPSHOT_DIR)
    args = ap.parse_args()

    if args.list:
        list_captures(args.file)
        return

    cap, t_cap, mag_cap, _ = pc.load_capture(args.file, args.seq)
    cropped = args.start is not None or args.end is not None
    keep = (t_cap >= (args.start if args.start is not None else -1e9)) & \
           (t_cap <= (args.end if args.end is not None else 1e9))
    if keep.sum() < 10:
        sys.exit(f"fewer than 10 samples between {args.start} s and {args.end} s of this capture "
                 f"(it is {t_cap[-1]:.1f} s long)")
    samples = [s for s, k in zip(cap["samples"], keep) if k]  # (up_ms, mag_mg, x_mg, y_mg, z_mg)
    up0, up1 = samples[0][0], samples[-1][0]
    offset_s = (up0 - cap["samples"][0][0]) / 1000.0  # seconds from the capture's start to the section's start
    t = np.array([(s[0] - up0) / 1000.0 for s in samples])
    mag = np.array([s[1] for s in samples]) / 1000.0

    around = args.peak_around
    if around is None:
        around = t_cap[keep][mag.argmax()] if cropped else DEFAULT_PEAK_AROUND
    ip, w, tms_all, seg = select_snippet(t, mag, around - offset_s, args.before, args.after,
                                         args.gap_before, args.gap_after)

    os.makedirs(args.out, exist_ok=True)

    def t_s(up_ms):
        return f"{(up_ms - up0) / 1000.0:.3f}"

    # accel_raw: the section
    write(args.out, "accel_raw.csv", ["up_ms", "t_s", "x_mg", "y_mg", "z_mg", "mag_mg"],
          [[up, t_s(up), x, y, z, m] for up, m, x, y, z in samples])

    # accel_peak: the close-up, with the stretches the fit lines use
    rows = []
    for idx, label in zip([i for i in range(len(t)) if w[i]], seg):
        up, m = samples[idx][0], samples[idx][1]
        rows.append([up, t_s(up), f"{tms_all[idx]:.1f}", m, label])
    write(args.out, "accel_peak.csv", ["up_ms", "t_s", "t_from_peak_ms", "mag_mg", "fit_segment"], rows)

    # range_raw: the pouches' distances (slot 0 = Player 1, slot 1 = Player 2)
    ranges = pc.load_ranges(args.file, up0, up1)
    rows = [[up, t_s(up), slot, slot + 1, round(m * 1000)] for slot in sorted(ranges) for up, m in ranges[slot]]
    rows.sort(key=lambda r: (r[0], r[2]))
    write(args.out, "range_raw.csv", ["up_ms", "t_s", "slot", "player", "distance_mm"], rows)

    # ball_state_changes and accel_events: state / level changes and impacts
    states, levels, hits = pc.load_events(args.file, up0, up1)
    rows = [["start" if i == 0 else "change", up, t_s(up), states[i - 1][1] if i else "", name]
            for i, (up, name) in enumerate(states)]
    write(args.out, "ball_state_changes.csv", ["kind", "up_ms", "t_s", "from_state", "to_state"], rows)

    def level_at(up):
        name = levels[0][1]
        for tt, n in levels:
            if tt <= up:
                name = n
        return name

    rows = [["level_start" if i == 0 else "level_change", up, t_s(up), levels[i - 1][1] if i else "", name, "", ""]
            for i, (up, name) in enumerate(levels)]
    rows += [["impact", up, t_s(up), "", "", mg, level_at(up)] for up, mg in hits]
    rows.sort(key=lambda r: (r[1], r[0] != "level_start"))
    write(args.out, "accel_events.csv",
          ["kind", "up_ms", "t_s", "from_level", "to_level", "impact_mg", "level_at_impact"], rows)

    info = [f"source_file={os.path.relpath(args.file, pc.ROOT)}", f"raw_capture={args.seq}",
            f"capture_start_uptime_ms={cap['samples'][0][0]}",
            f"section_start_s={offset_s:.3f}", f"section_end_s={offset_s + t[-1]:.3f}",
            f"section_start_uptime_ms={up0}", f"section_end_uptime_ms={up1}",
            f"peak_around_s={around}", f"peak_at_s={offset_s + t[ip]:.3f}", f"peak_g={mag[ip]:.2f}",
            f"window_before_s={args.before}", f"window_after_s={args.after}",
            f"fit_gap_before_s={args.gap_before}", f"fit_gap_after_s={args.gap_after}"]
    with open(os.path.join(args.out, "snapshot_info.txt"), "w") as f:
        f.write("\n".join(info) + "\n")
    print("wrote", os.path.relpath(os.path.join(args.out, "snapshot_info.txt"), pc.ROOT))


if __name__ == "__main__":
    main()
