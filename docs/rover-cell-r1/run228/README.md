# Task 228: physics plays legs on a smooth reference; the torque limits measured again on v40

Run 223 found that physics played a leg (approach or retreat) piecewise-linearly through
its ~25 joint-space waypoints and differentiated that reference every 0.5 ms tick, so the
reference acceleration swung between about 1.7 and 5.5 rad/s^2 every ~11 ms; v40's bolt arm
read j2 1.0000 on its strap-bolt steps. Since this task physics plays each leg on a cubic
spline through the same waypoints at the same instants (`layout/layout_leg_spline.h`,
`SmoothReference`, used by `physics/physics_arm.cc` and `physics/physics_run.cc`). Moves were
already smooth: `Trajectory` (`arm/path_timing.h`) is jerk-limited. No plan changes: the
planner, the verifier and the torque gate still read `ConfigAt`.

## Files

- `physics_rover_cell_v12{,_m8}.txt`: `run_physics -- <name> --bay 0 --write` at the new
  reference, vendor limits (the committed `rover_cell/physics/<name>.json`).
- `lifted_smooth_rover_cell_v12{,_m8}.json`: `run_physics -- <name> --bay 0 --json` at the new
  reference with every model's servo `forcerange` four times the committed one (`lift.py`,
  KR 210 included; task 220 lifted only the KR 20 and KR 10). `lifted_linear_*`: the same on
  main 42b9c18 (the old reference), for comparison.
- `torque_steps_rover_cell_v12{,_m8}.jsonl`: `torque_steps -- <name> --bay 0`, inverse dynamics
  as the gate reads it; `torque_steps_smooth_legs_*`: the same with `--smooth-legs` (legs on
  physics' reference; opt-in, the gate does not use it).
- `offset.py`: task 220's `offset.py` with `--all-arms` (every arm's figures multiplied back).

```
python3 -I docs/rover-cell-r1/run228/offset.py docs/rover-cell-r1/run228/lifted_smooth_rover_cell_v12.json \
    docs/rover-cell-r1/run228/torque_steps_rover_cell_v12.jsonl --lifted 4 --all-arms
```

## The reference (R1)

`//physics:physics_reference_test`, every leg of v40's committed three-bay plans (684 at 9,
612 at 8): at every waypoint the smooth reference equals `ConfigAt` within 1e-9 rad at the
same instant; the largest change of the reference acceleration (1 ms central differences)
from one 0.5 ms tick to the next, the leg's first and last millisecond left out (the leg
law's own start and stop), is **0.0296** rad/s^2 (bolt_arm, a strap bolt's retreat) against
a bound of 0.1; piecewise-linear it is 4.04.

## Physics at vendor limits (R2)

| | v40 before (223) | v40 after | v40_m8 before | v40_m8 after |
|---|---|---|---|---|
| steps infeasible | 9 of 173 | **1 of 173** | 8 of 156 | **1 of 156** |
| physics_share | 0.8044 | 0.8044 | 0.8086 | 0.8086 |
| bolt_arm worst motor | 1.0000 j2 (step 12) | 0.9327 j1 (178) | 1.0000 j2 | 0.8373 j3 (11) |

The one step left in both: step 17 (pin_arm_a takes a pin magazine), clearance 0.049981 m
against 0.050 m: the plan itself is at 0.0500 m there and the servo's 0.02 mm of lag takes the
rest (223). physics_share does not move: the strap-bolt steps' seconds were already counted
under other arms' steps that run at the same time (the share counts the union of spans).

The strap-bolt steps, bolt_arm j2 (v40; the twin's steps read the same):

| step | physics before | after | lifted before (x4) | lifted after | inverse dynamics, gate | with smooth legs |
|---|---|---|---|---|---|---|
| 12, 13, 73, 129 | 1.0000 | 0.5060 | 1.0044 | 0.5060 | 0.7764 | 0.4973 |
| 14 | 1.0000 | 0.5060 | 1.0148 | 0.5060 | 0.7767 | 0.4973 |
| 71 | 1.0000 | 0.5060 | 1.0100 | 0.5060 | 0.7764 | 0.4973 |
| 72 | 1.0000 | 0.5060 | 1.0040 | 0.5060 | 0.7767 | 0.4973 |
| 128 | 1.0000 | 0.5060 | 1.0216 | 0.5060 | 0.7764 | 0.4973 |

## The excess, every arm unclipped (R3)

Largest excess of physics over inverse dynamics (the gate's), seam allowed, no step clipped:

| model | v40 | v40_m8 | limit | was (220, v11) |
|---|---|---|---|---|
| KR 210 | +0.0783 (module_arm j1, step 59: 0.9748 - 0.8965) | +0.0783 | **0.92** | 0.92 (+0.0781) |
| KR 20 | +0.1029 (pin_arm_b j2, step 32: 0.9604 - 0.8575) | +0.1029 | **0.89** | 0.87 (+0.1281) |
| KR 10 | +0.0914 (bolt_arm j1, step 178 back to wait: 0.9328 - 0.8414) | +0.0598 (track) | **0.90** | 0.86 (+0.1388) |

At the old reference the same runs give KR 10 +0.2452 (bolt_arm j2, step 128: 1.0216 -
0.7764), limit 0.75: the artefact, not the arm. Against inverse dynamics with smooth legs the
excess is +0.1026 (KR 20) and the same elsewhere: the same limits.

The excess is roughly proportional to load (physics / inverse dynamics 1.12 on pin_arm_b j2,
1.11 on bolt_arm j1): a plan at the new limit would read about 0.997 (KR 20) and 0.998 (KR
10) in physics, under 1.0 by little. Proportional limits (1 / 1.12, 1 / 1.109) round down to
the same 0.89 and 0.90.

## The gate (R4, R5)

`layout/scorecard_torque.h`: KR 20 0.87 -> 0.89, KR 10 0.86 -> 0.90, KR 210 0.92 kept. v40
passes at both types: worst module_arm_a 0.9000 / 0.92 (m8 0.8999), pin_arm_a 0.8597 / 0.89,
bolt_arm 0.8414 / 0.90 (m8 0.7779). Unused timing headroom of v40: KR 20 timed at 0.86
against 0.89 (0.03), KR 10 at 0.85 against 0.90 (0.05). Every other registered version still
fails.

Inverse dynamics with smooth legs (`torque_steps --smooth-legs`) against the gate's reading,
each arm's worst over bay 0: KR 210 0.8999 -> 0.8996, KR 20 0.8597 -> 0.8602, KR 10 0.8414 ->
0.8414 (m8 alike): under 0.001 of a limit, so the gate and the planner keep `ConfigAt` and no
plan changes. Step by step the strap bolts' retreat j2 falls 0.7764 -> 0.4973: inverse
dynamics met some of the corners too.
