# Plots
Figures for the project poster, drawn from one recorded section of ball data (the raw accelerometer, the ball's state and the accelerometer classifier's level, and the UWB ranging to each player). The figures are `.png` files in this folder; the data behind them is in [`data_snapshots/`](data_snapshots/); the scripts are in [`tools/`](../tools/).

The default recording is `RAW #2` of [`data/ball_20261202_164221.csv`](../data/ball_20261202_164221.csv) (13.7 s, 22:42 UTC): two throws, the first registered as a hit on Player 2's pouch, the second a miss, each followed by bounces of up to 40 g.

## The plots
| File | What it is for | Script | Reads |
|------|----------------|--------|-------|
| `accel_raw.png` | The whole raw capture: acceleration magnitude \|a\| in g against time, every peak of 5 g or more labeled with its value. Shows how violent a throw, a hit and the bounces are, and how calm free flight is (near 0-2 g). | `plot_accel_raw.py` | `accel_raw.csv` |
| `accel_peak.png` | The shape of one impact: a few hundred ms of samples around the peak, one dot per sample. Shows how short a hit is (a few tens of ms) and how flat the signal is before and after. | `plot_accel_peak.py` | `accel_peak.csv` |
| `accel_peak_annotated.png` | The same, with the peak value labeled and a straight line fitted to the steady stretch before and after it (each side of the plot has a label with the accelerometer level there, the mean and the slope). The title says "Player Hit" when the ball went Thrown -> Hit around that peak, else "Throw". | `plot_accel_peak.py` | `accel_peak.csv`, `ball_state_changes.csv`, `accel_events.csv` |
| `range_raw.png` | Only the two ranges: distance from the ball to Player 1 and to Player 2 over time (about every 200 ms). | `plot_range.py` | `range_raw.csv`, `accel_raw.csv` (time axis length) |
| `combined_analysis.png` | Everything on one time axis: the accelerometer level (Rest / Held / Spinning) with a purple line at each impact the classifier reported, the acceleration, the ball state (Ready / Thrown / Hit / Unheld), and the two ranges. A dotted line in the color of the new state marks every ball-state change through both graphs. Shows how the sensors, the classifier and the game state line up in a throw. | `plot_combined.py` | `accel_raw.csv`, `range_raw.csv`, `ball_state_changes.csv`, `accel_events.csv` |

Things to know when reading them:
* **Ball state bands are not all to scale.** `Hit` lasts about 50 ms, so every state band is drawn at least 0.22 s wide (`MIN_STATE_WIDTH_S` in `plot_accel_raw.py`), centered on where it really was. The dotted lines are at the true times.
* **Absolute values above about 16 g are not reliable.** The sensor is set to a 16 g range and reads high (see [Refinement.md](../docs/Refinement.md)); the peaks are what the ball logged.
* **Player 1 is pouch slot 0 and Player 2 is slot 1** in the 12/2 recordings. This can change after a power cycle, so check the log's roll call for other recordings.
* **The classifier's impact value is not the peak.** `impact_mg` in `accel_events.csv` is the first sample over the threshold (3.0 g for the 38.9 g hit); the plots label peaks from the raw samples instead.

## Making the plots
The plot scripts only read the CSV snapshots, so the order is: snapshot a section, then plot it.

```sh
# one time: the plot scripts need matplotlib and numpy (in tools/requirements.txt)
pip install -r tools/requirements.txt

python3 -I tools/export_snapshots.py        # data/ball_*.csv -> plots/data_snapshots/*.csv
python3 -I tools/plot_accel_raw.py          # -> plots/accel_raw.png
python3 -I tools/plot_accel_peak.py         # -> plots/accel_peak.png and accel_peak_annotated.png
python3 -I tools/plot_range.py              # -> plots/range_raw.png
python3 -I tools/plot_combined.py           # -> plots/combined_analysis.png
```

With no options this reproduces the poster figures. Every plot script takes `--dir` (the snapshot folder), `--out` (where the `.png` goes) and `--title`, and `plot_accel_raw.py` / `plot_combined.py` also `--label-min` (smallest peak labeled, default 5 g) and `--label-gap`; `plot_accel_raw.py` has `--xyz` to add the x, y, z components. Run any script with `-h` for the details.

## Snapshotting another section of data
[`tools/export_snapshots.py`](../tools/export_snapshots.py) picks the recording, the section and the impact for the close-up, and writes the CSVs. (The raw accelerometer data only exists in the `RAW` captures the ball dumps when its button is pressed; see [Logging.md](../docs/Logging.md#raw-accelerometer-capture-log_accel_raw).)

1. **Find a capture.** `python3 -I tools/export_snapshots.py --file data/ball_X.csv --list` shows each capture's number, length and its big peaks with their times.
2. **Snapshot it.** `--seq N` chooses the capture. To keep only part of it, `--start` and `--end` (seconds from the capture's start, as in the `--list` times). To choose the impact for the close-up plots, `--peak-around T` (about when it is; it snaps to the largest sample within 150 ms). `--before` / `--after` set how much of the signal the close-up shows, and `--gap-before` / `--gap-after` how much around the impact the fit lines skip.
3. **Plot it** with the scripts above. Give the plots a fitting title (`--title`); the default titles say "two throws".

```sh
# the second impact (8.95 s) of the capture, with seconds 6 to 12 only
python3 -I tools/export_snapshots.py --start 6 --end 12 --peak-around 8.95
# another capture of another log, written to its own folder so the poster snapshot stays as it is
python3 -I tools/export_snapshots.py --file data/ball_20261202_155233.csv --seq 3 --out /tmp/snap
python3 -I tools/plot_combined.py --dir /tmp/snap --out /tmp/snap --title "Combined Analysis, Throw 3"
```

Everything in a snapshot starts at the first kept sample: `t_s` is seconds from there and `up_ms` is the ball's uptime (the only clock the log lines share; the laptop's receive times are bunched by Bluetooth). `snapshot_info.txt` records the log, capture, section and peak a snapshot came from.

### What is in `data_snapshots/`
| File | Columns |
|------|---------|
| `accel_raw.csv` | `up_ms, t_s, x_mg, y_mg, z_mg, mag_mg` (the raw samples; `mag_mg` is \|a\|) |
| `accel_peak.csv` | `up_ms, t_s, t_from_peak_ms, mag_mg, fit_segment` (the close-up window; `before` / `after` mark the samples the fit lines use) |
| `range_raw.csv` | `up_ms, t_s, slot, player, distance_mm` (the `RANGE` lines in the section) |
| `ball_state_changes.csv` | `kind, up_ms, t_s, from_state, to_state` (`start` row = the state when the section opens, then every `change`) |
| `accel_events.csv` | `kind, up_ms, t_s, from_level, to_level, impact_mg, level_at_impact` (`level_start`, `level_change` and `impact` rows) |
| `snapshot_info.txt` | where the data came from and the options used |
