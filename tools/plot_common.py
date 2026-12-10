"""Shared loading and styling for the poster plots (plot_raw.py, plot_peak.py).

Default recording: data/ball_20261202_164221.csv, RAW #2 (13.7 s at about 146 Hz, ball uptime 168.6-182.2 s).
It holds two throws: throw 1 is registered as a hit on a pouch, throw 2 is a miss (it lands beside the
wearable), each followed by several bounces. Both release spikes and both landings are in the window.

Needs numpy and matplotlib (tools/requirements.txt).
"""
import os
import re
import sys

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import accel_trace  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_FILE = os.path.join(ROOT, "data", "ball_20261202_164221.csv")
DEFAULT_SEQ = 2
OUT_DIR = os.path.join(ROOT, "plots")

# Palette: one ink for the signal, quiet greys for structure, fixed colors per level / state.
INK = "#1f2933"
GRID = "#d9dee3"
SIGNAL = "#2b6cb0"
LEVEL_COLORS = {"REST": "#9aa5b1", "HELD": "#e0a030", "SPINNING": "#c0392b", "UNKNOWN": "#cccccc"}
STATE_COLORS = {"Ready": "#2f855a", "Thrown": "#c05621", "Hit": "#6b46c1", "Unheld": "#718096",
                "Roll Call": "#319795"}


def style():
    plt.rcParams.update({
        "font.family": "sans-serif", "font.size": 16, "axes.titlesize": 22, "axes.labelsize": 18,
        "axes.edgecolor": INK, "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK,
        "text.color": INK, "axes.spines.top": False, "axes.spines.right": False,
        "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8, "savefig.dpi": 300,
        "figure.dpi": 100, "legend.frameon": False,
    })


def load_capture(path=DEFAULT_FILE, seq=DEFAULT_SEQ):
    """Return (capture dict, t seconds from the first sample, |a| in g, xyz in g as an (n, 3) array)."""
    for c in accel_trace.parse_raw_captures(path):
        if c["seq"] == seq and c["complete"]:
            s = np.array(c["samples"], dtype=float)
            t = (s[:, 0] - s[0, 0]) / 1000.0
            return c, t, s[:, 1] / 1000.0, s[:, 2:5] / 1000.0
    sys.exit(f"no complete RAW #{seq} in {path}")


def load_events(path, up_start_ms, up_end_ms):
    """Ball state, accelerometer level and ACCEL hit events in a window of ball uptime.

    Returns (states, levels, hits): states / levels are [(t_up_ms, name)] transitions, starting with the one in
    force at up_start_ms (taken from the last transition before it); hits are [(t_up_ms, mg)].
    """
    st_re = re.compile(r"State: (.+?) -> (.+?) \(up=(\d+)\)")
    lv_re = re.compile(r"ACCEL level (\w+) -> (\w+) up=(\d+)")
    hit_re = re.compile(r"ACCEL hit up=(\d+) mg=(\d+)")
    import csv
    states, levels, hits = [], [], []
    with open(path, newline="") as f:
        for row in csv.reader(f):
            text = row[2] if len(row) > 2 else ""
            m = st_re.search(text)
            if m:
                states.append((int(m.group(3)), m.group(2), m.group(1)))
            m = lv_re.search(text)
            if m:
                levels.append((int(m.group(3)), m.group(2), m.group(1)))
            m = hit_re.search(text)
            if m:
                hits.append((int(m.group(1)), int(m.group(2))))

    def clip(trans):
        before = [x for x in trans if x[0] <= up_start_ms]
        inside = [(t, n) for t, n, _ in trans if up_start_ms < t < up_end_ms]
        first = (up_start_ms, before[-1][1] if before else (trans[0][2] if trans else "?"))
        return [first] + inside

    return clip(states), clip(levels), [h for h in hits if up_start_ms <= h[0] <= up_end_ms]


def load_ranges(path, up_start_ms, up_end_ms):
    """Ball-to-pouch distances from the RANGE lines in a window of ball uptime: {slot: [(t_up_ms, metres)]}.
    Slot 0 is Player 1 and slot 1 Player 2 in the 2026-12-02 recordings (docs/Refinement.md)."""
    import csv
    rng = re.compile(r"RANGE (\d+) slot=(\d+) uid=\S+ distance=(\d+) mm")
    out = {}
    with open(path, newline="") as f:
        for row in csv.reader(f):
            m = rng.match(row[2]) if len(row) > 2 else None
            if m and up_start_ms <= int(m.group(1)) <= up_end_ms:
                out.setdefault(int(m.group(2)), []).append((int(m.group(1)), int(m.group(3)) / 1000.0))
    return out


def bands(trans, end):
    """[(start, end, name)] from transitions [(t, name)] closed at end."""
    out = []
    for i, (t, n) in enumerate(trans):
        out.append((t, trans[i + 1][0] if i + 1 < len(trans) else end, n))
    return out


# ---- reading the CSV snapshots (written by export_snapshots.py) -----------------------------------------------
SNAPSHOT_DIR = os.path.join(OUT_DIR, "data_snapshots")
PLAYER_COLORS = ("#c2255c", "#0c8599")  # Player 1 (slot 0), Player 2 (slot 1)


def read_rows(directory, name):
    import csv
    with open(os.path.join(directory, name), newline="") as f:
        return list(csv.DictReader(f))


def load_accel_snapshot(directory):
    """accel_raw.csv -> (up_ms, t seconds, |a| in g, xyz in g as an (n, 3) array)."""
    rows = read_rows(directory, "accel_raw.csv")
    up = np.array([int(r["up_ms"]) for r in rows])
    t = np.array([float(r["t_s"]) for r in rows])
    mag = np.array([int(r["mag_mg"]) for r in rows]) / 1000.0
    xyz = np.array([[int(r["x_mg"]), int(r["y_mg"]), int(r["z_mg"])] for r in rows]) / 1000.0
    return up, t, mag, xyz


def load_range_snapshot(directory):
    """range_raw.csv -> {player: [(t seconds, metres)]} (Player 1 = slot 0, Player 2 = slot 1)."""
    out = {1: [], 2: []}
    for r in read_rows(directory, "range_raw.csv"):
        out.setdefault(int(r["player"]), []).append((float(r["t_s"]), int(r["distance_mm"]) / 1000.0))
    return out


def load_state_snapshot(directory):
    """ball_state_changes.csv -> (states, changes): states = [(up_ms, name)] starting with the state when the window
    opens; changes = the same without that first entry."""
    rows = read_rows(directory, "ball_state_changes.csv")
    states = [(int(r["up_ms"]), r["to_state"]) for r in rows]
    changes = [(int(r["up_ms"]), r["from_state"], r["to_state"]) for r in rows if r["kind"] == "change"]
    return states, changes


def load_event_snapshot(directory):
    """accel_events.csv -> (levels, impacts): levels = [(up_ms, name)] starting with the level when the window opens;
    impacts = [(up_ms, mg)]."""
    rows = read_rows(directory, "accel_events.csv")
    levels = [(int(r["up_ms"]), r["to_level"]) for r in rows if r["kind"] in ("level_start", "level_change")]
    impacts = [(int(r["up_ms"]), int(r["impact_mg"])) for r in rows if r["kind"] == "impact"]
    return levels, impacts


def draw_ranges(ax, ranges, xlim=None):
    """The two distances (m) against time, each line named at its right end. Shared by range_raw and combined_analysis."""
    import matplotlib.patheffects as pe
    top = max([m for pts in ranges.values() for _, m in pts] + [6.0])
    top = int(np.ceil(top))
    for player, color in ((1, PLAYER_COLORS[0]), (2, PLAYER_COLORS[1])):
        pts = ranges.get(player, [])
        if not pts:
            continue
        ax.plot([p[0] for p in pts], [p[1] for p in pts], color=color, lw=1.8, marker="o", ms=3.5, zorder=2)
        ax.annotate(f"Player {player}", pts[-1], xytext=(-4, 9), textcoords="offset points", ha="right",
                    fontsize=14, fontweight="bold", color=color,
                    path_effects=[pe.withStroke(linewidth=3, foreground="white")])
    ax.set_ylim(-0.2, top + 0.2)
    ax.set_yticks(range(0, top + 1))
    ax.set_ylabel("Distance from\nthe ball (m)")
    ax.set_xlabel("Time (s)")
    if xlim:
        ax.set_xlim(*xlim)


def save(fig, name, out_dir=OUT_DIR):
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, name)
    fig.savefig(path, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("wrote", os.path.relpath(path, ROOT))
