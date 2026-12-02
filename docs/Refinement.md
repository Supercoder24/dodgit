# Testing and Refinement Log
Newest first. Entries before 12/2/2026 were reconstructed from the project's `.md` files, the git history and the logs in `data/`; none of them was written down at the time, so the **Setup** lines say what the files show, not what was planned, and nothing was labeled (see [Accelerometer.md](Accelerometer.md)). Where a number comes from a document it is named.

## 12/2/2026

### Table Test 2
#### Setup
Similar to Table Test 1. Wearables now sitting on rolling chairs about 15-20 ft apart. Chair backs oriented towards each other so the ball won't hit the wearable directly. Stood much closer to the chairs while throwing, to make sure it counted as that player that picked up the ball.

Connected to ball over bluetooth to log data this time. The following flags are set:
* LOG_STATE
* LOG_STATUS
* LOG_RANGE
* LOG_ACCEL_CLASS
* LOG_ACCEL_FEATURES
* LOG_ACCEL_RAW
Clicked the button to offload Raw data after each throw and landing.
#### Data
#### Results
100% success on hit rates, all 5 of them.
#### Actions

### Table Test 1
#### Setup
Wearables sitting on tables in the lab, about 10-12 ft apart. Picked up ball of ground by one, threw at table so bounced next to the other one, then picked up ball by the other one and threw back.
#### Data
No data collected. Just observed LEDs
#### Results
Wearables only detected hits about 4 in 10 times. Never detected hits when the ball hit the wearable itself, only when it hit the table next to it.
#### Actions
Re-run while logging data. Review logs for next steps

Things to check in that log, from what the earlier tests and docs say (none confirmed yet):
* A hit only counts in Thrown, and Thrown needs the ball Spinning **and** the thrower more than `THROW_RANGE_MM` (2 m) away. 10-12 ft is 3-3.7 m, so only the last ~1-1.7 m of the flight qualifies, about 0.1-0.2 s ([FSMs.md](FSMs.md), Plan.md Risk 6). Look for `Ready -> Thrown` before each miss; a throw that never enters Thrown is ignored by design.
* A ball that lands on the wearable is very close to it. Ranging fails when ball and pouch nearly touch (`TOO_CLOSE_MM` 300 mm), and a pouch within 300 mm is missing from about 8% of the rounds in the old logs (tests/sim/README.md). `Classify()` merges `CLASSIFY_ROUNDS` rounds for this reason, but check the `RANGE` lines around each hit.
* A soft or glancing impact may cross 2.5 g late or as a ramp, so `hit_mg` is below the peak, or it never crosses ([Accelerometer.md](Accelerometer.md#limitations-and-failure-modes), capture 9 in its list).
* The hit may have been lost because the Hit event never re-armed: a ball spinning fast keeps |a| above 1875 mg, so a real impact is not reported (found 11/30 in `140030`, not fixed). A 10-12 ft throw is spinning for the whole flight.
* `LOG_RANGE`, `LOG_ACCEL_FEATURES` and `LOG_ACCEL_RAW` are now on (settings.h), so press the button right after a throw to get the raw dump (wait for `RAW #n end` before the next).

## 11/30/2026
### First hardware runs of the v2 ball and the classifier: pick-up, throws, hits, raw accelerometer captures
#### Setup
First run of the v2 firmware (Unheld / Ready / Thrown / Hit, REMEMBER, new classifier) on the real ball and pouches, logged over Bluetooth with `tools/ball_monitor.py` (8 logs `data/ball_20261130_*.csv`, 13:52-14:50 local). Two pouches at first, a third from `140017` on. In order:
1. `135221`: a player picked the ball up and threw it at another player, hitting them.
2. `135603`: pick-up, throw, catch, two hits (each player once), after enabling `LOG_RANGE` and `LOG_ACCEL_FEATURES`.
3. `140030`: more throws; the last two hit a player.
4. `142712`: first try at raw captures (button pressed before the movement); `LOG_ACCEL_RAW` was still 0 in settings.h, so nothing was recorded.
5. `143154`, `143928`, `145048`: `LOG_ACCEL_RAW` captures (2000 samples, about 13 s, taken by short press **after** the movement, then a ~13 s dump during which nothing records). Walking with the arms swinging (3 captures, one with a 2.8 g knock while carried); tosses straight up (the first cut off, because the button took a while); three throws with normal / fast / slow spin; a drop from the hand and pick-up; a person without a pouch picking the ball up off the floor and throwing it at the wearer (it bounced off and rolled out, one pouch registered).

The ball rebooted twice during these runs (after a hard impact in `140030`, and between captures 3 and 4 of `145048`; the uptime counter also restarts between the two captures of `143928`). A hardware fault that is being fixed; the cause is not in the logs (the firmware does not print the reset cause).
#### Data
About 17 000 log lines. 7 captures are kept as fixtures (`cap_walk_a/b/c`, `cap_toss`, `cap_throws`, `cap_drop`, `cap_person`). Game logs `135603` and `140030`: 6 `Ready -> Thrown`, 6 `Thrown: Hit ... -> Classify` (2.7-39 g), 4 `Classify: HIT` (slots 0, 1, 0, 2 at 32-467 mm, "lives left 2" each time, so both blue steady on the pouches), 1 "closest is the thrower -> back to Ready" (a catch) and 1 "no pouch within 900 mm -> miss".
#### Results
* **Walking was read as flying, so a picked-up ball never reached Ready.** In `135221` the ball went `REST -> SPINNING` straight from the 2.56 g knock of grabbing it and never read `HELD`; Unheld -> Ready needs `HELD` plus a pouch within 1 m, so the hits were ignored. Later logs: `SPINNING` for 6.5 s of carrying (`140030`) and 8.5 s of a 13 s walk (`145048`); the walking captures were `SPINNING` 55-85% of the time. The old rule called any smooth stretch far from 1 g (45 ms) or 350 ms of smooth drift near 1 g a flight, and calm / smooth / drift windows kept `SPINNING` alive, which is what arm swings produce.
* **What separates walking from flight in the captures.** Walking is as smooth as a ball lying still (MASD median 31 mg) but has no 40 ms stretch below 350 mg (minimum 274-413 mg) and no smooth stretch above 1.5 g longer than 225 ms. Every normal- or slow-spin throw, toss and drop has 330-870 ms of free fall below 350 mg; the fast-spin throw has no free fall but a smooth 1.5-2.3 g plateau of 904 ms.
* **Pick-up and throws worked in `135603`:** Unheld -> Ready on a gentle pick-up (143 mm), Thrown when the thrower was beyond 2 m, the catch classified as "closest is the thrower" (back to Ready, nobody lost a life), two hits, each followed by Hit -> Unheld and then a dozen bounce / roll impacts that were correctly not counted a second time.
* **A hit was missed because the Hit event never re-armed (`140030`).** During the throw |a| stayed above 2.2 g for 1.3 s (the ball spinning fast: mean 2.4-5 g, peaks of 24 and 30 g as it passed a player at 692-1721 mm). A Hit needs |a| to fall below 1875 mg (3/4 of `IMPACT_MG`) after the previous crossing, so those impacts were never reported; the only Hit came 1.4 s later, 2.9 m past the player, and `Classify` correctly called it a miss. **Not fixed yet.**
* **The reboot on the last throw** came right after an 11.96 g impact while the ball was Unheld (STATUS min 143 mg, then no lines for ~7 s and the uptime restarted). Cause unknown: brownout, watchdog, hard fault or the sensor re-init path are all possible; the firmware has `CONFIG_HWINFO=y` but never logs the reset cause. **Not fixed yet.**
* **The button was unreliable.** It was read once per main-loop pass (about 211 ms in Unheld, one ranging round) and needed 3 passes to accept a press, so presses shorter than about 0.6 s were lost; a 3 s hold worked. Seen as the raw capture rarely starting.
* **The raw capture needs a procedure:** press right after the movement, wait for `RAW #n end` (~13 s) before the next one; presses during the dump are ignored. The times in a dump and in the live log differ by up to about 1 s (the dump times are reconstructed from line offsets at an assumed constant rate), so match them by shape, not by clock.
* **The person-without-a-pouch throw never entered Thrown** (`145048`, run 2): only one pouch was registered and the ball got at most 1.5 m from it, under the 2 m throw range, so the hit was ignored by design (minimum throw distance). The pick-up worked (`REST -> HELD`, Ready, pouch at 13-344 mm).
* `135221` reported `pouches=3` with two pouches in use; not explained (the later logs show 2, then 3 once a third pouch was switched on).
* The 2.5 g Hit threshold is crossed by pick-ups, tosses and bumps in the hand (several `ACCEL hit ... level=REST/HELD/SPINNING` lines before a throw); they are ignored outside Thrown, as designed.
* The clean-release latency to `SPINNING` is still the 67-84 ms measured on the 11/19 windows (not re-measured on these captures).
#### Actions (committed 12/2, "More testing and refinement")
* **Classifier:** `SPINNING` now needs free fall (`ACCEL_FREEFALL_MG` 350 for `ACCEL_SPIN_MS` 45), a plateau (`ACCEL_PLATEAU_MG` 1500 for `ACCEL_PLATEAU_MS` 400) or a smooth stretch within 500 ms of a Hit; the 350 ms drift rule is gone. `SPINNING` stays alive only on those, and on calm windows for `ACCEL_LANDING_MS` (3 s) after an impact; a ball that has been calm for 500 ms goes to `REST` without a short `HELD`. On the walks: 0% `SPINNING` in two, 22% in the one with the knock (was 49%).
* **Pick-up test on the real captures:** the walks reach Ready within 1.5 s and stay there, the person capture reaches Ready after the pick-up at about 8 s, a ball lying still never does (`test_pickup_reaches_ready`, which runs the classifier and the Unheld -> Ready rule on the fixtures). 7 captures added as fixtures; tests for walking, throws / drop / toss, and each kind of flight evidence on synthetic traces.
* **Cost accepted:** a fast-spin throw is seen 400 ms after release (about 2-3 m at 5 m/s), and drift flights near 1 g are only seen after the impact: 17 of the 21 flights of 11/19 read `HELD` before the crossing now (those windows hold only ~0.5 s before the crossing, and none of the five flights of today is of that kind).
* **Button:** sampled every 5 ms from the accelerometer thread (`button_scan_in_background`) with a 20 ms time-based debounce; the main loop only reads the counted events. Host simulation unchanged (it samples inside `button_poll`).
* **Tools:** `ball_monitor.py --only CATEGORIES` (print only some categories, everything still saved; `raw` is the begin / end lines of a raw dump), the raw capture timestamps are made non-decreasing in `accel_trace.py` (a clock running back by 1 ms looked like a stall and reset the classifier in replays). `LOG_RANGE`, `LOG_ACCEL_FEATURES`, `LOG_ACCEL_RAW` on for the next tests.
* The firmware builds with the NCS toolchain and the host tests (including the 21 simulator scenarios) pass; **none of today's changes (classifier, button) has been flashed or run on a board yet.**
* Still open: the Hit re-arm under spin, the reset cause, the labeled capture list (14 items) in [Accelerometer.md](Accelerometer.md#captures-still-to-take-on-hardware): carrying (4), throws (7) and drops (12) now have one capture each, the rest are untouched, and a hit on a person (9) and a catch (10) have none.

## 11/23-11/24/2026
### Host simulation of the real firmware (`tests/sim`)
#### Setup
No boards. The ball and pouch firmware run unmodified on the host against a simulated radio (several nodes in one process, scripted accelerometer levels). 71 scenarios (21 core): joins in any order, late and rebooted pouches, lost frames, Reset as join window, soak with 10% loss, thrower hand-over, hit / miss.
#### Data
`tests/sim/run.sh --all`, about 20 s. Mutation testing of the scenarios on 11/24.
#### Results
Three real protocol bugs found and fixed ([FINDINGS.md](../tests/sim/FINDINGS.md)):
1. A late pouch could miss its only chance to join: RESET stopped being re-sent once all known pouches had acknowledged. Now repeated every `RESET_KEEPALIVE_MS`.
2. A lone pouch (or all pouches) that rebooted never got its slot back: the ball held every REMEMBER back after a round that heard nobody. Now it waits out the hold (<= ~12 ms).
3. The RESET keepalive never left the antenna: the radio was forced off while the frame was still being sent (~0.19 ms). Only the radio model could see it; the pure-C tests could not.

Also: one scenario driver hung because the simulator clock is whole picoseconds (a simulator bug, not a product bug). Mutation testing found 3 behaviours with no scenario (launch spike is not a hit, close players do not swap the thrower, Reset from Ready / Thrown / Hit); scenarios added.
#### Actions
All 71 pass. The simulator does not model RF (antenna pattern, body shadowing, real loss), the real accelerometer or the real classifier, so none of this replaces the hardware checks left in [Plan.md](Plan.md): LED legibility (E5), short-throw detection window (Risk 6), Bluetooth log throughput (F1), tuning of every distance and `ACCEL_*` threshold.

## 11/19/2026
Three pieces of work on the old firmware, newest first: a design discussion on the new logs, the repeat of the two-player sequence with the new logging, and the logging itself. The analysis scripts were throwaway and are not in the repo; every number below can be re-derived from the CSVs in `data/`.

### Design discussion after the 3:05 PM logs (nothing implemented)
#### Setup
Questions put to the `BURST` windows, `RANGE` and `STATUS` lines of `150548`: does spin explain the missing free fall; could "flight" mean a steady |a| instead of |a| < 700 mg; could Ready -> Armed use range plus steadiness and Armed -> Classify an edge detector; how would a throw with about 1 g of spin be told from a ball set down while the player walks away. No code was changed.
#### Data
20 usable `BURST` windows of `150548`, its `RANGE` lines (about 200 ms apart, the log throttle) and its `STATUS` lines; the same for the 3:47 run of 11/17 (`154719`) for the range rates.
#### Results
* **The spin theory holds in part.** In A's first throw the ball crossed about 5 m in about 0.6 s (slot 0 2790 -> 6207 mm, slot 1 4879 -> 719 mm), yet |a| read 0.85-1.28 g for the whole flight (`STATUS min` 843-866 mg; BURST #3 in 100 ms windows: mean 0.9-1.2 g, spread 17-36%), never below 700 mg. Flat plateaus after impacts say the same: 6.4 g for about 230 ms (BURST #4, flat within 2%), 3.8 g (#8), 2.2 g decaying slowly (#9), 7.6 g for 200+ ms (#14, flat within 1.5%), 0.54 g (#4, #5). A constant, slowly decaying level is what a rotating sensor reads (|a| = w^2 r); if the sensor sits 3-4 cm off the ball's centre, 700 mg is only about 2 rev/s (the radius is an assumption). It is an inference: there is no gyroscope.
* **Not every throw spins.** A's throw "as far as possible" (#25) read 0.03-0.2 g for the whole flight (min 23-114 mg before the accepted impacts #25-27), so the gate works for some throws and fails for others.
* **The hit in that first throw was rejected.** The 35 g impact (#3) happened with the ball 445-719 mm from B, inside `HIT_DISTANCE_MM`, and was ignored (`ffage=1333 ms`, `min150=886 mg`). The next accepted crossing came about 1 s later at 1.69 m from B and `Classify` said miss.
* **A second failure besides the gate: the re-arm hysteresis.** A crossing is used up until |a| falls below 1875 mg. After #3 the ball spun at 6.4 g, never fell below that, and a further 40 g shock about 260 ms later (`STATUS peak=40572`) produced no crossing, no `IMPACT ignored` line and no burst. 5 of the 18 `STATUS` windows with a shock of 8 g or more had no crossing at all (others fell inside an earlier crossing's capture). The same failure was found again on 11/30 (`140030`) and is still open.
* **Steady |a| is not a flight signature near 1 g.** A ball held still reads 0.93 g with a 6-9% spread (BURST #6), a ball lying still about +-3%; the real 1 g flight above was less steady (17-36%). Only an actively swung ball is sporadic (20-120%).
* **What does separate impacts from non-impacts is the jump between two consecutive samples** (largest within +-30 ms of the crossing, 20 crossings): 5 smooth crossings (swing and wind-up ramps: #2, #7, #13, #18, #24) jumped 0.16-0.84 g; 11 sharp ones (hits and landings) 3.2-31 g; 4 sat in between at 1.8-2.7 g (#5, #6, #11, #12; #6 was a hand bump, the other three were accepted impacts). This does not depend on the baseline level, so spin does not affect it. The old "launch spike" was this ramp: |a| climbs to about 8 g over about 400 ms (#2) and the release is a fall to about 1.3 g in about 25 ms, not a spike.
* **Ready -> Armed fired at the wind-up.** In A's first throw it armed (up 44.0 s) with the ball 893 mm from A; the release was about 0.6 s later (STATUS peaks 5.4 and 8.1 g, then slot 0 1222 -> 2790 mm). The arm reaches about 1.0-1.2 m, more than `LEAVE_DISTANCE_MM` (700 mm).
* **A throw with 1 g of spin cannot be told from a set-down ball by the accelerometer.** A rigid spin gives a constant reading in the ball's own frame, like rest, and the `still=` counter calls a clean free fall still (`still=307 ms` during the long throw, |a| 23-152 mg), so it cannot be a veto. What does separate them: ball speed from the range rate (every throw 4.4-12 m/s for 3-5+ rounds; a pouch jogging to a ball lying on the ground 2.1-3.9 m/s), the speed rising from 0 to 5+ m/s within about 200 ms, other pouches' ranges changing, and a swing peak of 5-8 g before the release against 1-2.5 g while carried.
* Caveats: one session; the rates are from 200 ms spacing and the firmware ranges faster but with about +-50-100 mm noise per round, so a rate needs a fit over about 100 ms; the target user throws slower than these testers (the jog / throw gap of 3.9 vs 4.4 m/s is thin); no data of a real set-down and walk-away or a slow toss.
#### Actions
Nothing implemented. Proposal: Ready -> Armed from distance beyond arm's reach plus a sustained range rate plus a smooth |a| after a swing peak; Armed -> Classify from an edge (jump) detector instead of the gate and the level-based re-arm. Captures needed before fixing thresholds: ball set down while the player walks away, walking with the ball, a slow toss. The free-fall gate was actually replaced by the classifier of Plan.md Part C (see the entry below and 11/23-11/30).

### Ball with `BURST` windows, two pouches, repeat of the scripted sequence (3:03 and 3:05 PM; old firmware: Disarmed / Ready / Armed / Classify / Inform)
#### Setup
`ball_20261119_150326.csv` and `..._150548.csv`, two pouches (slots 0 and 1), logged with the old free-fall gate (`|a| < 700 mg` before an impact) and the logging added the same day (next entry). The sequence of 11/17 was repeated, with extras: in the first run A caught the ball when it hit them and then dropped it; in both runs, after the normal sequence, A threw the ball as far as possible and B picked it up off the ground and threw it as far as possible; after the second run A picked the ball up and dropped it twice. Each `BURST` window is 140 samples of |a| (clipped at 32 767 mg): 100 ending at the crossing and 40 after it. The samples are 6.5-6.8 ms apart (about 147 Hz effective, not 200), so a window runs from about -700 ms to +250 ms around the crossing (the earlier text here said "about 100 ms before"). Commits that day: "No LED strip on ball", "Attempt to fix errors", "More testing", "Collect more data".
#### Data
30 complete `BURST` windows (10 in `150326`, 20 in `150548`), 7 logged `Ready -> Armed`, 6 `Classify` misses, 0 hits, 1 sensor stall (`peak=0` lines until the re-init) over the two files. `150548` holds the one complete run, from Roll Call to the end of the far throws.
* `150326` (3:03) is not a usable run. Roll Call took about 45 s to get both pouches; the ball reached Ready, armed once (21:04:33) and **rebooted twice**: the uptime fell from 70.3 s to 5.4 s right after a 23.9 g impact, and again right after a `STATUS peak=33331` shock. Each time the ball came back in Roll Call with `pouches=0` and never left it (the pouches had not been restarted), and the log ends there. The run was repeated as `150548`.
* `150548` (3:05): 8 Armed stretches (6 logged), 6 `Armed -> Classify` and every one "no pouch within 900 mm -> miss", 1 `Ready -> Classify` ("closest is the thrower"), 1 Armed timeout, 14 `IMPACT ignored` lines (the `rejected=` counter reached 20), 7 accepted impacts, 13 rejected ones with a `BURST`, 0 `HIT`; the pouches read `lives=3` all the way, so nobody lost a life. The log ends at 21:07:37 with `RANGE none answered`: after the far throw the ball was out of range of both pouches (and probably of Bluetooth), so B's far throw, the catch (it belonged to the lost run) and A's two drops are not in the data.
#### Results
* **The free-fall gate cannot see the flights.** Before a landing |a| is ~1000-1340 mg and drifts smoothly (a spinning ball), never below 700 mg. 13 of the crossings in `150548` were rejected for "no free fall just before" ([Accelerometer.md](Accelerometer.md#results-on-the-recordings); the first count in Plan.md C1 was 8 of 11), some of them probably real landings and bounces. The full analysis is the entry above.
* **A hit was missed in the first throw:** a 35 g impact 445-719 mm from B was rejected, and 1 s later a weak crossing 1.69 m away was classified as a miss.
* After a landing the ball reads 3.8 g flat for 150+ ms (still spinning); impacts reach 33 g (clipped).
* One swing in a hand (`150548 #12`) was accepted as a throw because |a| dipped under 700 mg for 30 ms: a false accept.
* A hard shock stalls the LIS2DH: the log shows `peak=0` and `accel_errors=1` until recovery (once, at 21:07:28, right after the landing of the last far throw: a 4.8 g crossing, `STATUS peak=6852`; the earlier 39 g shock of that throw did not stall it).
* **The reboots on hard impacts were first seen here** (twice in `150326`, 24 g and 33 g), before the two on 11/30. Cause not investigated; the firmware did not log the reset cause.
* **Lines were lost in the busiest stretch of `150548`** (up 58-90 s). Three `State:` lines are missing (the `STATUS` lines show Armed at 62.9 s and 88.5 s and Ready at 73.9 s with no matching line), `BURST` #15-17 and #21-23 and `IMPACT ignored` #12-14, #18, #19 are absent. A burst is about 10 lines and `RANGE` is now also logged in Armed, so the 48-line Bluetooth queue overflowed and nothing counted the drops (Plan.md Part F added `log_dropped=` later). Every count taken from this file is a lower bound.
#### Actions
Replaced the gate by a classifier (Rest / Held / Spinning levels plus a Hit event) built on these windows (Plan.md Part C, steps 3-4). These 30 windows became the regression fixtures `burst_*.txt`. Thresholds were fitted to unlabeled traces, which is why the 11/30 walking test could break them.

### Diagnostic logging added after the analysis of the 11/17 two-player runs
#### Setup
The 11/17 logs could not show why real hits were ignored: no raw samples, no ranges in Armed, no way to order events (the laptop's receive times are bunched by Bluetooth batching). Logging only; the state machine behaves as before (the same impacts are accepted and rejected).
#### Data
Not a test. Built with the NCS toolchain (flash 30.4%, RAM 37%); the `ball_monitor.py` unit tests pass. Flashed and used in the 3:03 and 3:05 PM runs (previous entries).
#### Results
Added to the ball ([impact.c](../ball/src/impact.c), [main.c](../ball/src/main.c)):
* `BURST` lines: raw |a| (mg) around every threshold crossing, accepted, rejected or inside the cooldown (100 samples before, 40 after), a header (`BURST #n trigger up=... mg=... accepted|rejected|cooldown ffage=... min150=... also=... samples=... pre=...`) plus data lines of 16 samples. One line is printed per main-loop pass so ranging is not stalled; at most 3 finished bursts are queued, and a gap in `#n` shows a dropped one.
* `STATUS ... min=` (lowest |a| per 250 ms); `ffage=` (ms since the latest free-fall sample) and `min150=` (lowest |a| in the 150 ms before the crossing) on `IMPACT` and `IMPACT ignored`; the `thrown` line prints both the first and the latest free fall; `RANGE` also in Armed; `State: A -> B (up=ms)` so events can be ordered on the ball's own clock.
* `ball_monitor.py` colors `BURST` lines as their own category; README and test updated.
#### Actions
Run the same sequence again (next entry). Known weakness found afterwards: the added lines overflow the Bluetooth queue in busy stretches (see above), and the first window length was documented wrongly (about 0.7 s before, not 0.1 s or 0.5 s).

## 11/17/2026
### Two-player scripted runs, 3:46 and 3:47 PM (old FSM with the free-fall gate; analyzed on 11/19)
#### Setup
`ball_20261117_154614.csv` (3:46) and `..._154719.csv` (3:47): the ball and two pouches, one worn by each of two players (A = slot 0, B = slot 1, inferred from the first pick-up), standing about 8-9 m apart at the start. Times inside the CSVs are UTC (local = UTC-6). The same scripted sequence was run twice, with the transitions expected at each step:
1. A starts with the ball: Disarmed -> Ready.
2. A throws it and hits B: Ready -> Armed -> Classify -> Inform -> Disarmed.
3. The ball bounces off B and hits the ground: Disarmed.
4. B picks it up and throws it at A: Disarmed -> Ready -> Armed.
5. The ball hits A, bounces off and hits the ground: Armed -> Classify -> Inform -> Disarmed.
6. A picks it up and throws at B but misses; the ball hits the ground: Disarmed -> Ready -> Armed -> Classify -> Disarmed.
7. B does the same at A.

Both runs are one ball session: it was not rebooted (uptime 65 s at the end of 3:46, 72 s at the start of 3:47) and the monitor was only reconnected, so 3:47 starts in the Ready left over from 3:46. No video or labels: what each throw physically did was read from the `RANGE` lines, and some throws did not go as scripted.
#### Data
Only `STATUS`, `RANGE` (not in Armed yet), `State:`, `IMPACT` / `IMPACT ignored` lines; no raw accelerometer data.
* 3:46: 7 `Ready -> Armed`, 2 `Armed -> Classify` (1 miss, 1 "closest is the thrower"), 2 `Ready -> Classify` (both "thrower"), 4 Armed timeouts, 1 `throw cancelled`, 4 accepted impacts (6.4, 3.1, 2.7, 4.0 g) and 17 ignored (2 of them 5 g or more), **0 hits**.
* 3:47: 5 `Ready -> Armed`, 3 `Armed -> Classify` (1 HIT, 2 misses), 2 Armed timeouts, 3 accepted impacts (3.9, 3.1, 2.9 g) and 26 ignored (9 of them 5 g or more), 1 HIT (slot 1 at 144 mm, hit #20863, acknowledged, 3 -> 2 lives).
#### Results
* **Of the scripted hits only one was reported, and it came about 3.2 s late.** In 3:47 the ranges show A's first throw crossing about 9 m in about 1 s (7-9 m/s) and reaching B (134 mm), with impacts of 5-33 g, all ignored as "no free fall just before". The `HIT` came from a 3.9 g bump when B picked the ball up. In 3:46 no throw was reported as a hit at all.
* **6 of the 12 Armed stretches ended in the 6 s timeout instead of Classify**, and in each of them the landing or hit was an ignored impact (in Armed, or just before arming). The ball was then usually already in the other player's hands.
* **Ready -> Armed was late.** In 8 of the 12 `thrown` lines the first free fall since entering Ready began only 35-54 ms before arming, although the flights lasted about a second: the ball armed on the bounce after landing, not on release. Hypothesis then: a spinning ball does not read below 700 mg. It could not be checked (no raw samples, no `RANGE` in Armed); this is what the logging added on 11/19 was for.
* **A ball that has just landed near its thrower is picked up again.** `PICKUP_DISTANCE_MM` (1000) is larger than `HIT_DISTANCE_MM` (900) and a landing ball has just moved: in 3:46 (about 21:46:41) one `Classify` miss (B itself at 924 mm) was followed by Disarmed -> Ready -> Armed within about 2 ms ("pick-up" at 824 mm), then Classify -> Ready -> Armed again; a similar pick-up at 747 mm in 3:47.
* **`Classify` is a single snapshot at the first accepted impact**, which was not always the real hit: a 6.4 g spike about 0.1 s after arming (the ball 0.9 m from its thrower, 8.4 m from the target) was classified, and a throw that landed 2 m short of A never reached Classify.
* **Armed is a dead end for 6 s** when someone other than the thrower picks the ball up (B held it for about 2.5 s in 3:46).
* The 2 misses classified in 3:47 were right (A's throw went 6 m past B; the last throw ended 1.1 m from B). Pouches and ranging looked healthy throughout: ranges were steady and the one `HIT_ACK` worked.
* One sensor stall at 3:47:04, after a 10.3 g impact, recovered within about 200 ms. From then on every `STATUS` line of that file is colored `warn` by the monitor because `accel_errors=1`; that is only display.
#### Actions
No code was changed during the analysis. The suspects, in the order they were ranked: the free-fall impact gate, Ready -> Armed depending on free fall, the pick-up distance, the single `Classify` snapshot, the Armed dead end. Next step was the diagnostic logging and a repeat of the same sequence (see 11/19).

### Ball and one wearable, external reset button, and the first round of refinements (old firmware: Disarmed / Ready / Armed / Classify / Inform)
#### Setup
5 logs `ball_20261117_*.csv` (15:20-15:47 local), ball with one pouch at first; in `152018` a second pouch joined after a restart at about 15:21 (`pouches=2` from then on). Commits: "Refine state machine transitions", "Test with one wearable", "External reset button" (the on-board SW0 was replaced by a button on header J10). After the first log (`152018`) the problems below were analyzed from the logs and the code, and the ball firmware was changed the same afternoon; the four later logs (`153744`-`154719`) were recorded with the changed firmware (they contain the new log lines, e.g. 19 `Ready -> Classify`, which the old code could not produce).

Problems found in testing (the first four from the 11/12-11/17 runs, the fifth from `152018`):
1. Ready -> Armed was so late that a quick short-range throw never armed in time.
2. A dropped ball stayed in Ready.
3. The accelerometer sometimes stopped for good (`peak=0`).
4. A wrong arm (wind-up) stayed Armed until the next impact, which could be the launch of the real throw; the ball then went to Disarmed in mid-air and the hit was lost.
5. `152018` (about 21:21:50 local): Armed, the ball hit a player (`STATUS peak=38222 mg`) but no `IMPACT` line and no state change; it stayed Armed about 10 s until the next player picked it up and threw it, and that launch spike was classified as a hit on slot 0 (158 mm).
#### Data
Old firmware (`152018` plus the 11/12 logs): the counts below. Five logs of 11/17: 63 `Ready -> Armed`, 14 `Classify: HIT`, 15 `Classify: miss`, 1 stall message. Changed firmware (the last four logs): 55 `thrown` lines with "free fall began N ms ago", 197 `IMPACT ignored`, 19 `Ready -> Classify`, 13 `throw cancelled -> Ready`, 10 `Armed: no impact ... -> Disarmed`, 1 `Ready: ball lay still ... -> Disarmed`, 1 stall with re-init. No video or labels, so which hits and misses were real is not known.
#### Results
* **Ranging was not the slow part.** One round takes about 20 ms (7 ms response window + 1.5 ms FINAL margin + about 10 ms report window); the `RANGE` lines are 200 ms apart only because of the log throttle. The delay was the conditions: thrower beyond `LEAVE_DISTANCE_MM` (1000 mm) for 2 rounds plus free fall, and `impact_flush()` on entering Armed threw away a hit that came in that window.
* **The missing hit in `152018` was the impact cooldown.** Every threshold crossing, including the in-hand launch spike, started a 1 s cooldown ([impact.c](../ball/src/impact.c)), so a hit less than 1 s after release was dropped. Not a flush and not a range problem.
* **The stalled sensor was "no data", not "0 mg".** In both stalls (`ball_20261112_151758.csv`, `ball_20261112_155249.csv`) `peak` had just read 14 431 / 41 406 mg, then 0 with `accel_errors` still 0-1. The driver returns `-ENODATA` when the data-ready bit is clear and the old code swallowed that silently. The cause (lost configuration or power dip on impact) is a hypothesis; it was not measured.
* With the changed firmware, arming was fast in most throws: of the 55 `thrown` lines 34 read free fall 100 ms old or less (median 49 ms); the others (260 ms up to about 10 s) armed late because free fall was seen long before the thrower walked out of range, which was not investigated.
* The free-fall gate was busy: 197 crossings in about 25 minutes were logged as ignored (launch spikes, bumps in the hand, and probably some real landings; not checked individually).
* The stall that occurred (`154614`, 21:47:04) was recovered at once: the next STATUS line after the re-init reads `peak=1668`. The log line itself said "still no data" because it is written at the moment of the re-init. One recovery is not enough to call the fix proven.
* Wrong arms did clear: 13 `throw cancelled` and 10 Armed timeouts. Only 1 stillness timeout in the changed logs, so the dropped-ball rule was barely exercised.
* Peaks of 30-41 g appear although the range is set to 16 g (also seen on 11/3), so absolute values above about 16 g are not reliable.
* With one pouch the thrower is always the closest pouch, so a hit would be impossible; ball/README.md documents `SELF_HIT_IF_SINGLE_POUCH` for that bench ("Testing with one pouch").
#### Actions
* External button on P0.28 (header J10 pin 15), 3 s hold = Reset (the hardware RESET button reboots the MCU).
* Ready: `ARM_CONFIRM_ROUNDS` 1, `LEAVE_DISTANCE_MM` 700; an impact in Ready goes to Classify (in the one-pouch bench it is ignored, because a drop would count as a hit on the thrower); Ready -> Disarmed after `READY_STILL_TIMEOUT_MS` (5 s) without motion; Disarmed -> Ready needs recent motion.
* Armed: one ranging round every 250 ms, back to Ready if the thrower is within 700 mm twice in a row, Disarmed after 6 s; impacts count only after free fall (150 ms before); a rejected spike starts no cooldown and the cooldown is 300 ms.
* Accelerometer thread: re-init (`lis2dh_init_chip()` plus range and rate) after `ACCEL_STALL_MS` without data; STATUS shows `still=`, `resets=`, `rejected=`; `peak=-1` means no sample.
* All of this was replaced by the v2 FSM (Unheld / Ready / Thrown / Hit) and the classifier on 11/23-11/30: the free-fall gate cannot see flights (see 11/19), and Ready impacts are dropped there (point-blank throws out of scope).

## 11/12/2026
### First ball + pouch runs over Bluetooth (old firmware)
#### Setup
12 logs `ball_20261112_*.csv` (14:32-15:52 local) with `tools/ball_monitor.py`, after "Phase 2 - Full functionality without extra peripherals" (merged 11/12). One pouch.
#### Data
49 `Ready -> Armed`, 24 `Classify: HIT`, 20 `Classify: miss`; `STATUS` every 250 ms (`peak`, from the newer logs also `min` and `still=`).
#### Results
* The accelerometer stalls after hard shocks: `peak=0` and `accel_errors=1` from one line to the next (`ball_20261112_151758.csv`).
* At rest `peak` is about 1000 mg; the README now uses that as the quick "is the sensor alive" check.
* Later (11/23) two lying-still stretches were found in the `STATUS` lines of 11/17 (15:47, 5.9 s) and 11/19 (15:05, 2.8 s) and used for rest noise.
#### Actions
Led to the stall recovery in the ball (re-init after `ACCEL_STALL_MS`; a stall counts as a hit in Thrown) and, later, the logging categories and `log_dropped=` counter (Plan.md Part F). The exact dates of those changes are in the git log, not here.

## 11/5-11/10/2026
### Two-board hit prototype and builds (`examples/hit_ball`, `hit_wearable`)
#### Setup
Prototype: ball impact >= 2.5 g **and** a valid UWB range of 0-1000 mm in the window. Logs `data/hit_*.csv` (11/5, 11/10) plus three validation files (`hit_bench`, `hit_battery`, `hit_v2_rejection`). On 11/5 all examples were also built on macOS ([examples/README.md](../examples/README.md)).
#### Data
Build sizes: jerk 27.7 KB, blinky 20.5 KB, accel poll 33.7 KB, UWB self-test 48.1 KB, accel BLE 119.6 KB, ball 42.2 KB, pouch 42.1 KB (of 512 KB flash, 128 KB RAM).
#### Results
All builds passed. No board was reachable over USB at the time, so runtime checks were pending. The three validation files record **earlier rules** and are not evidence for the current 1 m classifier (examples/hit_common/README.md). `ANTENNA_DELAY` and `RANGE_OFFSET_MM` are not calibrated per board.
#### Actions
Distance calibration against a tape measure is still open.

## 11/3/2026
### Raw accelerometer recordings over Bluetooth (`examples/accel_ble`)
#### Setup
8 recordings `data/accel_20261103_*.csv`, 3-37 s each, raw x/y/z at 400 Hz: hand-held shakes, taps, tosses, bounces and drops. The inferred content (no labels): `134755` lying still 0-5 s, shaken 5-10 s, lying still again; `135847` handled for 24 s with two violent events, then still; `135212`, `135409`, `135646`, `140101`, `140116`, `140513` pick-ups, tosses and bounces.
#### Data
All 8 files; later decimated to 200 Hz and kept as fixtures `raw_*.txt`.
#### Results
* Sampling held 400 Hz with 0 dropped samples in 7 of 8; one capture lost 1132 samples (about 292 Hz) and has a 1.7 s hole (`135646`), most likely a weak Bluetooth link.
* Each axis saturates at about +-23 906 mg at the +-16 g setting (values read ~1.5x too high; cause not investigated). Impacts up to 41 g.
* Lying still: |a| 880-990 mg, noise 16-48 mg standard deviation, differing between recordings (surface, board). This is the at-rest check the example README said was missing.
* A hand shaking the ball: MASD (sample-to-sample roughness) p10 118 mg, against 14-54 mg for everything smooth (rest, flights, free fall). That single feature became the Held / Spinning separator.
#### Actions
Foundation of the classifier thresholds. The weakness it left: a hand and a drift flight overlap in trend, so only duration separates them (the root of the 11/30 walking failure).

## Open from all of the above
* The Hit re-arm under fast spin (first seen on 11/19 in `150548` BURST #3-#4, again on 11/30 in `140030`) and the unlogged reset cause (11/30) are known and unfixed. Reboots on hard impacts were seen four times: twice on 11/19 (`150326`, 24 g and 33 g) and twice on 11/30.
* Logging everything at once overflows the Bluetooth queue: on 11/19 a busy stretch of `150548` lost State, IMPACT and BURST lines with nothing counting them, so counts from such logs are lower bounds.
* The `BURST` window length is about 0.7 s before and 0.25 s after the crossing (6.5-6.8 ms per sample, about 147 Hz), not the 100 ms (here, until 11/19) or 0.5 s stated elsewhere.
* No labeled throw data existed until 11/30, and most of what exists is still unlabeled. Label each capture (what was done and when) when it is taken.
* Not yet measured on hardware: LED legibility from inside the assembled ball and outdoors (Plan.md E5), the short-throw detection window with `LOG_RANGE` on (Risk 6), Bluetooth log throughput with every flag on (F1), distance calibration, the catch case.
* Thresholds depend on the board and the surface (rest noise sd 16-48 mg): repeat captures on both boards.
