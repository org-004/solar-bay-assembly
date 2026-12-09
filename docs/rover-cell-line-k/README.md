# Line K: line J with four rivet arms in place of eight, tack then finish (task 319)

The owner's direction (2026-12-08): the module station is to have four rivet arms in all, smaller
if they reach, for a cheaper and lighter cell no slower than line J. Line K is line J (v51,
`docs/rover-cell-line-j/`, task 304) with its eight KR 20 rivet arms replaced by four: one under
each module place on each platform. Each sets the two rivets of its side of every module at its
place (holes 0 and 2 at x −0.395 from platform a, 1 and 3 at +0.395 from platform b), 3.0 s a
rivet at the 790 mm span. The module arm holds its module only until the two **tack** rivets on
the module's outer rail are set (one by each arm), then lets go; each arm then sets its
**finish** rivet on the rail the two places share while the module arm fetches the next module.
Everything else is J's. Line K is v52, the chosen rover-cell version.

`python3 -I docs/rover-cell-line-k/make_line_k.py` writes `rover_cell/layouts/rover_cell_line_k.json`
(it builds J with `make_line_j.py`, then swaps the rivet arms); `python3 -I
rover_cell/bay_count/make_m8.py rover_cell_line_k` writes the twin of 8. `--model kr10` writes the
KR 10 placement screened below; `--screen "PY"` runs assignments to the script's globals.

## What changed from J

- **`line.rivets_held`** (`layout/layout_parts.h`, `layout/layout_line.{h,cc}`): the holes whose
  rivets the module's hold waits for, as one list for every module or one list a module place
  (module m at place m % `pitches_a_stop`); absent, all four (J). K has `[[2, 3], [0, 1]]`: the
  outer rail's two holes at each place. `RivetHeld` and `RivetOrder` (`layout_line.h`) read it;
  `HeldUntil` (`layout/layout_ways.cc`) waits only for the held rivets, and the checker's step
  list puts each module's held rivets before the others (`layout/layout_check.cc`), so each arm
  sets its tack before its finish. A finish rivet waits only for its module's set, as before.
- **Physics** needs no change: `physics/physics_run.cc` keeps the module welded to the gripper
  through the plan's hold (now the tack rivets) and lets go at its end; the module then lies on its
  rails under its own weight (contact, friction 0.61) for the retreat, and the gate (3 mm,
  0.15° from the rails) holds on every module. No rivet is modelled; two set rivets would hold it
  harder than friction.
- **Placement.** Four KR 20 R1810-2 on 150 kg pedestals (base 0.45 m up), each at its place's
  middle (y −0.860 / −2.004), 1.40 m out, with a 270 kg supply unit on the deck. Each base is
  turned so that A1 = 0 faces away from the lane (yaw 180° on platform a, 0° on b): leaning back
  over its base the arm reaches both of its holes at A1 ±28.6° in one IK branch (J's yaw needed a
  turn through A1's stop between two holes 1,096 mm apart). Each waits at its outer hole's approach
  pose with A3 dropped 40°: waiting toward the shared rail put each arm 8-15 mm into the other
  place's arm working there; a 50-55° drop brought the wrist within 40-49 mm of the rover's body.
  In transit each folds along the platform, away from the other place's arm.
- **Why the outer rail is the tack.** Diagonal tacks (0 and 3, screened first) put one tack of each
  module on the shared rail, 48 mm from the other place's finish rivet: holds of 4.34-8.12 s (mean 5.88 s,
  one bay of 9) as a tack waited for it. Tacking on the shared rail at both places
  (`[[0, 1], [2, 3]]`) planned at 146.20 s at 9 and 135.99 s at 8. On the outer rail every hold is
  4.10 s. The module is then located by two rivets 790 mm apart on one rail and rests on the other.
- The bound (`rover_cell/bound/line_terms.py`) is unchanged: one rivet's work on each module set is
  still the least hold, and arms that only rivet stay out of it.

## Figures (committed plans, `bazel run //layout:score_layout -- rover_cell_line_k`)

| | K (v52) | J (v51) | I (v50) |
|---|---|---|---|
| mix, s a module | **15.58** | 15.64 | 14.85 |
| at 9 / at 8 (cycle_s) | 136.16 / 128.71 s | 136.17 / 129.71 s | 130.03 / 122.47 s |
| one bay alone at 9 / 8 | 146.95 / 143.66 s | 147.40 / 144.22 s | 140.33 / 138.22 s |
| mass in transit | **7,824 kg** | 10,556 kg | 5,692 kg |
| arms (KR 210 / KR 20 / KR 10) | 10 (2 / 6 / 2) | 14 (2 / 10 / 2) | 6 (2 / 2 / 2) |
| rivet mechanisms | 4 KR 20 rivet arms | 8 KR 20 rivet arms | 4 two-head rivet units |
| rivet supply units (270 kg) | 4 | 8 | none drawn |
| rivet phase a module, at 9 / at 8 | **4.10 / 4.10 s** | 7.12 / 6.37 s | 3.265 s |

Gates at both types: 0 of 951 check rows fail; least clearance 0.0531 m (module_arm_b's gripper
plate); work clearance 0.0189 m (a rivet nose to a module flange); torque 0.8700 of 0.88
(module arms), rivet arms 0.8600 of 0.90 (A1) and 0.8426 of 0.87 (time-optimal legs), rail_arm_1
0.8851 of 0.90, nut arms 0.9112 of 0.93; stow envelope 0.0141 m to spare across; 7,824 kg of
13,608. The bound is 81.91 s a bay (9.64 s a module), as J's.

## The steady stop (bay 2 at 9, stop 4, 331.13-356.59 s, 25.46 s; J 24.50 s)

`python3 -I docs/rover-cell-line-j/phases.py rover_cell/plans/rover_cell_line_k.json --stop 2 4`

| Arm | Moving, working | Holding | Idle | Busy with holding |
|---|---|---|---|---|
| rail_arm_0 / _1 | 12.15 / 10.30 s | 7.71 / 7.73 s | 5.60 / 7.43 s | 78 / 71 % |
| nut_arm_0 / _1 | 9.39 / 9.34 s | — | 16.07 / 16.12 s | 37 / 37 % |
| module_arm_a | 16.28 s | 4.10 s | 5.08 s | 80 % |
| module_arm_b | 15.45 s | 4.09 s | 5.92 s | 77 % |
| rivet arms (4) | 9.83-9.86 s | — | 15.60-15.63 s | 39 % |

What binds now is the chain through place 1, not a hold. module_arm_b sets at place 0
(336.81-339.81 s); module_arm_a's set at place 1 starts only after it (340.16-343.16 s: two
adjacent places cannot set at once). Place 1's tack rivets follow (344.25-347.25 s), then its
finish rivets on the shared rail, which wait 1.0 s for place 0's finish there (rivet_arm_0a,
345.37-348.37 s) and end 352.73 s; the index starts at 352.97 s, when they have retreated. The
module arms are idle 5-6 s a stop (J: 1.5-2.2 s), the rivet arms 61 %.

## Physics (`bazel run //physics:run_physics -- rover_cell_line_k --bay 0 --write`)

| | at 9 | at 8 |
|---|---|---|
| steps run / infeasible | 131 / 0 | 117 / 0 |
| physics_share | 0.9016 | 0.8735 |
| worst motor ratio KR 210 / KR 20 / KR 10 | 0.9689 / 0.8737 / 0.9042 | 0.9689 / 0.8737 / 0.9042 |
| clipped (1.0) | 0 | 0 |

The rivet arms' worst is 0.8630. physics_share is below J's (0.918 / 0.907): process dwells are not
counted, and the finish rivets now end the stops.

## Mixed runs (`THREADS=1 docs/rover-cell-line-mixed/run_mixed.sh rover_cell_line_k`)

Both runs exit 0: planned and verified with 0 verify faults (the bay joins retry 0.5 s at a
time, as J's do: 12 and 9 retries). `docs/rover-cell-line-mixed/rover_cell_line_k_*.txt`; about
17 minutes each at one thread.

| | K | J |
|---|---|---|
| six bays 9,9,9,8,8,8, s a module | 15.22 (776.07 s) | 15.11 (770.54 s) |
| six bays 8,8,8,9,9,9, s a module | 15.30 (780.31 s) | 15.34 (782.19 s) |
| changeover 9 → 8 / 8 → 9 | +6.51 / −4.51 s | +7.10 / −8.55 s |
| least clearance / arm to arm | 0.0528 / 0.0534 m | 0.0530 / 0.0530 m |
| least joint margin | 8.65 deg | 5.00 deg |

## Other spans: the placement unmoved (pose screen)

The reach, clearance and approach rows of K with `line.rail.rivet_span_m` changed (the rail made
1.46 m long for 1,400 mm), every arm where it stands at 790 mm:

| span | rows | failing |
|---|---|---|
| 400 mm | 674 | 0 |
| 790 mm (the full check) | 951 | 0 |
| 1,400 mm | 674 | 0 |

With `rivet_arm_0a` at 1.50 m out (the first placement), 24 rows failed at 400 mm: its forearm
(link 3) 28.7 mm from the module's laminate at holes 0 and 2, under the 50 mm limit; at 1.40 m,
as the other three, none fails. The transport, gap and rover rows were not run at 400 or 1,400 mm.

## Can a smaller arm reach? KR 10 R1100-2

`make_line_k.py --model kr10`: four KR 10 R1100-2 (55 kg) at 1.08 m out on 0.53 m pedestals
(base 0.90 m up, 60 kg), at each place's middle, each reaching both of its holes forward,
elbow down, at A1 ±38.7° (horizontal reach to a hole 0.85 m of the arm's 1.10 m). **It reaches
and clears: 947 of 951 check rows pass, and 0 of 674 pose rows fail at 400 mm and at 1,400 mm.**
The four rows that fail are the load rows: the 8.0 kg rivet head against the KR 10 R1100-2's rated
payload of **5.0 kg** (`arm/arm_catalog.h`; centre of mass 0.102 m along the flange's axis, rated to
0.260 m). KUKA allows up to 11.1 kg at reduced load centres; the catalogue's reading of the
payload diagram gives the 6 kg curve ending on the axis at 245 mm and the 10.5 kg curve at 75 mm,
so whether 8 kg at 102 mm is allowed lies between two curves we have not read. The planner refuses a layout
with a failing row, so the KR 10 line was not planned or scored. Its mass in transit would be
6,664 kg (1,160 kg under K's). What would settle it: KUKA.Load for 8 kg at Lz 102 mm, or a rivet
head of 5 kg or less (the GAV HF gun is ~7 kg; 282).

## Close-up

[`module.gif`](module.gif), shown in the top README: module 2 at stop 3 of bay 0, the committed plan
played at real time (`viewer_layout --play`, not physics), from its take to the end of its finish
rivets. With Xvfb on :7 (`library/pictures-and-recordings.md`):

```
tools/video/play_gif.sh rover_cell_line_k docs/rover-cell-line-k/module.gif 960x600 1 46.0 65.2 64 \
    --lookat 0.0,-0.86,1.6 --distance 4.0 --azimuth 215 --elevation 2
# the same window and camera as a video (1,280 px, 30 frames a second), which the landing page shows
tools/video/play_mp4.sh rover_cell_line_k docs/rover-cell-line-k/module.mp4 1920x1200 1 46.0 65.2 1280 \
    --lookat 0.0,-0.86,1.6 --distance 4.0 --azimuth 215 --elevation 2
```

10 frames a second, 64 colours, 720 px wide: 1,529,191 bytes.

## Not done

- Place 1's finish rivets wait 1.0 s a stop for place 0's on the shared rail; letting place 1
  finish first, or starting a tack's move during the module's swing (J's "not done"), would take
  up to about 1-2 s a stop off the chain above.
- No physics of a rivet: the released module lies on its rails by friction.
