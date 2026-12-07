# The tracks at their makers' published figures (task 255): not registered

**Nothing is registered. v42 (`rover_cell_v14` / `_m8`) stays chosen.**

The task's layout gives every arm's track Güdel's published figures. It gains **2.46 s a module on
seed 1 and 2.47 on seed 2**, and passes every planner gate. But physics cannot follow it: bay 0 has
**10 of 177 steps infeasible at 9 and 9 of 160 at 8** (v42: 0 and 0).

ABB's fallback fails as well (3 of 177 at 9). So do the two other mixes of published figures tried
here. In every one that fails, the cause is the KR 20 and KR 10 tracks. Only the layout that leaves
those tracks as they are passes physics: Güdel TMF-3 under the two KR 210s, 0 infeasible at both
types. It gains 0.66 s a module on seed 1 and loses 0.03 on seed 2, below R4's 0.5 s on both seeds.

What lands:

- the per-track force limit and carriage mass (R1): `track.force_n` and `track.carriage_kg` in
  `layout/layout_parts.h`, read by `layout/layout_read.cc`, built by `layout/layout_model.cc`;
- `plan_layout`'s exit status on an untimed move (R6);
- a per-track table in `run_physics`'s text output;
- `make_tracks.py` and these figures.

## The layouts

`make_tracks.py` writes each one from `rover_cell_v14`, with the same name `rover_cell_v15` (then
`make_m8.py rover_cell_v15`). The variant is chosen by an argument:

| layout | KR 210 tracks (module_arm, module_arm_a) | KR 20 / KR 10 tracks (pin_arm_a, _b, _c, bolt_arm) |
|---|---|---|
| v42 (base) | ours: 1.5 m/s, 1.5 m/s², carriage 800 kg, 6,000 N | ours: 1.5 m/s, 2.0 m/s², carriage 30-55 kg, 6,000 N |
| **Güdel** (R2) | TMF-3: 2.5 m/s, 3.0 m/s², carriage 380 kg, 10,545 N | TMF-1: 3.0 m/s, 8.0 m/s², carriage 78 kg, 4,350 N |
| `abb` (R3 fallback) | IRBT 6004: 1.6 m/s, 2.0 m/s²; Güdel's carriage and force | IRBT 2005 (< 600 kg): 2.0 m/s, 4.0 m/s²; Güdel's carriage and force |
| `hybrid` | TMF-3 | IRBT 2005: 2.0 m/s, 4.0 m/s²; TMF-1's carriage and force |
| `heavy` | TMF-3 | TMF-1 at a 12,000 N robot: 2.0 m/s, 3.0 m/s²; TMF-1's carriage and force |
| `big` ("KR 210 only") | TMF-3 | ours, as v42 |

- **Drive force:** 71.6 Nm × 2π / 0.04266 m = **10,545 N** for TMF-3. For TMF-1 it is **4,350 N**,
  run 249's reading. Neither is raised.
- **Masses:** `carriage_kg` is the maker's carriage. The beam keeps our half of the old
  `mass_kg`, and `mass_kg` is beam plus carriage. Mass in transit is 6,693 kg on v42, 6,015 kg on
  Güdel and 5,853 kg on KR 210 only, against a limit of 13,608 kg.
- Every vendor track carries `basis` `vendor` and its source string.

## R2: plans (three bays each, `plan_layout --seed N --threads 4`)

| layout | seed | cycle_s at 9 | cycle_s at 8 | mix (s a module) | Δ mix vs v42 |
|---|---|---|---|---|---|
| v42 | 1 | 390.81 | 354.86 | 43.86 | — |
| v42 | 2 | 390.09 | 355.12 | 43.84 | — |
| **Güdel** | 1 | 366.93 | 336.89 | **41.40** | **−2.46** |
| **Güdel** | 2 | 366.52 | 336.68 | **41.37** | **−2.47** |
| KR 210 only | 1 | 383.60 | 350.84 | 43.20 | −0.66 |
| KR 210 only | 2 | 391.48 | 354.26 | 43.87 | +0.03 |
| hybrid | 1 | 373.35 (−17.46) | not planned | | |
| ABB | 1 | 376.34 (−14.47) | not planned | | |
| heavy | 1 | 377.89 (−12.92) | not planned | | |

- Every plan is complete with 0 faults, clearance 0.0500 m and joint margin 6.00°.
- The fallbacks were planned at 9, seed 1 only, because each failed physics there (R3).
- Summaries: `plans/`.

Scorecards on the seed-1 plans and the mixed run (`scores/`; bays 9,9,9,8,8,8,9). Every gate passes
in both layouts:

| figure | v42 | Güdel | KR 210 only |
|---|---|---|---|
| changeover 9→8 / 8→9 (s) | −2.40 / −1.63 | −1.95 / −2.28 | −0.33 / +3.97 |
| `assumed_s` at 9 / 8 (critical, all assumed) | 194.92 / 173.13 | 195.27 / 184.42 | 199.51 / 181.34 |
| torque gate, worst | pin_arm_b j2 0.8900 / 0.90 | pin_arm_b j2 0.8900 / 0.90 | pin_arm_b j2 0.8900 / 0.90 |
| torque, KR 210 / KR 10 | 0.8699 / 0.8879 | 0.8696 / 0.8888 | 0.8696 / 0.8879 |
| least clearance / work clearance (m) | 0.0500 / 0.0187 | 0.0500 / 0.0187 | 0.0500 / 0.0187 |
| arm to arm (m), 9 / 8 | 0.0546 / 0.0534 | 0.0533 / 0.0533 | 0.0535 / 0.0537 |
| joint margin | 6.00° | 6.00° | 6.00° |

The Güdel layout passes the inverse-dynamics torque gate (KR 20 0.8900 ≤ 0.90). Physics still clips:
the gate's physics-safe limits (227) were measured at our track figures and do not carry over to these.

## R3: physics, bay 0 (`run_physics <name> --bay 0`, seed-1 plans)

Each track's peak servo force against its limit, then its peak following error. The figures are
over every segment run: the module and rail takes and sets, and every arm chain. The table is the
new last-but-two block of `run_physics`'s text (`physics/`).

| layout, type | infeasible | physics_share | least clearance (m) | module_arm | module_arm_a | pin_arm_a | pin_arm_b | pin_arm_c | bolt_arm |
|---|---|---|---|---|---|---|---|---|---|
| v42, 9 | 0 of 177 | 0.8082 | 0.050014 | 4,721 / 6,000 = 0.787; 0.19 mm | 5,220 / 6,000 = 0.870; 0.07 mm | 1,522 / 6,000 = 0.254; 0.35 mm | 1,663 / 6,000 = 0.277; 0.40 mm | 1,342 / 6,000 = 0.224; 0.43 mm | 728 / 6,000 = 0.121; 0.28 mm |
| **Güdel, 9** | **10 of 177** | 0.7615 | 0.050019 | 6,530 / 10,545 = 0.619; 0.36 mm | 6,173 / 10,545 = 0.585; 0.07 mm | 4,350 / 4,350 = **1.000**; 1.02 mm | 4,350 / 4,350 = **1.000**; 1.10 mm | 4,350 / 4,350 = **1.000**; 1.17 mm | 2,198 / 4,350 = 0.505; 0.37 mm |
| **Güdel, 8** | **9 of 160** | 0.7907 | 0.050019 | 6,530 / 10,545 = 0.619; 0.36 mm | 6,000 / 10,545 = 0.569; 0.07 mm | 4,350 / 4,350 = **1.000**; 1.02 mm | 4,350 / 4,350 = **1.000**; 1.12 mm | 4,350 / 4,350 = **1.000**; 1.15 mm | 2,723 / 4,350 = 0.626; 1.13 mm |
| ABB, 9 | 3 of 177 | 0.7939 | 0.050019 | 4,915 / 10,545 = 0.466; 0.27 mm | 5,556 / 10,545 = 0.527; 0.07 mm | 2,450 / 4,350 = 0.563; 0.56 mm | 2,492 / 4,350 = 0.573; 0.65 mm | 2,344 / 4,350 = 0.539; 0.69 mm | 1,100 / 4,350 = 0.253; 0.37 mm |
| hybrid, 9 | 3 of 177 | 0.7930 | 0.050019 | as Güdel | as Güdel | as ABB | as ABB | as ABB | as ABB |
| heavy, 9 | 3 of 177 | 0.7986 | 0.050019 | as Güdel | as Güdel | 1,940 / 4,350 = 0.446; 0.47 mm | 2,247 / 4,350 = 0.517; 0.52 mm | 2,052 / 4,350 = 0.472; 0.56 mm | 959 / 4,350 = 0.221; 0.37 mm |
| **KR 210 only, 9** | **0 of 177** | 0.8066 | 0.050014 | 6,530 / 10,545 = 0.619; 0.36 mm | 6,173 / 10,545 = 0.585; 0.07 mm | as v42 | as v42 | as v42 | as v42 |
| **KR 210 only, 8** | **0 of 160** | 0.8332 | 0.050014 | 6,530 / 10,545 = 0.619; 0.36 mm | 6,000 / 10,545 = 0.569; 0.07 mm | 1,195 / 6,000 = 0.199; 0.33 mm | 1,402 / 6,000 = 0.234; 0.40 mm | 1,397 / 6,000 = 0.233; 0.40 mm | 728 / 6,000 = 0.121; 0.37 mm |

v42's `physics_share` at 8 is 0.8400 (248). Its track table at 8 was not run.

**What fails.**

- **Güdel:** seven "back to wait" moves of the three KR 20s hold their tracks at TMF-1's 4,350 N
  (steps 64, 68, 123, 126, 179, 180 and 183 at 9). The other three steps fail in every variant with
  new small-arm tracks: pin_arm_b's joint 1 on steps 35 and 36 (take a pin magazine, locate 2/0),
  and bolt_arm's joint 2 on step 66 (back to wait).
- **ABB, hybrid and heavy:** the tracks stay at 0.45-0.57 of their limit, but those three steps
  still fail. Their accelerations are 4, 4 and 3 m/s².
- **v42:** the same three steps read 0.9644, 0.9810 and 0.9244. KR 210 only leaves the small arms'
  tracks as v42's and reads exactly those figures again.

So the KR 20 and KR 10 tracks tip these joints over. The cause is not the size of the acceleration:
3, 4 and 8 m/s² all fail, and step 35's planned time is 7.059 s in each. What the failing variants
share is the 78 kg carriage, the 4,350 N limit and speeds of 2.0 m/s or more. That was not separated
further (below).

**The KR 210 tracks pass at Güdel's figures:** at most 6,530 N against TMF-3's 10,545 N (0.62),
and at most 0.36 mm of following error. At 3 m/s² they need more than the old 6 kN, as the task
expected. No servo gain was changed.

## R4

Güdel, ABB, hybrid and heavy all fail physics. KR 210 only passes, but gains −0.66 / +0.03 s a
module on seeds 1 and 2, not ≥ 0.5 on both. **Nothing is registered**, and v42 stays chosen.

## R1: the field, and byte-identity

- `track.force_n` is the drive's force limit, in N. It sets the servo's `forcerange`, which the
  physics servo, the torque gate (`ArmDynamics`) and the planner's TOPP track row all read.
- `track.carriage_kg` is the carriage's own mass; the beam carries `mass_kg` less it.
- Absent, they are 6,000 N and half of `mass_kg`: the same model text, byte for byte. The test is
  `Physics.ATracksForceAndCarriageMassAreItsOwn` (`layout/layout_model_physics_test.cc`).
- v42's three-bay plan, re-planned with this code at seed 1, is byte-identical to the committed
  `rover_cell/plans/rover_cell_v14.json` (`cmp`). Its physics run reproduces 0 of 177 and
  `physics_share` 0.808212 (`physics/v42_9.txt`).
- The chosen version's replay tests (`plan_replay_staged_test`, `plan_replay_committed_test`) and
  card tests pass unchanged.

## R6

`plan_layout` exits 1 when a move or leg "cannot be timed". Before, such a fault left the plan
complete and the exit 0 (240). The check is `PlanExitStatus` (`layout/layout_plan.h`), and the test
is `layout/plan_exit_test.cc`.

## Next

- **Separate the KR 20 / KR 10 failure** (one plan and one physics run each, about 20 min): (a)
  TMF-1's carriage and force at our speed and acceleration; (b) our carriage and 6 kN at IRBT 2005's
  figures. If (a) passes, the cause is speed or acceleration through the servo; if it fails, it is
  the carriage or the force.
- **Raise the thin joint margins:** pin_arm_b j1 at 0.981 and bolt_arm j2 at 0.924 in v42 physics
  leave no room for faster small-arm tracks.
- **Re-measure the torque gate's physics excess (220/227) at vendor track figures.** It is the gate
  that let the Güdel plan through.

## Reproduce

```
python3 -I docs/rover-cell-tracks/make_tracks.py rover_cell_v15 [abb|hybrid|heavy|big]
python3 -I rover_cell/bay_count/make_m8.py rover_cell_v15
cd bazel-bin/layout/plan_layout.runfiles/_main
LAYOUT_DIR=<repo>/rover_cell/layouts ../../plan_layout rover_cell_v15 --seed 1 --threads 4 --summary --out P.json
../../plan_layout rover_cell_v15 --bays 9,9,9,8,8,8,9 --seed 1 --threads 4 --summary --out MIX.json
cd ../../../physics/run_physics.runfiles/_main
LAYOUT_DIR=... PLAN_DIR=<dir holding rover_cell_v15.json> ../../run_physics rover_cell_v15 --bay 0
```

Timings, on 4 cores, one at a time: a three-bay plan took 635-999 s, a mixed run of seven bays
about 1,100 s, and physics on bay 0 392-472 s.
