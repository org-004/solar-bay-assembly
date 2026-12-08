# Line I: line H without hold-downs, each rail held by its rail arm while its strap is bolted (task 303)

The owner's direction (2026-12-07): remove the rail station's two hold-downs; each rail arm holds
its own rail at its place while the nut arm under the tube bolts its strap, then lets go. Nothing
holds the tube but the rover, as on H. Line I is line H (v49, `docs/rover-cell-line-h/`, task 293)
with that change and a rail station arranged for it. It is v50, the chosen rover-cell version.

`python3 -I docs/rover-cell-line-i/make_line_i.py` writes `rover_cell/layouts/rover_cell_line_i.json`
(H from `make_line_h.py`, then the changes below); `python3 -I rover_cell/bay_count/make_m8.py
rover_cell_line_i` its twin of 8. `--supply one` gives screen (a) (H's magazine), `--no-swing-first`
drops the rule of the third change.

## What changed from H

- **No hold-downs** (`hold_down_0/1`, 60 kg each, gone: 120 kg less in transit; no `line.hold_down_s` or
  `hold_down_lift_m`). **`line.rails_held`** (`layout/layout_line.h`): the planner splits each
  `rail_set` into the set (move, approach, work) and a release block (the retreat) that waits for
  the end of its rail's `strap_bolt` work; the arm waits at its work pose between them, gripping
  the rail (a wait segment of the set's step, its pairs the work's: `WaitAtItsWork`). No step has
  hold-down seconds: rail_set 3.0 s, strap_bolt 6.0 s of work, as the rows say.
- **Two-lane rail magazine** (stock field `pick_offsets`, `layout/layout_parts.h`, `PickOf`): rail
  k is picked in lane k % 2. The lanes stand behind each rail arm on its far side from the other
  (y 0.700 and 2.156, 0.30 m wide, 0.95 m long), so both arms take at once and each swings away
  from the other (run 297's collision of the two swings does not arise).
- **Rail sets after the module swing** (`line.held_after_swing`, `HeldRailSetAfter` in
  `layout/layout_ways.h`): module_arm_b swings its module over the rail station (G's swap), and a
  rail held there, or its nut arm bolting under it, stands in that swing for ~11 s a stop. Each
  rail set of a stop waits for the start of the stop's first module set (place 0's), then for the
  swing to pass. Without it the bays after the first lost 5-10 s a stop waiting either way.
- Physics (`physics/physics_run.cc`): under `rails_held` the gripper's weld holds the rail until
  the end of the wait, and a pair near by design touching by less than 1 µm counts as touching
  (H's rail 8 finding; every held rail now meets the opened jaws so when it settles).

## Screens, one bay of 9 planned (H 149.41 s)

| Variant | One bay of 9 | Three bays, cycle_s |
|---|---|---|
| H (v49), hold-downs | 149.41 s | 137.03 s |
| (a) hold-downs removed, rails held, nothing else (`--supply one`) | 189.74 s (+40.33) | not planned |
| (b) (a) + two-lane magazine, takes during the index | 140.33 s (−9.08) | 145.07 s |
| (b) + rail_arm_0's sets after the module swing | 140.33 s | 132.28 s |
| **(b) + both rail arms' sets after the swing (I)** | **140.33 s (−9.08)** | **130.03 s (−7.00)** |
| H's hold-downs kept, with the two-lane magazine (reference) | 135.05 s | not planned |

What holding cost: against the same two-lane supply, holding each rail through its bolt costs
5.28 s on one bay of 9 (140.33 against 135.05). On H's single magazine it cost 40.33 s: there the
rail arms take in turn from one magazine between them, and rail_arm_0's swing with its rail
passes rail_arm_1 while that arm holds its rail (7.75 s waits a stop). The two lanes recover
14.36 s of the bay against H's supply; net, I is 9.08 s a bay of 9 faster than H alone and 7.00 s
a bay over three bays back to back.

## Figures (committed plans, `bazel run //layout:score_layout -- rover_cell_line_i`)

| | at 9 | at 8 | mix (s a module) |
|---|---|---|---|
| Line I (v50) | 130.03 s | 122.47 s | **14.85** |
| Line H (v49) | 137.03 s | 136.85 s | 16.11 |

One bay alone 140.33 s at 9, 138.22 s at 8. Gates at both types: 0 check rows fail (735 at 9),
least clearance 0.0531 m (module_arm_b's gripper plate to rail 2's top), work 0.030 m, 5,692 kg
in transit, torque 0.8700 of 0.88 (module arms), KR 20 0.8851 of 0.90 (rail_arm_1 A2), KR 10
0.9112 of 0.93 (nut arms A2). Bound 82.00 s a bay at both types (`s_per_module_bound` 9.65): the
bound has no hold-down seconds and does not chain the hold.

## The steady stop (bay 2 at 9, stop 4, 313.91-337.81 s, 23.90 s)

The index is 3.63 s of it (15 %). Busy share counts moving and working; holding is the wait at
the work pose gripping the rail.

| Arm | Moving, working | Holding its rail | Idle | Busy with holding |
|---|---|---|---|---|
| rail_arm_0 | 12.59 s | 7.60 s | 3.71 s | 84 % |
| rail_arm_1 | 10.30 s | 7.64 s | 5.96 s | 75 % |
| nut_arm_0 | 9.23 s | — | 14.67 s | 39 % |
| nut_arm_1 | 9.55 s | — | 14.35 s | 40 % |
| module_arm_a | 19.40 s | — | 4.50 s | 81 % |
| module_arm_b | 19.40 s | — | 4.50 s | 81 % |

What binds: the module station. module_arm_a's set at place 1 ends (retreat 337.81 s) exactly as
the next index starts, after 4.50 s waiting for module_arm_b to pass; module_arm_b's swing back
waits 4.50 s for nut_arm_0 (bolting under rail 6, held by rail_arm_0) to pass. The rail station
ends a stop with ~0.2 s to spare (rail_arm_0 back at its wait pose 337.96 s, during the index).
On H the rail side bound (rail_arm_1 taking 5 s after rail_arm_0 from the one magazine). Stops
over bay 2: 20.65, 25.67, 23.91, 23.93 s (H 23.97, 26.72, 23.54, 23.84); the first stop and the
first index come sooner (both rails taken at once).

## Physics (`bazel run //physics:run_physics -- rover_cell_line_i --bay 0 --write`)

| | at 9 | at 8 |
|---|---|---|
| steps run / not counting | 77 / 0 | 69 / 0 |
| physics_share | 0.9396 (131.85 of 140.33 s) | 0.9387 (129.75 of 138.22 s) |
| worst motor ratio KR 210 / KR 20 / KR 10 | 0.9886 / 0.8737 / 0.9042 | 0.9689 / 0.8737 / 0.9042 |
| clipped (1.0) | 0 | 0 |

The rail held through the bolt: the harness holds the rail by the gripper's weld at its set pose
through the wait, but it has no strap and no bolt force (fastenings are not in physics), so it
cannot show what the strap's clamp does to a held rail; run 265 found the clamp turns rails back
≤ 0.12° (`library/parts.md`). After release, the 19 rails of both types settle within 0.0028 mm
along the tube (limit 7.3 mm; tab play 2.606 mm), 0.0104 mm across (0.928) and 0.166° round
(0.858°). Not counted: the strap-bolt and process dwells (8.48 s).

## Mixed runs (`docs/rover-cell-line-mixed/run_mixed.sh rover_cell_line_i`)

`docs/rover-cell-line-mixed/run_mixed.sh rover_cell_line_i` exits 0: both runs planned and verified,
0 verify faults (`docs/rover-cell-line-mixed/rover_cell_line_i_*.txt`, `six.py`).

| | I | H |
|---|---|---|
| six bays 9,9,9,8,8,8, s a module | 14.38 (733.49 s) | 15.58 |
| six bays 8,8,8,9,9,9, s a module | 14.59 (743.87 s) | 16.30 |
| changeover 9 → 8 / 8 → 9 | +6.25 / −7.88 s | +5.58 / +1.11 s |

The 8,8,8,9,9,9 run first failed to verify: bay 4's module_arm_b swung its last module over bay 5's
tube, just in at the rail station (33.5 mm into it). The join now puts a later bay off whole when
the bay before's arms meet its tube (`LineTubeBay`, `layout/layout_bays_plan.cc`; see
`docs/rover-cell-line-mixed/README.md`).

## Close-up

[`rails.gif`](rails.gif): rails 4 and 5 at stop 3 of bay 0, the committed plan played at real time
(not physics), from the rail takes during the index to the rail arms back at their wait poses:

```
tools/video/play_gif.sh rover_cell_line_i docs/rover-cell-line-i/rails.gif 960x600 1 42.0 64.6 64 \
    --lookat 0.2,1.43,1.95 --distance 2.8 --azimuth 160 --elevation -12
```

10 frames a second, 64 colours, 720 px wide: 2,100,796 bytes. The module station is H's: its
close-up stays `docs/rover-cell-line-h/module.gif`.
