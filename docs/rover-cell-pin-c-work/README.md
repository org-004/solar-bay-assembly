# pin_arm_c locating and pinning on v41, priced by re-plan (task 244)

v41 (`rover_cell_v13`, 414.51 s at 9) and its twin `rover_cell_v13_m8` (377.11 s at 8): **46.57 s a
module** on the mix (seed 2 46.62). Run 242 (`docs/rover-cell-pin-floor/`) bounded what pin_arm_c
locating and pinning could take behind v41's module sets: −13.72 s at 9 and −10.57 s at 8 at bay 0, at
most **−1.43 s a module**. This directory gives pin_arm_c locate and pin work in the layout's `work`
rows (layout data only) and re-plans on main (f0e815b; no planner change since 3bb4d61, and v41's seed-1
plans re-plan byte-identical to the committed ones; f's seed-1 plan at 9 re-plans step-identical on b18f425,
after 222's opt-in planner fields landed). Nothing was registered and no file outside this
directory changed.

**Result.** The best candidate, **`rover_cell_v13_f`** (pin_arm_c locates and pins 4/3, 8/1 and 8/3,
which it already swages), plans **46.23 / 46.55 s a module on seeds 1 / 2: −0.34 / −0.07** against v41
on the same seeds (mean −0.21, inside the ~0.2 s seed noise). All of its gain is in stage 3 at 9 modules
(module 8's holes): −5.0 / −4.7 s at bay 0, 73 % / 68 % of 242's −6.89 s bound for that stage. At 8 the
stage-3 module is gone, so f gains nothing there (−0.11 / +2.26 s). In stages 1 and 2 no split the planner
completes gains: every one lost 0.7 to 4.6 s. The task's dead-end test (under 0.3 s a module on **both** seeds)
is met on seed 2 and missed on seed 1 by 0.04 s. Read as a whole, **the split is not worth a registration of
its own**. If a registration carries it anyway, take stage 3 only (below).

## Commands

From the repository's root. One planner or checker at a time (6.4 GB slot; three pin arms).

```sh
D=docs/rover-cell-pin-c-work
python3 -I $D/make_candidates.py                  # writes every candidate, its twin (make_m8.py) and R6's probes
bazel build --config=agent //layout:plan_layout //layout:check_layout //layout:score_layout //physics:run_physics
cp -rL bazel-bin/layout/plan_layout.runfiles /tmp/plan && cp -L bazel-bin/layout/plan_layout /tmp/plan/
mkdir -p /tmp/lay && cp rover_cell/layouts/*.json $D/*.json /tmp/lay/

# The best candidate at 9 modules, three bays, seed 1 (~11 min on 4 cores), and its cycle_s:
(cd /tmp/plan/_main && LAYOUT_DIR=/tmp/lay ../plan_layout rover_cell_v13_f --bays 3 --seed 1 \
   --threads 4 --summary --out /tmp/rover_cell_v13_f_b3_s1.json | grep -E "^(cycle_s|least_)")
python3 -I $D/analyze.py spans /tmp/rover_cell_v13_f_b3_s1.json   # cycle_s 408.87, stage spans, early swages
```

The same command plans each of the others (`--bays 1` for a bay-0 screen, `--seed 2`, `_m8` for 8
modules). To check a candidate: `(cd <check_layout runfiles>/_main && LAYOUT_DIR=/tmp/lay ../check_layout
<name>)`. AC3's table: `python3 -I $D/analyze.py mix <plans dir> rover_cell_v13 rover_cell_v13_f` over files
named `<name>[_m8]_b3_s<seed>.json`. R3: put f's seed-1 plans as `<tree>/rover_cell/plans/<name>.json`, then
from each runfiles' `_main`, with `LAYOUT_DIR=/tmp/lay PLAN_DIR=<tree>/rover_cell/plans
BUILD_WORKSPACE_DIRECTORY=<tree>`, run `../run_physics <name> --bay 0 --write` (~9-10 min each; two side by
side fit), and then `PHYSICS_DIR=<tree>/rover_cell/physics ../score_layout <name> --write` for `_m8` first and
then the 9-module layout (2-3 min each).

| file | what |
|---|---|
| `make_candidates.py` | Every candidate below from `rover_cell_v13.json`: the hole rows' points, `borrowed_last` off, title and summary; each twin by `rover_cell/bay_count/make_m8.py` unchanged; R6's three probe layouts (no twin). |
| `rover_cell_v13_<x>.json`, `rover_cell_v13_<x>_m8.json` | The candidates and their twins (`_probe_r6*`: R6's probes). |
| `analyze.py` | `spans` (cycle_s, stage spans, early swages from the work segments), `stage` (per stage and pin arm: work, moves, legs, waits by cause), `mix` (AC3's table). |
| `plans.md` | Every plan's spans, the faults of those that did not complete, every check and planner wall. |
| `results.md` | AC3's table and bay 0's per-stage breakdown of v41 and f at both types and seeds. |
| `gates.md` | R3: the gates, torque by arm, physics_share and the plan margins of v41 and f. |

## Why `borrowed_last` is off in every candidate

A module's owner is the arm that locates its hole 0. pin_arm_c had no pose at any hole 0 in the plan (242, R5),
so every locate-pin it takes is *lent*. With v41's `borrowed_last`, a lent pin is listed after the module
loop. The owner's swages then wait only for the owner's own last pin (`needs_of`, `layout/layout_plan.cc`),
so they start before the lent pin is in (run 212's flaw). The lent pin also waits for those swages. With the field off, each module's
steps are listed h0, h2, h3, h1 and then the swages, whichever arm works them, so every swage waits for the
module's last pin. On v41 the switch changes no arm's sequence (all of v41's lent steps are swages of a
module set after the arm's own). It does renumber the moves and so redraws their seeds: the control `v13_nb`
plans bay 0 at 149.6/114.1/130.7 s against v41's 149.8/114.0/127.6. Every complete plan here has **0 swages
before their module's last pin**, read from the work segments. Run 212's `screen.py` reads step spans, and
it flags v41's own committed plan (pin_arm_c's swage 1/3 step starts at its 42 s wait).

`make_m8.py` still makes sense with pin_arm_c locating. It reads a module's arm from hole 0's locate, so
every twin keeps v41's owners and order, except `e2_m8`: there pin_arm_a's share of stage 3 drops below
pin_arm_b's, and v7's rule flips stage 3 to 7, 6. That cost 28.9 s at bay 0. make_m8 refuses a twin whose
pin_arm_c locate row would be empty, so a split on module 8 alone (holes 33, 35) has no twin. That is why f also
moves 4/3.

## Candidates and screens (bay 0, 9 modules, seed 1; stage spans s)

| candidate | pin_arm_c locates and pins (+ swages moved to it) | check 9 / 8 | bay-0 stages | Δ vs control 149.6/114.1/130.7 | verdict |
|---|---|---|---|---|---|
| `nb` (control) | - (v41, `borrowed_last` off) | 1,056 / 983 pass | 149.6/114.1/130.7 | 0 | control |
| `c3` | every h3 it reaches: 7, 11, 19, 23, 27, 31, 35 (+ swage 11, 23) | pass / pass | blocked in stage 3 | stage 1 ≈ +2, stage 2 ≈ +4 (module ends) | pin_arm_c at 7/3 and pin_arm_b at 7/2 deadlock |
| `c31` | c3 and h1 of slots 1, 3: 5, 17, 25, 33 (+ swage 5, 17) | pass / pass | blocked in stage 3 | stage 1 ≈ +16 | same deadlock |
| `d1` | 7, 19, 33, 35 | pass / pass | 154.2/114.8/121.1 | +4.6/+0.7/**−9.6** | stage 3 only |
| `d2` | 11, 19, 23, 35 (+ swage 11, 23) | pass / pass | 152.1/116.4/136.7 | +2.5/+2.3/+6.0 | loses |
| `e2` | 25, 27, 33, 35 | pass / pass | 149.6/114.1/134.5 (8: 148.7/118.1/119.4) | 0/0/+3.8 (8: +28.9 at stage 3, order 7, 6) | loses |
| **`f`** | **19, 33, 35** | **1,058 / 985 pass** | 3 bays, below | stage 3 −5.0/−4.7 at bay 0 | **finalist** |
| `g` | f and 0/1, 0/3, 3/1, 3/3 (+ their swages) | pass / pass | not found | pin_arm_a 0/0→1/0 and 3/0→4/0 not found (640,000 iterations) | fails to plan |
| `g2` | as g, pin_arm_a keeps the swages | pass / pass | not found | pin_arm_a 3/0→4/0 not found | fails to plan |
| `g3` | f and 0/1, 0/3 | pass / pass | blocked in stage 1 | - | deadlock |

Only stage 3 at 9 gains, from module 8's holes (d1, f). A second three-bay finalist was not planned: no
other split completed and gained.

## AC3: three bays, seeds 1 and 2 (`analyze.py mix`)

| layout | seed | cycle_s at 9 | cycle_s at 8 | mix s a module | Δ9 | Δ8 | Δ mix |
|---|---:|---:|---:|---:|---:|---:|---:|
| v41 `rover_cell_v13` | 1 | 414.51 | 377.11 | 46.57 | 0 | 0 | 0 |
| v41 `rover_cell_v13` | 2 | 414.75 | 377.86 | 46.62 | 0 | 0 | 0 |
| `rover_cell_v13_f` | 1 | 408.87 | 377.00 | 46.23 | −5.64 | −0.11 | **−0.34** |
| `rover_cell_v13_f` | 2 | 411.27 | 380.11 | 46.55 | −3.47 | +2.26 | **−0.07** |

## R4: how much of 242's as-set bound f gets, bay 0 per stage (Δ f − v41, seeds 1 / 2)

| type, stage | 242 bound (as set) | f's Δ | share | what it loses to |
|---|---:|---:|---:|---|
| 9, 1 | −3.02 | −0.2 / +0.4 | 0 | f moves no stage-1 work. Splits that did (c3, d1, d2: 1/3, 2/3) lost 2-5 s: pin_arm_a waits 10.5-12.3 s after pin 1/0 "for pin_arm_b to pass" (its link 5 against pin_arm_b at module 2) in v41 and c3 alike, and pin_arm_c's lent step adds its move into the module's serial h0-h2-h3-h1 chain |
| 9, 2 | −3.82 | +1.0 / +2.1 | none (loses) | 4/3 by pin_arm_c: same chain and shared rail; kept only so the twin has a locate row |
| 9, 3 | −6.89 | **−5.0 / −4.7** | 73 % / 68 % | pin_arm_b's work 49 → 39 s, moves 22.4 → 17.4, legs 9.2 → 6.6; it now waits 15.1 s on pin_arm_c's 8/3 and 8/1 (hole order); pin_arm_c's moves +2.8 s, legs +1.0 s; pin_arm_a's wait for pin_arm_c to pass falls from 31.8 to 3.0 s (not on the path) |
| 9, Σ | −13.72 | −4.2 / −2.2 | 31 % / 16 % | |
| 8, 1 | −3.11 | −0.4 / −0.2 | 0 | no work moved |
| 8, 2 | −3.41 | +1.0 / +2.0 | none | 4/3, as at 9 |
| 8, 3 | −4.05 | −0.6 / +0.7 | 0 | module 8 is not built at 8; 6/x and 7/3 splits lose (e2) or deadlock (c3) |
| 8, Σ | −10.57 | 0.0 / +2.5 | 0 | |

Reach: in plans, pin_arm_a keeps all of slot 0 and hole 0 of slot 1 (its 40 s a stage). Giving pin_arm_c
slot 0's h1/h3 checks clean but does not plan (g, g2, g3).

## R3 and R5: gates, physics_share, margins (seed 1's plans; `gates.md`)

| figure | v41 at 9 | f at 9 | v41 at 8 | f at 8 | limit |
|---|---:|---:|---:|---:|---|
| check rows failed | 0 of 1,056 | 0 of 1,058 | 0 of 983 | 0 of 985 | 0 |
| least clearance (pin_arm_a at the pin nest, step 20) | 0.0500 | 0.0500 | 0.0500 | 0.0500 | ≥ 0.050 m |
| least work clearance | 0.0187 | 0.0187 | 0.0187 | 0.0187 | ≥ 0.015 m |
| least arm to arm (plan) | 0.0538 | 0.0539 | 0.0538 | 0.0534 | ≥ 0.050 m |
| least joint margin (plan) | 6.00 | 6.00 | 6.00 | 6.00 | ≥ 5.0° |
| torque pin_arm_b j2 / pin_arm_a j2 / pin_arm_c j2 | 0.8900 / 0.8899 / 0.8898 | 0.8900 / 0.8899 / 0.8898 | 0.8900 / 0.8899 / 0.8898 | 0.8900 / 0.8899 / 0.8898 | ≤ 0.90 (KR 20) |
| torque module_arm j1 / module_arm_a | 0.8700 / 0.8699 | 0.8700 / 0.8699 | 0.8700 / 0.8697 | 0.8700 / 0.8697 | ≤ 0.88 (KR 210) |
| torque bolt_arm j2 | 0.8879 | 0.8879 | 0.8879 | 0.8879 | ≤ 0.93 (KR 10) |
| physics_share | 0.8036 | **0.8087** | 0.8342 | **0.8232** | higher (pin_arm_a 57 of 58 steps in all four) |

Tightest margins of f: clearance 0.0000 m above 0.050 (step 20, as v41), torque 0.0100 under 0.90 (pin_arm_b
j2), arm to arm 3.4 mm at 8 (3.9 at 9), work clearance 3.7 mm, joint 1.0°. Seed-to-seed spread of f:
2.40 s at 9, 3.11 s at 8, 0.32 s a module on the mix (v41: 0.24, 0.75, 0.05).

## R6: pin_arm_a's exclusive holes and pin_arm_c's base (a note, not a geometry screen)

pin_arm_a's 40 s a stage that only it does in the plan: all four holes of slot 0 (modules 0 and 3) and h0 of
slot 1 (1/0, 4/0; 6/0 in stage 3). The probes give pin_arm_c those holes from **its present base and track**:

- `probe_r6` (all of them), `--checks reach` with `LAYOUT_CHECK_PROBE=pin_arm_c`: every locate is reached, joint
  margins 52.5-58.6° (one posture per module, track −2.35 to −1.15 m). The full check fails only the rover
  rows (across −100 mm, ±100 mm along; heading −1°): pin_arm_c at 0/0 is 0.021 m from the rover nominally and
  0.000 m with the rover 100 mm across; 1/0 loses its joint margin there.
- `probe_r6b` (h1, h3 of slot 0: 0/1, 0/3, 3/1, 3/3): **all 1,058 rows pass.** `probe_r6c` (h0, h2 of slot 0
  and h0 of slot 1): the same four rover rows fail.

So 242's "no pose at slot 0" came from the plan's existing poses, not from geometry. Slot 0's h1/h3 need no base
move at all. What stops them is the plan: pin_arm_a's moves between modules are not found once its
one-posture set changes (g, g2), or the schedule blocks (g3). h0/h2 and 1/0 fail only on rover tolerance at
the lane side. A small base move outward or along would be judged by those rover rows. It would not gain
anything until the planner issues above are solved.
