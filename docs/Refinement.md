# Testing and Refinement Log
Newest first. Entries before 12/2/2026 were reconstructed from the project's `.md` files, the git history and the logs in `data/`; none of them was written down at the time, so the **Setup** lines say what the files show, not what was planned, and nothing was labeled (see [Accelerometer.md](Accelerometer.md)). Where a number comes from a document it is named.

## 12/7/2026

### Outdoor Tests (in the field; four logged runs and one without data)
#### Setup
Outside in the field. Four logged runs plus a fifth without data (below). The players threw and hitting each other, no script: we played until something was not detected. 4 pouches in runs 1, 2 and 4, 3 in run 3. Times are local (the files name them in local time).

| Run | File | Pouches | Throws (Ready -> Thrown) | Hits | Misses (no pouch within 900 mm) |
|-----|------|---------|--------------------------|------|----------------------------------|
| 1 | `ball_20261207_183735.csv` (18:37, 17 s, started mid-game) | 4 | 3 | 3 | 0 |
| 2 | `ball_20261207_184206.csv` (18:42, 50 s) | 4 | 6 | 5 | 1 |
| 3 | `ball_20261207_184532.csv` (18:45-18:50) | 3 | 15 | 4 | 10 |
| 4 | `ball_20261207_190415.csv` (19:04-19:09) | 4 | 16 | 4 | 12 |

(Counts are `State: Ready -> Thrown` and `Classify:` lines. Runs 3 and 4 also have `Thrown -> Unheld` and `Ready -> Unheld` transitions: 10 and 12 throws that were not hits.)

#### What changed between the runs
* **Before run 2:** Roll Call is shorter: `ROLLCALL_TIMEOUT_MS` 15 s -> 5 s ([settings.h](../shared/settings.h)). Runs 2-4 each left Roll Call by timeout within a few seconds of the pouches joining.
* **After hit -> Ready (before run 4):** after a Hit the pouch that was hit becomes the thrower at once and the ball goes to Ready, not `Disarm()` ([FSMs.md](FSMs.md#disarm-function)). Runs 1-3 show `Hit -> Unheld` (old behavior); run 4 shows `Hit -> Ready` after all 4 hits, with `After hit: slot N (k lives left) is the thrower -> Ready` in the log.
* `GRAB_EXCLUDE_MS` 3000 -> 750 (the pouch hit in the last this long cannot grab the ball). **The files do not show which run this was for:** it is not logged; the setting is in the working tree, not in a commit.
* **Run 4 ran the Game Over code** (one pouch left with lives -> that pouch blinks 3/2 lives for 10 s -> Reset by itself; [FSMs.md](FSMs.md#game-over)), but the ball **rebooted unexpectedly** before the game reached its end, so run 4 contains no game over.
* **Run 5 (no data collected):** another game with the same firmware, played to the end to check Game Over.

#### Results
* Hits were detected in all four logged runs, `log_dropped=0` in all of them. The reboot in run 4 is not visible in the STATUS fields (`boot=NONE`, `resets=0` throughout, as on 12/2).
* **Game Over worked (run 5, observed, not logged):** the winner's pouch flashed white, then steady green, then white again, and so on for the 10 s, after which the ball reset by itself.
* The "play until it fails" runs did not leave a failure in the logs that I could find from the state lines alone; what the players saw is not written down here. If a miss was seen, note the run and the time.
* After-hit -> Ready (run 4): all 4 hits went straight to Ready with the hit pouch as the thrower; the log shows no double hit on the same pouch.

#### Actions
* The unexpected reboot in run 4 is open (like 11/19, 11/30 and 12/2).
* Log a Game Over run, so the transition and the automatic Reset are in a file.
* Label what was seen during each run next time (Open list below).

## 12/2/2026

### Outside Test 1
#### Setup
Outside in small field. Laptop sitting near the center of the field, next to a building. Ball set on the ground and then played dodgeball like normal. Reset using power switch because didn't want to lose button since not attached.
#### Results
Worked!!!!

Even registered a very light hit when it barely brushed Player 1's shirt.

Succesfully didn't count when the ball hit the ground by a player.

Also succesfully ignored point blank shots.

There was one point in which it rebooted for no reason (all had 3 lives before and after), but that was the only problem. All the other reboots were intentional, after one player had lost some lives.

#### Data
Files: `data/ball_20261202_172453.csv` (up 2 s to 204.5 s) and `data/ball_20261202_172906.csv` (up 8 s to 116.5 s, then the unexplained reboot, then 15 s more). The file boundaries and the start of the first file are the intentional power-switch resets; slot 0 had lost all its lives before each. Player 1 = slot 0 (in the second file the slots were assigned the other way round after the power cycle: slot 0 = uid `0xc87da704`).
* **File 1:** 13 throws, 5 hits and 8 `Classify: no pouch within 900 mm -> miss`. Hits: #1-#3 on slot 1 (229, 385, 319 mm; 21.4, 25.6, 18.7 g), a Reset hold at 100 s, then #4 on slot 0 (254 mm, **3.5 g, the light brush**) and #5 on slot 0 (423 mm, 7.4 g). Slot 0 lost its last life in a 4.4 s stretch of the log that never reached the PC (see below).
* **File 2:** 7 throws, all `no pouch within 900 mm -> miss`, with impact strengths of 5.7 to 36 g (the ball landing on the ground, as noted by the players) and no life lost.
* File 1 also has 10 impacts of 2.5 g or more while the level was HELD or REST, none of which became a Hit or a state change.
* Pickups: 12 in file 1, 7 of them grabs while bouncing (e.g. 219 and 273 mm).
* **Lost log stretch (file 1):** between up=185 043 and 189 395 no line reached the PC, although `log_dropped` stayed 49; a throw and a hit (#6) happened in it. The ball's uptime is continuous, so the Bluetooth link dropped and came back; `log_dropped` does not count it.
* `log_dropped` in file 1 rose 0 -> 17 (127 s) -> 18 -> 49 (171 s) -> 50 (189 s): the Bluetooth queue overflows late in a run with RANGE + FEAT + STATUS + RAW on.

#### The unexplained reboot (file 2, host 23:30:58)
* Both pouches had 3 lives before and after, as the players said; the uptime goes 116 549 -> 1 991 ms.
* Sequence: Ready, thrower slot 0 at 0.9-1.1 m, a Spinning ball; 116 269 Ready -> Thrown (slot 0 at 6.8 m, slot 1 at 1.0 m); in Thrown a **30.5 g peak** and a **sustained 10-20 g mean for about 0.4 s** (`FEAT` mean 19 712, 10 920, 10 479, 9 990 mg: the ball was hitting or being struck hard, not flying freely); at up=116 530 the level changed Spinning -> HELD; the last line before the reboot is 20 ms later. No Classify yet.
* **`boot=NONE` and `resets=0` after it** (also after the intentional power cycles).

#### Results
* The outside game worked as the players describe: a light hit registered (3.5 g), ground impacts after a throw never cost a life (15 of the 20 throws were misses), point-blank impacts were ignored.
* The reboot flag is **none**. On the nRF52 a power-on reset or a supply interruption leaves `RESETREAS` empty, whereas a watchdog, a software reset (Zephyr's fatal-error handler calls `sys_reboot`), a CPU lockup and the reset pin set their own flags. The reboot came within 0.1 s of a strong, long impact (30 g peak), like the earlier reboots on hard impacts (11/19, 11/30). Together this points to **a momentary loss of power from the shock** (battery contact or connector) rather than a firmware reset. Not proven: it is also what a flag cleared before `main()` would look like, and the intentional power cycles show `NONE` too, so the flag cannot tell the two apart.

#### Actions
* **Bench check of the reset logging:** press the DWM3001CDK reset button once (expect `boot=PIN`), and pull and re-plug power (expect `NONE`). If the button also reads `NONE`, something clears the flag before `main()`.
* **Look at the power path:** how the ball is powered (battery, its connector, any loose or soldered lead) and whether it holds through a drop or a hard hit; a drop test on the bench with the log running. Log the supply voltage in STATUS if the board can read it (VDD via the SAADC), so a sag shows before a reboot.
* Log Bluetooth connect and disconnect with the uptime on the ball, and thin the logging (RANGE on every round) if drops recur.

### Player Test 7
#### Shorthand
IT ALL WORKED!!!
Mid dist.
2 hit 1
Registered
1 hit 2
Registered
Short dist.
2 hit 1
Registered
1 hit 2
Registered 
Long dist.
2 hit 1
Registered

#### Setup
New firmware with the Player Test 5 changes (spin-independent Hit event, silent-pouch Classify, grab while bouncing, `THROW_RANGE_MM` 1.5 m, reset cause at boot). Data: `data/ball_20261202_171933.csv` (78 s, from the last Ready before the first throw to the last hit; the ball was already in the game, hits #6-#10 continue the earlier counts). Player 1 = slot 0, Player 2 = slot 1.

#### Data
| # | Shorthand | Range before the throw | Thrown -> Classify | Hit mg | Outcome |
|---|---|---|---|---|---|
| 1 | Mid: 2 hit 1, registered | slot 0 at 3.0-5.5 m | 360 ms | 23 195 | HIT slot 0, 274 mm (hit #6) |
| 2 | Mid: 1 hit 2, registered | slot 1 at 3.2-5.2 m | 453 ms | 24 771 | HIT slot 1, 15 mm (hit #7) |
| 3 | Short: 2 hit 1, registered | slot 0 at 2.4-3.1 m | 216 ms | 10 032 | HIT slot 0, 231 mm (hit #8) |
| 4 | Short: 1 hit 2, registered | slot 1 at 0.75-2.6 m | 203 ms | 14 699 | HIT slot 1, 314 mm (hit #9) |
| - | **not in the shorthand** | both pouches 0.3-2.9 m | 90 ms | 6 600 | `Classify: no pouch within 900 mm -> miss`, Unheld, no life lost |
| 5 | Long: 2 hit 1, registered | slot 0 at 6.6-7.2 m (about 22 ft) | 589 ms | 3 602 | HIT slot 0, 630 mm (hit #10, slot 0 now at 0 lives) |

#### Results
* **All five throws in the shorthand registered, in the right order and on the right player** (slot 0, 1, 0, 1, 0). Test 5 registered 5 of 9 and Test 6 every throw; this is the first run with a long, a short and a hit-from-far throw in one file, all correct.
* The short throws (2.4 m) that were not even entered into Thrown in Test 5 now reach Thrown (216 and 203 ms of flight inside Thrown) and register. This is the effect of `THROW_RANGE_MM` 1.5 m.
* Hit strength varied a lot (3.6 g to 24.8 g). The weakest, the long throw (#10), still registered (3.6 g is above `IMPACT_MG` 2.5 g and well above `IMPACT_RISE_MG`).
* **Grab while bouncing worked 3 times** (`Pickup by slot N (88 / 91 / 158 mm, the ball still reads Spinning: grabbed while bouncing)`); the other two pickups were the normal ones (978 and 708 mm, level Held). No false grab: after each Hit the ball went Hit -> Unheld and the 3 s exclusion kept the pouch that was just hit from grabbing it back (the hit pouch's own ranging at 15-314 mm was ignored).
* The one extra throw (up=161500): player 1 picked the ball up at 978 mm (just inside the 1 m pick-up range), the ball became Spinning and went beyond 1.5 m within 50 ms, then landed with both pouches at 1.6-2.3 m. That is a legitimate miss by the rules (nobody within 900 mm), not a detection failure; it just was not written down. Presumably a throw that missed or a toss: check with the players.
* `Ready` ignored three impacts (2.5-2.7 g at Rest, up=176177 / 187510 / 194566) while player 2 stood in Ready for 30 s; none turned into a Hit or a state change.
* `resets=0`, `boot=NONE`, `log_dropped=0`, `accel_errors=0` in all 304 STATUS lines: no reboot, no stall, no lost log lines. `boot=NONE` means the hardware reported no reset flag at start (power-on or a flash); the cause still has to be seen after a real reboot.

#### Actions
* The Test 5 actions are confirmed on the board except the reboot reproduction (no reboot happened here).
* Ask the players what the throw at up=161500 was and add it to the shorthand.
* The weakest hit was 3.6 g: keep watching soft hits (a ball rolling into a wearable, a throw on a pouch under clothing); lowering `IMPACT_MG` / `IMPACT_RISE_MG` is the lever if one fails.
* `THROW_RANGE_MM` 1.5 m worked for 2.4 m throws; the shortest throw (about 1.5-2 m) and a pick-up exactly at 1 m (978 mm here) are the cases still untested.

### Player Test 6
#### Shorthand notes
Same as Test 5 except every throw registered correctly, even on wearable and through Player 2's back on the first long through. Only 5 throws since ran out of lives.


### Player Test 5
#### Shorthand notes
Med. dist (measure dist. with ranges right before throw)
1 hit 2
Registered
2 hit 1 directly on the wearable
Didn't register - logged
Moved closer (measure dist. with ranges)
1 hit 2
Regsitered
2 hit 1
Didn't register - logged
Stood much fartehr apart (measure dist. with ranges)
1 hit 2
Didn't register - logged
2 hit 1
Registered
1 hit 2
Didn't register - logged
2 hit 1
Registered
1 hit 2
Registered - now out of lives so stopped test

#### Notes
Player 1 = pouch slot 0, Player 2 = slot 1 (the order of the 5 registered hits, #5-#9, matches the shorthand only with this mapping). Distances are what the ball measured: the **other** pouch's range while the ball was still within 0.7 m of the thrower, in the 2 s before the throw (min-median-max over 9-12 ranging rounds), which is the separation of the two players. The ball ranges every ~200 ms in the log.

| # | Shorthand | Distance before the throw | Thrown -> Classify | Outcome |
|---|---|---|---|---|
| 1 | Medium: 1 hit 2, registered | 4.7-5.0-5.7 m (about 16 ft) | 432 ms | HIT slot 1, 160 mm (hit #5) |
| 2 | 2 hit 1 **directly on the wearable**, not registered, logged (`RAW #2`) | 3.7-4.5-5.0 m | 413 ms | `Classify: no pouch within 900 mm -> miss` |
| 3 | Moved closer: 1 hit 2, registered (`RAW #3`) | 2.4-2.6-3.2 m (about 8.5 ft) | **83 ms** | HIT slot 1, 49 mm (hit #6) |
| 4 | 2 hit 1, not registered, logged (`RAW #3`) | 2.1-2.3-2.7 m | **no Thrown at all** | nothing in the log: the ball stayed Unheld |
| 5 | Much farther apart: 1 hit 2, not registered, logged (`RAW #4`) | 5.9-6.0-6.2 m (about 20 ft) | 1 231 ms | `no pouch within 900 mm -> miss` |
| 6 | 2 hit 1, registered | 5.9-6.2-6.3 m | 556 ms | HIT slot 0, 230 mm (hit #7) |
| 7 | 1 hit 2, not registered, logged (`RAW #5`) | 5.8-6.0-6.5 m | 292 ms | `no pouch within 900 mm -> miss` |
| 8 | 2 hit 1, registered | 5.6-5.8-6.1 m | 461 ms | HIT slot 0, 436 mm (hit #8) |
| 9 | 1 hit 2, registered, out of lives | 5.1-5.7-6.2 m | 464 ms | HIT slot 1, 90 mm (hit #9, lives 0): test stopped |

The hits are in the log order of the Thrown lines; throw 4 is the one that is not there (matched through the thrower slots, the `RAW` windows and the pick-ups: after hit #6 the next `Pickup` is by slot 0 at 232 s, with the ball at 16 mm from slot 0, i.e. the ball was thrown by player 2 and fetched by player 1 without the ball ever being Ready). "Medium" is about the 4.5 m of the earlier tests, "closer" is 2.3-2.6 m, "much farther" is 5.7-6.2 m: only about 1.5 m farther than medium (the shorthand's "much" is ~20 ft against ~15).
#### Data
`data/ball_20261202_164221.csv` (22:42-22:45 UTC, 4 670 lines, ball uptime 162-323 s, **no reboot**): hits #5-#9 and four `RAW` captures (`#2`-`#5`; `#1` of this boot is not in the file). Hits #1-#4 were Player Test 4 (no script). Same firmware as Test 3 (Ready rule fixed), two pouches, every `LOG_*` flag on. `resets=0`, `accel_errors=0`, `log_dropped=0` in 618 `STATUS` lines. Every miss is inside one of the four captures. A second file, `ball_20261202_162958.csv` (the reboot troubleshooting after Test 3), has **one more reboot**: after 172 s of uptime, in Ready, the ball lying at `REST` for 25 s with |a| 0.8-1.3 g, no impact, no dump, and the pouches rejoining 2 s later (see Actions).
#### Results
**5 of 9 throws registered (hits 49-436 mm from the pouch); the 4 that did not have 3 different causes, and two of them are two faces of the same fast-spin problem.**
* **Miss 1 (throw 2), a hit directly on the wearable: Classify found nobody.** Slot 0 answered 829 mm at +271 ms, did not answer at +404 ms (the ball was on it) and read 73 mm at +614 ms after the bounce; the `ACCEL hit` of 16.4 g came at +369 ms and `Classify` (3 rounds merged) heard slot 1 only, at 4.7 m. This is the Table Test 1 failure ("never detected hits when the ball hit the wearable itself"): ranging fails when ball and pouch nearly touch (`TOO_CLOSE_MM` 300). It was never fixed; Table Test 2 avoided it by turning the chairs. The Ready logic knows the trick (a thrower that goes silent after a close reading is "0 mm") but `bl_classify` does not.
* **Miss 2 (throw 4), the ball never became Ready after hit #6:** from the hit (204.0 s) the level stayed `SPINNING` for **10.7 s** (204.1-214.7 s: bounces at 204.4, 206.9, 208.8-209.7 (29 g), each restarting the 3 s landing window) and never `HELD`. Slot 1 had the ball within 12-290 mm from 207.0 to 208.0 s (picked it up) and threw it at about 208.4 s (slot 0 906 mm -> 134 mm at 208.9 s, ball 2.1-2.7 m from the thrower), so the throw was in Unheld and its impact (29 g) was ignored. Same cause as in Player Test 1 (first cause): a pick-up of a ball that is still bouncing is read as flight, and Unheld -> Ready needs `HELD`. The throw was also only 2.3 m: with the 2 m `THROW_RANGE_MM` Thrown would have started within the last 0.3 m (throw 3 shows how thin that is).
* **Miss 3 (throw 5), real impacts were not reported: the Hit event did not re-arm (open since 11/19).** After `Thrown` the `STATUS` lines show the ball spinning at **|a| 2.1-2.6 g all flight** (min 2113, 2544, 2570 mg) and two shocks of 38.0 g and 37.5 g in the 250 ms windows ending at 235.22 s and 235.48 s (the ball was 567 mm from slot 1 at +523 ms), but no `ACCEL hit` line for either: a crossing needs |a| to fall below 1875 mg (3/4 of `IMPACT_MG`) first, and |a| never did. The first reported crossing is 9.4 g at +1 173 ms (min had fallen to 344 mg), with the ball 1.1-1.3 m from slot 1: `Classify` -> miss. The registered throws (3, 6, 8, 9) show what a normal flight looks like: min |a| 0.8-1.6 g.
* **Miss 4 (throw 7), a false Hit from the spin level:** the same fast spin (min |a| 1.8-2.3 g) lets noise touch the 2.5 g threshold: a crossing of **2 525 mg** at +241 ms, with the ball 1.9 m from slot 1, was taken as the impact; `Classify` at +292 ms found nobody within 900 mm and the state went to Unheld. The ball then reached slot 1 (211 mm at +497 ms) and its real impacts (20.3 g at 273.85 s, 10.9 g at 274.18 s) came after Thrown had ended. The second half of the same problem as miss 3: with a spinning ball the fixed 2.5 g / 1.875 g levels are wrong in both directions.
* **Fast spin is a person effect, not a distance effect:** the two spin throws (5 and 7) were both player 1's and both from about 6 m, but player 1's other far throw (9) read 0.8-1.6 g and hit, and player 2's far throws (6 and 8) read 0.9-1.4 g. So it depends on how the ball is thrown, not on the distance; the fix has to be in the classifier.
* **The Thrown window was 83 ms in throw 3** (2.6 m): Thrown entered when the thrower passed 2 m, the ball was already 1.2 m from the target. It worked; a slightly shorter throw would not have entered Thrown before the impact (and would have been an ignored impact in Ready). The medium and far throws had 290-1 230 ms.
* **No reboot in this log (161 s, 9 throws, impacts to 38 g)**, but one in the troubleshooting log of Test 3's aftermath **at rest in Ready** (nothing was happening): a third circumstance after "at an impact" (11/19, 11/30, Test 3) and "during a raw dump" (11/30, Test 3). The reset cause is still not logged.
* **Raw captures worked:** all four contain their throw(s): `RAW #2` throws 1-2, `#3` throws 3-4, `#4` throw 5, `#5` throw 7; each was pressed within about 10 s of the throw. Whether the LED sweep was in this build is not in the log.
#### Actions
* **Make the Hit event independent of spin (misses 3 and 4):** the 11/19 proposal is still the right one and now has two failing cases: detect an impact as a **jump between consecutive samples** (impacts 3.2-31 g, ramps and spin 0.16-0.84 g on the 11/19 windows) or as a rise above a *local baseline* (for instance the mean |a| of the last 100 ms) instead of an absolute 2.5 g / 1.875 g. Test it on the five spin throws of this log: `RAW #4` (throw 5, expect two events at about 235.0 and 235.4 s, none at 235.85) and `RAW #5` (throw 7, no event at +241 ms, then the real impact at +0.5 s), and on the 12/2 throws that worked.
* **Classify when nobody answers (miss 1):** treat a pouch that read within 900 mm (or was closing fast, 829 mm 130 ms earlier) in the last few hundred ms and now does not answer as "very close" (like the thrower in Ready), or re-range a few times after a silent Classify; check against the 8%-of-rounds loss in the old logs. Needs a throw into the wearable itself to confirm what the pouch answers at 0-300 mm.
* **Pick-up of a bouncing ball (miss 2):** let Unheld -> Ready also fire on a pouch within about 0.3 m for 2 rounds while the level is `SPINNING` / `HELD` after a landing (the ball is in a hand, not flying), or end the 3 s landing window when the range to a pouch shows a hand-over; replay the 204-215 s stretch of `164221` through the classifier to see which rule kept `SPINNING`.
* **Short throws:** with `THROW_RANGE_MM` 2 m and the players 2.3-2.6 m apart only the last 0.3-0.6 m of a throw is in Thrown (83 ms). Decide the minimum player distance of the game and set `THROW_RANGE_MM` from it, or make Thrown enter earlier (spin plus the ball leaving the thrower, not only 2 m).
* **Reboots:** log the reset cause at boot (still open, now four reboots and three circumstances: at an impact, during a raw dump, at rest in Ready).
* Re-test after the Hit-event change with the same four situations: player 1's fast throws, a hit on the wearable, a throw just after a bounce, and a 2.5 m throw.


**Status (implemented in firmware and host tests, not yet flashed or run on the board):**
* Hit event: a Hit is now reported on a baseline-relative rise (`IMPACT_RISE_MG`), re-armed when the signal drops back toward the baseline, so a fast spin no longer blocks or fakes it (fixtures `cap_spin_hit`, `cap_spin_noise`).
* Classify with a silent pouch: a pouch that read within `CLASSIFY_SILENT_NEAR_MM` in the last `CLASSIFY_SILENT_AGE_MS` and then goes silent is counted at `TOO_CLOSE_MM`.
* Pick-up of a bouncing ball: a pouch within `GRAB_DISTANCE_MM` for `GRAB_CONFIRM_ROUNDS` rounds while the level is Spinning moves Unheld to Ready (fixture `cap_bounce_pickup`). Residual risk: a ball that lands calm within 30 cm of a pouch while the level still reads Spinning.
* `THROW_RANGE_MM` is now 1.5 x `PICKUP_DISTANCE_MM` (1.5 m). This is a judgment call: tune it once the minimum player distance is decided.
* The reset cause is printed at boot (`Reset cause: ...`) and in STATUS as `boot=`.
* Still open: the re-test on the board and a bench reproduction of the reboots.


### Player Test 4
Not running script on computer. Worked for 5 throws in a row from medium, short, and even one long distance throw.

Data collected since Test 3 was just to troubleshoot rebooting.

### Player Test 3
#### Setup
Same as Player Test 1 and 2, but new ball firmware after Player Test 2.
#### Notes
Order of Events:
* Standing same distance apart as earlier tests (X meters)
* Player 1 threw at Player 2
* Hit but didn't register
* Ball rebooted, so couldn't log data
* Player 1 threw at Player 2
* Hit and registered
* Logged Data (Raw #1)
* Player 2 threw at Player 1
* Hit and registered
* Couldn't Log Data until too late (Raw #2)
* Ball rebooted while trying to press button, stopping data log
#### Data
`data/ball_20261202_162522.csv` (22:25-22:28 UTC, 3 801 lines): **three boots in one file** (uptime restarts at about 22:25:24, 22:26:06.6 and 22:28:02.7), so two reboots, both lost part of the log. Two pouches, every `LOG_*` flag on. Per boot: Roll Call each time (the pouches rejoined 4-5 s after the boot, lives back to 3, slots reassigned: uid `c87da704` was slot 1, then 1, then 0; a short press ended Roll Call twice, the third time it timed out after 15 s).

| Boot | Throw | Thrown at | Thrown -> Hit | Result |
|---|---|---|---|---|
| 1 | 1 (slot 1 -> slot 0) | 45.6 s, spinning 846 ms (thrower 1.6 m, then 2.1 m, at the ranging round) | no Hit line | **ball rebooted about 0.5 s after entering Thrown**, about when the impact was due |
| 2 | 2 (slot 1 -> slot 0) | 51.4 s (424 ms) | 346 ms, 6.6 g | HIT slot 0, 160 mm, lives left 2 |
| 2 | 3 (slot 0 -> slot 1) | 82.9 s (25 ms) | 300 ms, 7.8 g | HIT slot 1, 45 mm, lives left 2 |

Raw captures: `RAW #1` (boot 2, window 49.0-62.3 s, all 250 lines): holds throw 2 (release about 51.2 s, impact 51.7 s) and the bounces after it. `RAW #2` (window 97.2-110.0 s): **no throw** (throw 3 was 28 s before the press) and the dump was **cut by a reboot after 81 of its 250 lines**, about 4.5 s into the dump. Health otherwise: `resets=0`, `accel_errors=0`, `log_dropped=0` in all 674 `STATUS` lines, every `RANGE` valid.
#### Results
* **2 of 2 throws that were not interrupted were hits and registered** (45 and 160 mm). The third throw is not a classification miss: the ball restarted before the impact.
* **The Ready fix worked on the ball:** in boot 3 the ball stayed Ready from 87.6 s to past 115 s (27 s), with the level `REST` for the last 12.7 s and both pouches within 0.4 m (the same case that lost throw 4 in Player Test 2, where the 5 s `READY_NOT_HELD_MS` ended Ready mid-wind-up; with the old rule this stretch would have ended at about 107 s). In boot 2 it stayed Ready for 29.6 s (21.8 s to 51.4 s) including a 5.3 s `REST` stretch and a hand-over (`possession changes, thrower slot 0 -> 1`). This also tells us the flashed firmware had the change; whether it had the LED sweep is not in the log.
* **Reboot 1 came with a throw, not with a button press.** The last line before it is `Ready -> Thrown` at up 45.598 s; the next boot starts about 0.5 s later (host times are batched, so the gap is about +-0.3 s), when the impact was due (Thrown -> Hit was 0.30-0.35 s in the other two throws). No `ACCEL hit` and no `Classify` line were written. Earlier reboots at a hard impact: 11/19 (24 g and 33 g) and 11/30 (12 g). Against that, Player Test 2 had 31 g and 19 g impacts without one, so the size of the impact is not the whole story. The cause is **not in the log**.
* **Reboot 3 was not an impact.** It happened in boot 3 during the `RAW #2` dump with the ball lying at `REST` (|a| 0.9-1.2 g, no `ACCEL hit` since 95 s), 0.2-0.4 m from both pouches, state Ready (ranging on every pass). It looks like the two 11/30 reboots around raw captures (`143928`, `145048`): reboots now have two circumstances, an impact in flight and a raw dump. `RAW #1` ran through without trouble (partly in Unheld, partly in Ready), so a dump in Ready is not enough by itself. Candidates not tested: a stack or memory problem when the dump and ranging run together, a brownout from the radio / console current (no watchdog is configured: `prj.conf` has none), the hardware fault noted on 11/30. The firmware still does **not log the reset cause** (`CONFIG_HWINFO=y` is only used for the device id).
* **Margin from Thrown to Hit was thin again:** 346 and 300 ms. In throw 3 `Thrown` fired 25 ms after the level turned `SPINNING` and about 100 ms after the release: the thrower was at 1.06 m at 82.756 s and beyond 2 m at the next round, about 8 m/s. It worked, but a throw a little shorter or slower would have hit before `Thrown`.
* **Raw capture:** the one that mattered (`RAW #1`) is complete and has a throw in it; `RAW #2` was pressed 28 s after the throw (the notes say "too late") and then cut by the reboot.
* **A reboot costs the game:** lives go back to 3, slots are reassigned, the pouches need 4-5 s to rejoin and a Roll Call has to be closed by hand or by its timeout. Fine for a test, not for play.
#### Actions
* **Log the reset cause** at boot (`hwinfo_get_reset_cause()`, print it as the first log line and as a field of `STATUS` until the next boot) so the next reboot says whether it was a watchdog, a brownout (power), a hard fault or the reset pin. This is the open item from 11/19 and 11/30 and now has two circumstances.
* If it is a fault or stack problem: check stack use of the main thread and the sampling thread with the raw dump running in Ready; if it is power: check the supply while a dump and ranging run together and at an impact.
* Reproduce on the bench: start a raw dump with the ball in Ready (ranging on every pass) and let it run through, repeat 10 times; then repeat with a drop or a bang at the hand; see which one reboots.
* Keep pressing the capture button within about 10 s of the throw; the sweep on the LEDs (if the build has it) says the press worked.
* Re-run the same test after the reset cause is logged, with more throws (still only 3 throws in this test, 2 of them completed).


### Player Test 2
#### Setup
Same as Player Test 1
#### Notes
Order of Events:
* Player 2 threw at Player 1
* Registered Hit
* Logged Data (RAW #2)
* Player 1 threw at Player 2
* Registered Hit
* Logged Data (RAW #3)
* Player 2 threw at Player 1
* Registered Hit
* Didn't log data (see earlier Raw data)
* Player 1 threw at Player 2
* DID NOT REGISTER HIT
* Logged Data (RAW #4), but took a few seconds to get button to work
#### Data
`data/ball_20261202_155233.csv` (21:52-21:56 UTC, ball uptime 0-263 s, 5 375 lines), a fresh ball boot with a full Roll Call (pouch slot 0 joined at 3.7 s, slot 1 at 42 s after a 3 s button hold made a Reset, 2 pouches from 21:53:36). Same firmware and flags as the earlier tests. Health: 809 `STATUS` lines, `resets=0`, `accel_errors=0`, `log_dropped=0`; every `RANGE` line valid (1 408).

| # | Thrower -> target | Ready for | `HELD` ended | Thrown | Thrown -> Hit | Hit peak | Result |
|---|---|---|---|---|---|---|---|
| 1 | slot 1 -> slot 0 | 3.0 s | 97.9 s | 100.8 s (spinning 2 888 ms) | 309 ms | 13.0 g | HIT slot 0, 141 mm |
| 2 | slot 0 -> slot 1 | 8.4 s | 134.8 s | 136.7 s (1 847 ms) | 412 ms | 30.9 g | HIT slot 1, 34 mm |
| 3 | slot 1 -> slot 0 | 1.1 s | 168.4 s | 169.4 s (933 ms) | 312 ms | 18.9 g | HIT slot 0, 152 mm |
| 4 | slot 0 -> slot 1 | 5.6 s, then **Unheld** | 176.1 s | **never** | none | 24.4 g at 182.29 s | not seen |

Raw captures: `RAW #1` (a button press with nothing happening, then the 3 s hold that reset the ball), `#2` (window 97.3-111 s, holds throw 1), `#3` (131-144.6 s, holds throw 2 and not throw 3), `#4` (182.1-195.9 s, holds the impact of throw 4 and its aftermath but starts about 0.3 s after the release). Throw 3 was not captured (as in your notes).
#### Results
* **3 of 4 throws at a player were hits and registered, each on the right player (34-152 mm).** The setup was the Player Test 1 one: waist-level wearables, about 4-5 m apart (the target's pouch read 3.8-4.4 m from the ball just before each release). The classifier's SPINNING / HELD handling on hand pick-ups worked this time: all 7 pick-ups (162, 445, 309, 78, 11, 771 and 63 mm) reached Ready, and none of the four throws started from a drop or a floor impact (the Player Test 1 failures). The Player Test 1 hit-radius problem did not appear either: the three impacts that were classified had the pouch 34-152 mm from the ball.
* **Throw 4 was not seen because the ball left Ready 0.65 s before the throw, so the impact happened in Unheld, where impacts are ignored.** The line at 181.147 s reads "Ready: the ball was not Held for 5000 ms (put down or dropped) -> Unheld". What the log shows around it:
  * Pick-up by slot 0 at 175.6 s (771 mm), then `HELD -> SPINNING` at 176.13 s after only 0.7 s, and the player **kept the ball at hand for 5.6 s**: slot 0's ranges stay 5-570 mm from 176.2 to 180.8 s. The level went `SPINNING` (3.4 s, `mean` 0.8-1.0 g, `CALM` / `MIXED` shapes with a few 0.2-0.4 g dips, i.e. a ball being moved around in the hand) then `REST` (1.2 s: the ball held still), then `SPINNING` again at 180.8 s when the wind-up started (1.4-1.7 g plateau).
  * The rule that fired (not-Held timeout) counts 5 s from the last `HELD`: 176.131 + 5.0 s = 181.147 s, to the millisecond (the two earlier timeouts of this log and the 154530 ones, at 28.758 s after `HELD -> REST` at 23.74 s, match the same arithmetic). `SPINNING` and `REST` both count as "not Held", so a ball the thrower is holding for 5 s without a calm-but-moving `HELD` stretch is treated as put down.
  * The release came **0.65 s after the timeout**: STATUS peak 12.7 g at about 181.9 s, the ball at 620-906 mm from the thrower until 181.8 s, 2 333 mm at 182.0 s; the ball reached slot 1 (673 mm at 182.21 s, 378 mm at 182.42 s) and the 24.4 g impact is at 182.293 s, about 0.5 m from slot 1, well inside `HIT_DISTANCE_MM` (900 mm). In the other three throws the last `HELD` ended 0.9-2.9 s before Thrown (1.8 s in the longest), always inside the 5 s.
  * So with the timeout out of the way it would have been a hit, but only just: the thrower first passed 2 m at the ranging round at 182.0 s and the impact is 0.29 s after the release peak; throws 1-3 had 0.31-0.41 s from Thrown to Hit. About 0.1-0.3 s remained for `Ready -> Thrown`, and the `Thrown: Hit` event needs the state to be entered before the crossing.
* **Why 1-3 worked and 4 did not, in one line:** the earlier throws were picked up and thrown within 1-3 s (the 8.4 s one had `HELD` come back at 132 s and 134.8 s), the fourth one was held for almost 6 s, so `READY_NOT_HELD_MS` (5 s, meant for a ball put down or dropped) expired during the wind-up. `ball_logic.h` says Thrown wins when both apply, but the throw was not yet visible (the thrower was still within 2 m).
* **The timeout is right for a ball put down and wrong for a slow thrower.** The other `Ready -> Unheld` timeouts in this log (28.8 s, 151.4 s and 200.3 s, after put-downs, as intended) read the same as this one in the log; the classifier cannot tell a ball held for seconds from a ball lying still when the held ball reads `SPINNING` or `REST`.
* **Button:** the `RAW #1` press came with nothing to record and then a 3 s hold on purpose or by accident (`Button: hold` at 21:53:18 -> `Reset` -> Roll Call -> `Roll Call timeout` after 15 s), which cost about 20 s (Roll Call again). The raw presses for throws 1, 2 and 4 landed 10-14 s after the throw (`#4`: the begin line is 13.7 s after it, and the capture window starts about 0.2 s after the release peak, so the release is not in it; the impact is). Press within about 10 s to keep the release.
#### Actions
* **Fix the Ready timeout (done 12/2, not yet flashed or run on the board):** `Ready -> Unheld` for "not Held" now needs the **thrower beyond `PICKUP_DISTANCE_MM` (1 m)** as well as 5 s without `HELD` (`ball_logic.h`, `bl_ready_update`). Within pick-up range the ball stays Ready whatever the level reads (Rest, Spinning), because a player holding it still or fidgeting has not let go, and one who dropped it will pick it up or walk away, which starts the count; a ball left lying next to its thrower stays Ready (accepted). Tests: `ball_logic_test` (in range for 4x the timeout at Rest and Spinning stays Ready; walking away starts the count from that round; coming back stops it; a real throw still wins), `accel_class_test` pick-up replay uses the same rule, and `tests/sim` flow scenarios changed to match (held still / Spinning in the hand for twice the timeout stays Ready; put down 1.5 m away times out). `run_tests.sh` C tests and the 71 simulator scenarios pass. **Throw 4 itself was not replayed through the new FSM** (no replay of the ball FSM on a log exists); by the numbers (the thrower at 0.2-0.9 m until 181.8 s) it would have stayed Ready until the throw. One unrelated Python test (`test_whole_data_replay_runs_and_finds_no_flicker`) fails because the new 12/2 `data/` capture `152726#3` has a 76 ms `HELD` stretch; not looked into. Docs updated: FSMs.md, Plan.md, ball/README.md.
* **Thrown latency:** log the time between the range crossing 2 m and `Thrown` (here the throw gave 0.1-0.3 s before the impact); measure the margin on a short and a fast throw, since this one would have been tight even without the timeout.
* **RAW capture:** press within 10 s of the throw and not before the dump of the previous one ends; do not hold the button for 3 s (Reset) unless the game is meant to restart.
* Re-run with labels (who throws, hit or miss) and more than 4 throws; this test and Player Test 1 together are 7 throws at people: 3 hits registered, 1 miss caused by the timeout, 1 by the 900 mm snapshot (or a real miss), 2 by pick-up classification.


### Player Test 1
#### Setup
Same location as Table Test 2, but now with people holding the wearables at waist level with their left hands. Had each player pick up the ball, stand back, and throw it at the other player.
#### Notes
Order of Events:
* Dropped ball between players.
* Player 1 picked up and hit player 2.
* After the first hit, which didn't register, it took multiple button presses to log, so the data might have been lost.
* Player 1 picked up ball again and dropped it.
* Player 2 picked up ball and threw it at player 1. It hit player 2 and didn't register the hit.
* We tried to log the accelerometer data, but the button didn't work for a long time.

New data collection run (restarted script, not the ball):
* Spread players out to Table Test 2 distances.
* Player 1 picked it up.
* Player 1 threw it at player 2 and it hit him but didnt register.
* Button again didn't trigger the raw sending without much finagling
#### Data
Two logs: `data/ball_20261202_154143.csv` (21:41-21:45 UTC, ball uptime 4-212 s, 4 915 lines) and `ball_20261202_154530.csv` (the restarted script, same ball: uptime 232-330 s, 2 548 lines). Two pouches (slot 0 and slot 1) throughout, every `LOG_*` flag on, the same firmware as Table Test 2. Not labeled: the notes above give the order, and the mapping below is read from the `RANGE` lines.

| Time (ball up) | What the log shows | State reached | Registered |
|---|---|---|---|
| 23.1-27.4 s | Hard impact (33.8 g, the drop), pick-up near slot 1 (568 mm), carried, ball then 318 mm from slot 0 at 26.1 s with 14.5 / 25.4 g impacts: the throw that hit player 2 | stayed **Unheld** | no |
| 111-130 s | `REST -> SPINNING` at 111.3 s with the ball 22-480 mm from slot 1, `SPINNING` for 18.6 s (17 crossings of 2.5-8.5 g), a 38.2 g impact at 126.6 s with the ball 0.9-1.4 m from slot 1 and 3.2 m from slot 0 | stayed **Unheld** | no |
| 133.9 s | Pick-up by slot 1 (752 mm), `Unheld -> Ready`, ball carried to 2.4-2.8 m from both pouches, `Ready -> Unheld` after 1 s ("no alive pouch within 2000 mm") | Ready for 3.3 s | n/a |
| 149.8-156 s | `REST -> SPINNING` with the ball 70-340 mm from slot 0 (pick-up) and a 17 g impact at 152.5 s | stayed **Unheld** | n/a |
| 265.7-266.9 s (`154530`) | Pick-up by slot 1 (848 mm), Ready, throw: thrown 0.19 s later (spinning for 99 ms), a 33.6 g impact 0.98 s after Thrown, ball 947 mm from slot 0 on the last round before it and 1450 mm on the first after it | Thrown -> **miss** | no |
| 249.9, 271.2, 303.9, 319.8 s | pick-ups (126, 972, 86, 193 mm) with nothing thrown: 5 s later `Ready -> Unheld` | Ready | n/a |

Raw captures: `RAW #1` and `#2` (`154143`), `RAW #3` (`154530`), 2000 samples at 149-153 Hz. Their windows (the 13-13.7 s before the press) are 28.4-41.6 s, 183.5-196.7 s and 296.7-310.4 s, so **none contains a throw** (the throws were at 26 s, 126 s and 266 s): the presses came 15, 70 and 43 s after the throws. `Button:` lines appear only for the Roll Call press, so the log does not say when the others were pressed. Health: 1 200 `STATUS` lines, `resets=0`, `accel_errors=0`, `log_dropped=0`, no reboot (even after the 38 g impact).
#### Results
* **0 of 3 throws at a player were registered as hits.** Two never left Unheld and so were never classified; one went Thrown and was classified as a miss. This is the opposite of Table Test 2 (5 of 5) with the same firmware, so the difference is the setup: people instead of chairs.
* **Cause 1, the ball never reached Ready after a pick-up (2 of the 3 throws, and a third pick-up).** `Unheld -> Ready` needs `HELD` plus a pouch within 1 m, and in these logs `HELD` is skipped or lasts a moment: at 23.35 s `REST -> HELD` and 53 ms later `HELD -> SPINNING`; at 111.3 s and 149.8 s `REST -> SPINNING` directly. With the ball staying `SPINNING` while it is carried (9 s, 18.6 s and 8.8 s of `SPINNING` in the three stretches, with only the pick-up and the throw in them) the Ready rule never fires. What the pick-ups look like in the `FEAT` lines: a smooth 1.5-1.6 g stretch while lifting (`mean=1602 SMOOTH` at 23.4 s, `1612 SMOOTH` at 149.8 s); the first of these also came 300 ms after a 33.8 g impact (drop), within the 500 ms window in which a smooth stretch counts as flight; the one at 111.3 s began with a mean of 293 mg (free fall, a toss). Which of the `SPINNING` rules fired was not logged (hypotheses, not confirmed: the 500 ms after a Hit and the smooth lift plateau). On the table all seven pick-ups reached Ready; here they are picks from the floor or from the hand, with a person's arm motion.
* **Cause 2, the ball hit the player but not the wearable's 900 mm (throw 3, `154530`).** The ball passed slot 0 at 377 mm 0.4 s before the 33.6 g impact, then was 947 mm away 150 ms before it and 1450 mm 35 ms after it. The wearable is held in the left hand at waist level, not stuck to a chair, so a hit on the body can be 1 m from it. `Classify` is a single snapshot (the nearest pouch at the impact) and `HIT_DISTANCE_MM` is 900 mm. Whether the ball actually hit the player is not in the log (the notes say it did); if it did, the radius is too small for the real placement; if it hit the floor or the wall, the miss is correct. Needs a labeled run.
* **A fast throw leaves very little time for Thrown.** The same throw covered about 3 m in 0.35 s (slot 0: 3531 -> 637 mm in 354 ms, 8-14 m/s) and Thrown was entered 0.19 s after the pick-up, 0.4-0.9 s before the impact. It worked here because the thrower was beyond 2 m within the first ranging round; with a short throw (see Table Test 1) it still is the open risk.
* **The 38 g impact at 126.6 s was not a throw at the other player.** The ball was 0.9-1.4 m from the player who had carried it and 3.2 m from the other. The notes say the ball "hit player 2", which fits it hitting the thrower; the log cannot tell. The firmware would call a ball closest to its thrower a catch, not a hit.
* **A pick-up and a throw that start from a person's hands are not a table test.** The `SPINNING` / `HELD` classifier was tuned on captures of walking and tossing; the 12/2 morning changes passed on table throws only, and this run is the first with people: most of the hand pick-ups here went to `SPINNING` within 0.05-0.1 s.
* **Ready dropped the ball twice for the wrong reason:** `Ready -> Unheld` after 1 s because both pouches were beyond 2 m while someone carried the ball over to a thrower (133.9 s), and 5 times in `154530` after 5 s of "not Held" when a pick-up was followed by nothing. The first is by design; it is how the carried ball got back to Unheld.
* **Raw capture procedure failed again.** The capture is the 13-14 s before the press and the throws were 15-70 s before it. Three captures, none with a throw; the throw data of this test is therefore only the `FEAT` / `RANGE` / `STATUS` / `ACCEL` lines. The notes say the button did not trigger without "finagling"; the log has no line for the presses, so whether the 20 ms debounce / 5 ms scan was the problem or the press arrived during a dump is not known (the first dump lasted 16 s, the second 16 s).
* The FSM, ranging and pouches stayed healthy: both pouches answered every round (2 371 `RANGE` lines, all valid), no stall, no reboot, no dropped line.
#### Actions
* **Fix Unheld -> Ready for hand pick-ups first.** Candidates: accept `SPINNING` followed by a calm / `HELD` stretch near a pouch as a pick-up, or a pick-up rule that does not need `HELD`; or stop a pick-up and the drop that came before it from triggering `SPINNING` (the 500 ms rule after a Hit). Replay the three stretches (23-27 s, 111-127 s, 149-156 s of `154143`) through the classifier with `FEAT` / `ACCEL` to find which rule produced them. Note that raw data of these exists only as `FEAT` summaries, not as samples.
* **Check the hit radius with people:** repeat throws at a player with a video or an observer calling hit / miss, and log the nearest range at the impact. If real body hits sit at 1 m from the hand-held wearable, `HIT_DISTANCE_MM` has to grow (and then the thrower's own 900 mm catch rule has to be checked).
* **Raw capture:** press right after the throw (within about 10 s), and wait for `RAW #n end`; also log a line for each button press so the next analysis knows when it happened.
* Label the next run: who throws, when, and hit / miss as seen.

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
`data/ball_20261202_152726.csv` (21:27-21:32 UTC, about 4.5 min of play, 7 611 lines, ball uptime 4.8-262 s), the first run of the 12/2 firmware (new classifier, button scan) on a board. Two pouches (slot 0, slot 1), every `LOG_*` flag on. 5 throws, one per `Ready -> Thrown -> Hit`, and 5 raw captures (`RAW #1`-`#5`, 2000 samples at 145-146 Hz, about 13.7 s, each dump took 14.6-15.0 s and ended with `RAW #n end`). Not labeled: who threw which and what the ball did between throws is read from the `RANGE` lines.

| # | Thrower -> target | Spinning before Thrown | Thrown -> Hit | Hit peak | Classified | Lives left |
|---|---|---|---|---|---|---|
| 1 | slot 1 -> slot 0 | 755 ms | 499 ms | 31.4 g | HIT slot 0, 44 mm | 2 |
| 2 | slot 0 -> slot 1 | 658 ms | 403 ms | 21.3 g | HIT slot 1, 249 mm | 2 |
| 3 | slot 1 -> slot 0 | 2506 ms | 463 ms | 10.9 g | HIT slot 0, 178 mm | 1 |
| 4 | slot 0 -> slot 1 | 577 ms | 413 ms | 13.8 g | HIT slot 1, 120 mm | 1 |
| 5 | slot 1 -> slot 0 | 628 ms | 402 ms | 6.9 g | HIT slot 0, 19 mm | 0 |

* The wearables were about 5 m (16 ft) apart: in the second before each release the thrower's pouch read 0.8-1.4 m from the ball (a hand's reach) and the target's 4.7-5.1 m; the ball ended 19-249 mm from the target, the thrower then read 4.9-5.3 m.
* Each hit got its `HIT_ACK` within 45-135 ms of `Classify`, then `Hit -> Unheld` at once (the target's pouch left no further `Classify` for the bounces: 4-8 further 2.5-13 g crossings per throw were ignored, as designed).
* Health: 1 052 `STATUS` lines, `resets=0`, `accel_errors=0`, `log_dropped=0` in all of them (no sensor stall, no lost log line with every flag on), no reboot of the ball even on the 31 g impact, 2 527 `RANGE` lines and none failed. Slot 1 (the pouch at 5 m) always answered.
* Other events: 7 `Unheld -> Ready` pick-ups (distance 188-996 mm; 5 led to a throw, 2 were put down again and timed out after 5 s: `Ready -> Unheld`), the Roll Call button press ending Roll Call after 10.7 s, and 2 short walks / tosses in Unheld (`SPINNING` for 6.4 s and 3.7 s at the start, with `min` as low as 15 mg, i.e. free fall; unlabeled, nothing was lost since Unheld ignores it).
#### Results
* **5 of 5 throws were detected as hits, on the right player, and nobody was counted twice.** 100% on this setup. The decrementing lives (3 -> 2 -> 2 -> 1 -> 1 -> 0, slot 0 reached 0 on the 5th hit) are what the pouches were told; whether the LEDs showed it is not in the log.
* **This is the setup of Table Test 1 made easier, so it does not show that Table Test 1 is fixed.** The throw was 5 m, not 3-3.7 m, and the target was a chair back, not a table next to the wearable. The ball is in Thrown for only 0.40-0.50 s before the impact on this distance and, in each throw, the thrower was seen beyond 2 m on one `RANGE` round only about 0.2-0.3 s before the impact (e.g. throw 1: thrower 1970 mm, then 4027 mm; throw 3: 1740 mm, then 4045 mm). At 10-12 ft the window would be shorter still; the 5 m throws leave about one round of margin (rounds are about 200 ms apart in the log, ranging itself is ~20 ms per round).
* **The fast-spin Hit re-arm problem (11/19, 11/30) did not show up.** All 5 impacts were reported while the level was `SPINNING`, the first crossing in Thrown was the real impact in every throw (`Thrown: Hit ... -> Classify` within 45-135 ms of the `ACCEL hit` line), and no throw was classified late or as a miss. The ball hardly spun fast though: STATUS `peak` before the throws stayed 1.0-2.3 g, so this is not a test of the case. Not fixed, not disproved.
* **Spinning detection of the new classifier worked on real throws.** `HELD -> SPINNING` came 0.4-1.0 s before `Thrown` in every throw (the wind-up arm swing, `min` 78-191 mg), `SPINNING` was reached at the release and `Thrown` fired as soon as the thrower was beyond 2 m. Throw 3 held `SPINNING` for 2.5 s (the thrower walked away first, pick-up at 188 mm); still worked.
* **The classifier gave no false `SPINNING` in Ready outside a throw,** except the two arm swings while holding the ball just before the throws (1 s and 0.8 s), which are the wind-ups. The two pick-ups that were put down (`28:40`, `28:48`) went `HELD -> REST` and the ball timed out in Ready after 5 s as designed.
* **Pick-ups worked, one only just:** pick-up distances 610, 913, 996, 919, 188, 641 and 955 mm; `PICKUP_DISTANCE_MM` is 1000, so two of seven were within 5% of the limit. The ball was thrown to someone standing close to the chair; keep an eye on it.
* **Hit distances were all well inside `HIT_DISTANCE_MM`** (19-249 mm, limit 900 mm; the other pouch at 4.9-5.3 m), so the margin of the hit radius itself was not tested.
* **Raw captures:** 5 complete, each contains its throw (4-9 s after the capture start, so the capture ends 5-10 s after the impact). The dump holds the ball for about 15 s, so the next throw had to wait; the five throws are 1-3.5 min apart.
* Not run: no throw that missed, no catch, no hit on a person, no throw into the wearable itself (the chairs were turned around to avoid it) and no throw from 10-12 ft with the target on a table.
#### Actions
* Analyze the 5 raw captures against the log (hit peak 6.9-31 g, the release shape, how long free fall lasted). They are the first labeled-by-log throw data at 5 m; add them as fixtures after labeling.
* Repeat with the target closer (3-3.7 m, as in Table Test 1) and with the ball hitting the wearable itself, since Table Test 1 failed exactly there; also a miss and a catch, to check that a 100% hit rate is not a classifier that says HIT to everything.
* Check the margin to the 2 m throw range at those distances: log the `RANGE` timing around `Thrown` and see whether a `THROW_RANGE_MM` below 2 m or a shorter `ACCEL_SPIN_MS` is needed.
* The 12/2 changes (classifier, button) are now confirmed to run on a board: update the "none flashed" note in the 11/30 entry's Actions once the commit is flashed that way. The reset cause (11/30) is still unlogged and the reboot did not happen in this run.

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
