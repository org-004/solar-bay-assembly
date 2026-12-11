# How the design improves by itself: the rover cell, each step with what it cost

**Planned and simulated, not measured.** Every figure of the cell is a planner's or scorecard's figure from a simulation; every dollar is inference spend from org's ledger. Written by `python3 site/improvement/improvement.py` from the tree at commit [`ffca403`](https://github.com/org-004/solar-bay-assembly/commit/ffca403) (the newest commit among the steps and candidates shown) and the ledger export of commit [`ac2ec8d`](https://github.com/org-004/solar-bay-assembly/commit/ac2ec8d) (runs ended to 2026-12-09 09:59 UTC). No number is typed by hand; `python3 site/improvement/improvement.py --check` fails when this page or the figure differs from what the tree gives.

![The rover cell's measure by step, and the dollars of each period](improvement.svg)

A **step** is a chosen version, or a later re-scoring of the chosen version's card that moved its figure. The dollars of a step's row are those spent since the step before: the runs that led to it, runs that led to a candidate never chosen, runs of the program that led to no version (dead ends, research, tooling), and the program's manager turns.

## Each step

| # | Commit time (UTC) | Step | What changed | Seconds a module | Mass in transit | Gates (of the card then) | Moved | Runs that led to it (run, $, outcome) | $ led to it | $ to candidates | $ to no version | $ manager | $ period | Hours: wall / engineer | $ cumulative |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2026-12-03 14:14 | [v27](https://github.com/org-004/solar-bay-assembly/commit/1c2f3c3) 1c2f3c3 | The rover cell on the shared rover's straddle portal: rover_cell_v1 moved onto the envelope's form (b'), three bays planned | 71.95 s (9-module bay) | (not the measure) | all pass | first | 115 $19.87 (done) | $19.87 | $10.69 | $31.83 | $8.93 | $71.32 | 8.1 h / 8.9 h | $71.32 |
| 2 | 2026-12-03 18:17 | [v28](https://github.com/org-004/solar-bay-assembly/commit/5c2f372) 5c2f372 | The rover cell, version 3: v2's pin work shared and its legs quicker | 61.85 s (9-module bay) | (not the measure) | all pass | -10.10 s | 118 $9.34 (done) | $9.34 | $0.00 | $5.59 | $2.54 | $17.47 | 4.1 h / 4.4 h | $88.79 |
| 3 | 2026-12-03 22:39 | [v29](https://github.com/org-004/solar-bay-assembly/commit/18f502e) 18f502e | The rover cell, version 4: a second module arm with v3's schedule | 59.64 s (9-module bay) | (not the measure) | all pass | -2.22 s | 130 $7.57 (done) | $7.57 | $0.00 | $23.46 | $2.73 | $33.76 | 4.4 h / 8.1 h | $122.55 |
| 4 | 2026-12-04 13:39 | [v30](https://github.com/org-004/solar-bay-assembly/commit/4fcf82c) 4fcf82c | The rover cell, version 5: v4 within its motors, its waits apart | 61.55 s (9-module bay) | (not the measure) | all pass | +1.92 s | 154 $18.57 (done) | $18.57 | $0.00 | $22.04 | $5.52 | $46.13 | 15.0 h / 15.9 h | $168.68 |
| 5 | 2026-12-05 00:00 | [v31](https://github.com/org-004/solar-bay-assembly/commit/e5be8c3) e5be8c3 | The rover cell, version 6: the rover beneath the modules, planned under C16 | 63.29 s (9-module bay) | (not the measure) | all pass | +1.74 s | 173 $15.97 (done) | $15.97 | $0.00 | $15.16 | $3.55 | $34.68 | 10.4 h / 10.9 h | $203.36 |
| 6 | 2026-12-05 01:30 | [v33](https://github.com/org-004/solar-bay-assembly/commit/f86bc04) f86bc04 | The rover cell, version 7: v6's module sets reordered so the pin arms start sooner | 57.44 s (9-module bay) | (not the measure) | all pass | -5.86 s | 142 $3.98 (done) | $3.98 | $0.00 | $6.65 | $1.47 | $12.10 | 1.5 h / 1.8 h | $215.46 |
| 7 | 2026-12-05 02:58 | [v34](https://github.com/org-004/solar-bay-assembly/commit/f43e82d) f43e82d | The rover cell, version 8: two rovers and approach and retreat legs at the speeds the arms and sensing allow | 53.40 s (9-module bay) | (not the measure) | all pass | -4.03 s | 193 $5.16 (done) | $5.16 | $0.00 | $0.00 | $1.44 | $6.60 | 1.5 h / 1.5 h | $222.06 |
| 8 | 2026-12-05 05:05 | [v34 re-scored](https://github.com/org-004/solar-bay-assembly/commit/9968ce4) 9968ce4 | Seconds a module over the mix of 8 and 9 module bays: scorecard, versions and the P0 KPI (task 197) | 54.53 s (mix) | (not the measure) | all pass | break (seconds) | 197 $4.69 (done) | $4.69 | $0.00 | $7.26 | $2.08 | $14.03 | 2.1 h / 1.8 h | $236.09 |
| 9 | 2026-12-05 07:00 | [v35](https://github.com/org-004/solar-bay-assembly/commit/70800a8) 70800a8 | The rover cell, version 8 with each module taken ahead of its rails' bolts | 51.53 s (mix) | (not the measure) | all pass | -3.00 s | 192 $10.30 (done) | $10.30 | $0.00 | $0.00 | $1.90 | $12.20 | 1.9 h / 6.1 h | $248.28 |
| 10 | 2026-12-05 15:21 | [v39](https://github.com/org-004/solar-bay-assembly/commit/585ddb1) 585ddb1 | v35 with each KR 210 move timed from its own torque | 50.46 s (mix) | (not the measure) | all pass | -1.07 s | 209 $3.52 (done) | $3.52 | $0.00 | $37.49 | $8.20 | $49.21 | 8.3 h / 23.4 h | $297.49 |
| 11 | 2026-12-05 23:50 | [v40](https://github.com/org-004/solar-bay-assembly/commit/42b9c18) 42b9c18 | Correction of v39: the pin and bolt arms timed within their torque | 52.05 s (mix) | (not the measure) | all pass | +1.59 s | 223 $7.82 (done) | $7.82 | $0.00 | $50.18 | $8.33 | $66.33 | 8.5 h / 18.8 h | $363.82 |
| 12 | 2026-12-06 09:12 | [v41](https://github.com/org-004/solar-bay-assembly/commit/3bb4d61) 3bb4d61 | The motors from KUKA's data, and runs 216, 218 and 221's levers on the corrected v40 | 46.57 s (mix) | (not the measure) | all pass | -5.49 s | 227 $14.48 (done) | $14.48 | $0.00 | $20.63 | $8.80 | $43.91 | 9.4 h / 19.5 h | $407.74 |
| 13 | 2026-12-07 00:33 | [v42](https://github.com/org-004/solar-bay-assembly/commit/97ee71c) 97ee71c | v41 with its moves timed time-optimally and its ways started once the arms are clear | 43.86 s (mix) | (not the measure) | all pass | -2.70 s | 248 $7.47 (done) | $7.47 | $0.00 | $61.66 | $14.41 | $83.54 | 15.4 h / 32.4 h | $491.28 |
| 14 | 2026-12-07 09:16 | [v43](https://github.com/org-004/solar-bay-assembly/commit/e8435eb) e8435eb | v42 with a module's set after its rails' sets | 42.74 s (mix) | (not the measure) | all pass | -1.12 s | 262 $7.96 (done) | $7.96 | $0.00 | $26.21 | $8.09 | $42.26 | 8.7 h / 14.0 h | $533.54 |
| 15 | 2026-12-07 13:01 | [v44](https://github.com/org-004/solar-bay-assembly/commit/2ce4b29) 2ce4b29 | v43 with its legs timed by TOPP | 42.08 s (mix) | (not the measure) | all pass | -0.66 s | 268 $11.82 (done) | $11.82 | $0.00 | $13.55 | $3.48 | $28.85 | 3.8 h / 10.0 h | $562.39 |
| 16 | 2026-12-07 18:28 | [v45](https://github.com/org-004/solar-bay-assembly/commit/f8561ad) f8561ad | v44 with pin_arm_c's magazine at platform b's +Y end | 41.38 s (mix) | (not the measure) | all pass | -0.70 s | 278 $3.68 (done) | $3.68 | $0.00 | $21.85 | $5.06 | $30.59 | 5.4 h / 11.0 h | $592.98 |
| 17 | 2026-12-08 01:18 | [v46](https://github.com/org-004/solar-bay-assembly/commit/2c57c08) 2c57c08 | v45 with every track at its maker's figures, followed in physics | 39.44 s (mix) | 6,015.0 kg robotics only | all pass | -1.95 s; break (kg) | 270 $5.23 (done) | $5.23 | $0.00 | $28.08 | $6.23 | $39.54 | 6.8 h / 15.8 h | $632.52 |
| 18 | 2026-12-08 01:52 | [v47](https://github.com/org-004/solar-bay-assembly/commit/c5188c5) c5188c5 | Line F: a stop-and-go line of fixed stations, the tube indexed two pitches a stop | 18.08 s (mix) | 5,802.0 kg robotics only | all pass | -21.36 s; -213.0 kg | 284 $20.18 (done) | $20.18 | $0.00 | $3.74 | $0.47 | $24.39 | 0.6 h / 3.7 h | $656.91 |
| 19 | 2026-12-08 03:46 | [v48](https://github.com/org-004/solar-bay-assembly/commit/ac30ddc) ac30ddc | Line G: line F's stations with the 850 mm rail and a shorter stop | 16.05 s (mix) | 5,812.0 kg robotics only | all pass | -2.02 s; +10.0 kg | 290 $12.73 (done) | $12.73 | $0.00 | $13.85 | $1.58 | $28.16 | 1.9 h / 2.5 h | $685.07 |
| 20 | 2026-12-08 04:15 | [v49](https://github.com/org-004/solar-bay-assembly/commit/73021ec) 73021ec | Line H: line G with its small arms timed as physics runs them | 16.11 s (mix) | 5,812.0 kg robotics only | all pass | +0.06 s; +0.0 kg | 293 $2.53 (done) | $2.53 | $0.00 | $0.00 | $0.40 | $2.93 | 0.5 h / 0.5 h | $688.00 |
| 21 | 2026-12-08 08:23 | [v50](https://github.com/org-004/solar-bay-assembly/commit/d1eed85) d1eed85 | Line I: line H without hold-downs, each rail held by its rail arm while its strap is bolted | 14.85 s (mix) | 5,692.0 kg robotics only | all pass | -1.26 s; -120.0 kg | 303 $10.62 (done) | $10.62 | $0.00 | $11.97 | $3.45 | $26.04 | 4.1 h / 4.8 h | $714.04 |
| 22 | 2026-12-08 16:33 | [v51](https://github.com/org-004/solar-bay-assembly/commit/016337e) 016337e | Line J: line I with eight rivet arms in place of the rivet units, each module held until its rivets end | 15.64 s (mix) | 10,556.0 kg robotics only | all pass | +0.79 s; +4,864.0 kg | 304 $24.38 (done) | $24.38 | $0.00 | $5.79 | $6.79 | $36.96 | 8.2 h / 9.6 h | $751.00 |
| 23 | 2026-12-08 19:50 | [v52](https://github.com/org-004/solar-bay-assembly/commit/3643f87) 3643f87 | Line K: line J with four KR 20 rivet arms in place of eight, each module held for its two tack rivets | 15.58 s (mix) | 7,824.0 kg robotics only | all pass | -0.06 s; -2,732.0 kg | 319 $11.45 (done) | $11.45 | $0.00 | $17.79 | $2.73 | $31.97 | 3.3 h / 5.0 h | $782.97 |
| 24 | 2026-12-08 21:00 | [v52 re-scored](https://github.com/org-004/solar-bay-assembly/commit/f9056df) f9056df | Score lines I, J, K by the whole cell's mass in transit: K (v52, chosen) 16,978.5 kg, J 19,994.9, I 16,838.1 (task 329) | 15.58 s (mix) | **16,978.5 kg** whole cell; 7,824.0 kg robotics | 15.58 < 18.0 s: pass | +0.00 s; break (kg) | 329 $4.42 (done) | $4.42 | $0.00 | $0.00 | $0.97 | $5.39 | 1.2 h / 0.6 h | $788.36 |
| 25 | 2026-12-09 01:18 | [v52 re-scored](https://github.com/org-004/solar-bay-assembly/commit/bfd4d51) bfd4d51 | rover-cell skids: the base stiffness the arms need and the lightest skid for line K; K in transit 16,978.5 -> 14,648.4 kg (task 344) | 15.58 s (mix) | **14,648.4 kg** whole cell; 7,824.0 kg robotics | 15.58 < 18.0 s: pass | +0.00 s; -2,330.1 kg | 344 $4.64 (done) | $4.64 | $0.00 | $8.96 | $3.96 | $17.56 | 4.3 h / 4.0 h | $805.92 |
| 26 | 2026-12-09 01:38 | [v52 re-scored](https://github.com/org-004/solar-bay-assembly/commit/3f3c73e) 3f3c73e | Line K's services from makers' figures: K 14,648.4 -> 13,201.7 kg in transit, assumed 8,995.2 -> 7,254.4 kg (task 345) | 15.58 s (mix) | **13,201.7 kg** whole cell; 7,824.0 kg robotics | 15.58 < 18.0 s: pass | +0.00 s; -1,446.7 kg | 345 $5.25 (done) | $5.25 | $0.00 | $0.00 | $0.38 | $5.63 | 0.3 h / 0.7 h | $811.55 |
| 27 | 2026-12-09 05:23 | [v53](https://github.com/org-004/solar-bay-assembly/commit/f3352c9) f3352c9 | Line L: one KR 210 on line K's pedestal sets both modules of a stop at once with a two-module gripper | 17.87 s (mix) | **10,845.8 kg** whole cell; 5,865.0 kg robotics | 17.87 < 18.0 s: pass | +2.29 s; -2,355.9 kg | 331 $29.94 (done) | $29.94 | $0.00 | $10.14 | $4.21 | $44.29 | 3.7 h / 7.3 h | $855.84 |
| 28 | 2026-12-09 10:10 | [v54](https://github.com/org-004/solar-bay-assembly/commit/44c7c81) 44c7c81 | Line M: line L with four KR 10 rivet arms, each with a twin battery rivet head on an XY float; no compressed air | 17.39 s (mix) | **8,275.1 kg** whole cell; 3,748.6 kg robotics | 17.39 < 18.0 s: pass | -0.48 s; -2,570.7 kg | none | $0.00 | $0.00 | $11.33 | $5.17 | $16.50 | 4.8 h / 2.8 h | $872.34 |
| 29 | 2026-12-09 10:37 | [v54 re-scored](https://github.com/org-004/solar-bay-assembly/commit/0e6c3b7) 0e6c3b7 | Skids: re-sized to what the floating rivet head and the KR 210's look-before-set really need; M 8,275.1 -> 7,908.0 kg in transit, L 10,845.8 -> 10,370.4 (task 381) | 17.39 s (mix) | **7,908.0 kg** whole cell; 3,748.6 kg robotics | 17.39 < 18.0 s: pass | +0.00 s; -367.1 kg | none | $0.00 | $0.00 | $0.00 | $0.00 | $0.00 | 0.5 h / 0.0 h | $872.34 |
| 30 | 2026-12-09 12:46 | [v55](https://github.com/org-004/solar-bay-assembly/commit/2a39d81) 2a39d81 | Line N: line M with its KR 210 timed within the pair gripper's physics limits, and a physics record of both bay types | 17.39 s (mix) | **7,908.0 kg** whole cell; 3,748.6 kg robotics | 17.39 < 18.0 s: pass | -0.00 s; +0.0 kg | none | $0.00 | $0.00 | $0.00 | $0.00 | $0.00 | 2.1 h / 0.0 h | $872.34 |
| 31 | 2026-12-09 19:44 | [v56](https://github.com/org-004/solar-bay-assembly/commit/186381a) 186381a | Line O: line N with its module pallets placed where the KR 210 swings less, on lighter docks, and the take's retreat in each pallet's own frame | 17.05 s (mix) | **7,655.2 kg** whole cell; 3,748.6 kg robotics | 17.05 < 18.0 s: pass | -0.33 s; -252.8 kg | none | $0.00 | $0.00 | $0.00 | $0.00 | $0.00 | 7.0 h / 0.0 h | $872.34 |
| 32 | 2026-12-10 03:14 | [v58](https://github.com/org-004/solar-bay-assembly/commit/714ef90) 714ef90 | Line P: one KR 210 a module pallet, one module at a time, with line M's battery rivet arms on a float and run 292's rail | 16.03 s (mix) | **10,291.9 kg** whole cell; 5,707.6 kg robotics | 16.03 < 18.0 s: pass | -1.02 s; +2,636.7 kg | none | $0.00 | $0.00 | $0.00 | $0.00 | $0.00 | 7.5 h / 0.0 h | $872.34 |
| 33 | 2026-12-10 13:36 | [v60](https://github.com/org-004/solar-bay-assembly/commit/7c1d1c5) 7c1d1c5 | Line Q: line P under task 423's skirted shade canopy C1, every arm planned under its 3.40 m ceiling | 16.34 s (mix) | **13,392.5 kg** whole cell; 8,808.0 kg robotics | 16.34 < 18.0 s: pass | +0.30 s; +3,100.6 kg | none | $0.00 | $0.00 | $0.00 | $0.00 | $0.00 | 10.4 h / 0.0 h | $872.34 |
| 34 | 2026-12-10 21:06 | [v61](https://github.com/org-004/solar-bay-assembly/commit/475ca57) 475ca57 | Line Q with SAXM cups: line Q with each module gripper on 16 Schmalz SAXM 100 bell cups | 16.42 s (mix) | **13,393.6 kg** whole cell; 8,808.0 kg robotics | 16.42 < 18.0 s: pass | +0.08 s; +1.1 kg | none | $0.00 | $0.00 | $0.00 | $0.00 | $0.00 | 7.5 h / 0.0 h | $872.34 |
| 35 | 2026-12-11 01:51 | [v62](https://github.com/org-004/solar-bay-assembly/commit/d343379) d343379 | Line Q docked (task 490): line Q with SAXM cups, each module pallet on a dock leaned back 15 deg against a plate behind the stack | 16.48 s (mix) | **13,641.6 kg** whole cell; 9,056.0 kg robotics | 16.48 < 18.0 s: pass | +0.07 s; +248.0 kg | none | $0.00 | $0.00 | $0.00 | $0.00 | $0.00 | 4.8 h / 0.0 h | $872.34 |
| 36 | 2026-12-11 14:01 | [v65](https://github.com/org-004/solar-bay-assembly/commit/d7f2f10) d7f2f10 | Shaded docked line with fastening at the seat, rails taken as they lie and waits above the place | 14.19 s (mix) | **10,541.0 kg** whole cell; 5,955.6 kg robotics | 14.19 < 18.0 s: pass | -2.29 s; -3,100.6 kg | none | $0.00 | $0.00 | $0.00 | $0.00 | $0.00 | 12.2 h / 0.0 h | $872.34 |
| 37 | 2026-12-11 19:36 | [v67](https://github.com/org-004/solar-bay-assembly/commit/ffca403) ffca403 | The M12 strap on the shaded docked line (task 510) | 14.25 s (mix) | **10,547.8 kg** whole cell; 5,963.2 kg robotics | 14.25 < 18.0 s: pass | +0.06 s; +6.8 kg | none | $0.00 | $0.00 | $0.00 | $0.00 | $0.00 | 5.6 h / 0.0 h | $872.34 |
|  | to 2026-12-09 09:59 | since the newest step | no new step yet |  |  |  |  |  | $0.00 | $0.00 | $0.00 | $0.00 | $0.00 | -57.6 h / 0.0 h | $872.34 |

## Where the measure's definition changed

Each is drawn as a break in the figure: the figures on either side are not compared and no step is counted across it.

1. 2026-12-05 05:05, commit [`9968ce4`](https://github.com/org-004/solar-bay-assembly/commit/9968ce4): seconds a module over the mix of 8 and 9 module bays (task 197); before it, the cycle of one bay type over three bays, divided by its modules.
2. 2026-12-08 00:00, commit [`f9056df`](https://github.com/org-004/solar-bay-assembly/commit/f9056df): P0 becomes the mass in transit, under a gate on seconds a module (the owner); the hour is not in the tree, so the break is drawn at the start of the day.
3. 2026-12-08 21:00, commit [`f9056df`](https://github.com/org-004/solar-bay-assembly/commit/f9056df): mass counted for the whole cell from its rows (task 329); before it, robotics only.

## What led to no version, period by period

| Period up to | $ to no version | Runs that led to no version | Runs that led to a candidate |
|---|---|---|---|
| v27 | $31.83 | 83 $3.37 (done), 84 $3.67 (done), 85 $2.63 (done), 93 $15.76 (done), 116 $6.40 (done) | 107 $10.69 (done) |
| v28 | $5.59 | 125 $5.59 (done) | none |
| v29 | $23.46 | 131 $15.94 (done), 138 $2.82 (done), 139 $4.70 (done) | none |
| v30 | $22.04 | 141 $10.31 (partial), 163 $5.63 (done), 166 $6.10 (done) | none |
| v31 | $15.16 | 149 $14.46 (partial), 182 $0.70 (done) | none |
| v33 | $6.65 | 188 $6.65 (done) | none |
| v34 | $0.00 | none | none |
| v34 re-scored | $7.26 | 195 $0.47 (fail), 196 $3.88 (done), 198 $2.91 (done) | none |
| v35 | $0.00 | none | none |
| v39 | $37.49 | 187 $14.05 (partial), 205 $5.85 (done), 206 $11.32 (done), 208 $2.76 (done), 212 $3.51 (done) | none |
| v40 | $50.18 | 199 $4.97 (done), 204 $11.42 (done), 216 $9.66 (done), 218 $8.36 (done), 220 $6.66 (done), 221 $9.11 (partial) | none |
| v41 | $20.63 | 222 $10.99 (fail), 228 $5.19 (done), 229 $1.99 (done), 231 $2.46 (done) | none |
| v42 | $61.66 | 222 $4.80 (partial), 230 $8.31 (done), 234 $6.43 (done), 237 $3.86 (done), 238 $7.21 (done), 240 $9.65 (done), 242 $2.09 (done), 244 $5.66 (done), 247 $4.95 (done), 249 $3.06 (done), 251 $5.64 (done) | none |
| v43 | $26.21 | 255 $7.32 (done), 256 $1.04 (done), 257 $9.07 (done), 260 $2.79 (done), 261 $3.59 (done), 263 $2.40 (done) | none |
| v44 | $13.55 | 264 $9.77 (done), 265 $3.78 (done) | none |
| v45 | $21.85 | 267 $11.53 (partial), 272 $8.56 (done), 273 $1.76 (done) | none |
| v46 | $28.08 | 277 $10.03 (fail), 280 $6.35 (fail), 281 $4.17 (done), 282 $3.86 (done), 283 $3.67 (done) | none |
| v47 | $3.74 | 287 $3.74 (done) | none |
| v48 | $13.85 | 289 $3.53 (done), 291 $7.99 (done), 292 $2.33 (done) | none |
| v49 | $0.00 | none | none |
| v50 | $11.97 | 295 $6.10 (done), 297 $2.72 (fail), 302 $3.15 (done) | none |
| v51 | $5.79 | 309 $3.20 (done), 310 $2.59 (done) | none |
| v52 | $17.79 | 317 $1.30 (fail), 321 $3.86 (done), 325 $6.35 (done), 326 $6.28 (done) | none |
| v52 re-scored | $0.00 | none | none |
| v52 re-scored | $8.96 | 332 $8.96 (done) | none |
| v52 re-scored | $0.00 | none | none |
| v53 | $10.14 | 349 $5.83 (done), 350 $4.31 (done) | none |
| v54 | $11.33 | 369 $11.33 (done) | none |
| v54 re-scored | $0.00 | none | none |
| v55 | $0.00 | none | none |
| v56 | $0.00 | none | none |
| v58 | $0.00 | none | none |
| v60 | $0.00 | none | none |
| v61 | $0.00 | none | none |
| v62 | $0.00 | none | none |
| v65 | $0.00 | none | none |
| v67 | $0.00 | none | none |
| after v67 | $0.00 | none | none |

## Totals

| What | Dollars |
|---|---|
| Rover-cell runs and manager turns, all periods | $872.34 |
| of which runs | $749.47 (105 runs of the program) |
| of which manager turns | $122.87 |
| Runs that led to no version | $455.21, **52.2 %** of all the rover cell's dollars |
| Runs that led to a candidate never chosen | $10.69, 1.2 % |
| From the first chosen version (v27, 2026-12-03 14:14) to the newest step (v67, 2026-12-11 19:36) | $801.02 |
| From the first chosen version to the newest chosen version (v67, 2026-12-11 19:36) | $801.02 |
| Up to the first chosen version | $71.32 |
| Largest single step in s a module | v47 (2026-12-08 01:52): -21.36 s, for $24.39 spent since the step before ($20.18 of it on the runs that led to it) |
| Largest single step in kg in transit | v65 (2026-12-11 14:01): -3,100.6 kg, whole cell, for $0.00 spent since the step before ($0.00 of it on the runs that led to it) |
| Steps that made a figure worse | v30 (+1.92 s), v31 (+1.74 s), v40 (+1.59 s), v48 (+10.0 kg), v49 (+0.06 s), v51 (+0.79 s; +4,864.0 kg), v53 (+2.29 s), v58 (+2,636.7 kg), v60 (+0.30 s; +3,100.6 kg), v61 (+0.08 s; +1.1 kg), v62 (+0.07 s; +248.0 kg), v67 (+0.06 s; +6.8 kg) |
| Steps that moved no figure | none |

Every program in the export, for scale. Runs before programs predate the split into programs (some delivered to `org-004/solar-panel-pick-place`, the project's earlier repository); they are shown here as before programs and not attributed to the rover cell.

| Program | Runs | $ runs | $ manager turns | Runs from / to |
|---|---|---|---|---|
| before programs (empty program) | 82 | $1,069.98 | $47.75 | 2026-11-23 to 2026-12-02 |
| field-placement | 73 | $406.34 | $77.43 | 2026-12-03 to 2026-12-09 |
| layout-gen | 20 | $152.33 | $22.47 | 2026-12-03 to 2026-12-04 |
| platform | 61 | $163.83 | $99.08 | 2026-12-03 to 2026-12-09 |
| rover-cell | 105 | $749.47 | $122.87 | 2026-12-03 to 2026-12-09 |
| site | 20 | $89.87 | $18.00 | 2026-12-08 to 2026-12-09 |

## What a new bay type cost: the 8-module bay beside the 9

From the first run that changed a bay's module count to the first chosen card scoring both types (v34 re-scored, 2026-12-05 05:05, 54.53 s a module over the mix, every gate passing): **$18.88** over 3 runs, 7.4 engineer-hours, 29.5 hours of wall clock. Runs: 141 $10.31 (partial), 196 $3.88 (done), 197 $4.69 (done). Counted: runs whose commits on `main` changed *_m8.json, rover_cell/bay_count, bay_count, tools/evolution/bay_types.py, layout/scorecard_mix.cc, layout/scorecard_mix.h. Not counted: manager turns (the export sums them by day, not by task) and later work on the changeover between types. The record holds this one episode; a new tracker would be measured the same way if its work's paths were named.

## Field placement

Not drawn: field placement keeps no dated record of versions. `field_placement/recording.json` holds one baseline and `field_placement/records/` the current sweeps; each earlier figure is only in a commit message. What would make it drawable: a registry like `rover_cell/versions.json` with, per chosen controller or machine, its id, commit, date and the measure (`placed_s` over the mix, `placed_ok`) as the sweep wrote it. Its spend so far: $406.34 over 73 runs and $77.43 of manager turns.

## How it is read

- Steps: chosen and superseded versions of `rover_cell/versions.json` at HEAD; each one's first commit holding its id is its time. Its figures are its scorecard as git holds it at that commit; later commits that changed the figure of the era on its card while it was chosen are re-scorings.
- Seconds a module before task 197 are the card's `cycle_s` (three bays back to back) over the modules of the layout's bay (`bay_modules`, 9 when the layout does not say).
- A run led to a step when it delivered that commit, delivered the branch its message names, or the commit subject names its task or run number; all runs of that number count (a failed first run included). Runs joined to a candidate's commit led to a candidate. Other runs of the program are counted in the period they ended in.
- Manager turns of the program are summed by UTC day in the export; each day is split over the periods it spans by hours, the last day ending at the newest run's end.
- Runs before programs (empty program in the export) and other programs' runs are not in the rover cell's dollars; they are totalled below the table.
