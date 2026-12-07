# The small arms' tracks at their makers' figures, followed in physics (task 264): not registered

**Nothing is registered. v42 (`rover_cell_v14` / `_m8`) stays chosen.**

Task 255 gave every track its maker's figures (`docs/rover-cell-tracks/`). The planner then reached
41.40 s a module, but physics could not follow the KR 20 and KR 10 tracks. This task finds both
causes and removes them with two opt-in layout fields. With the fix, Güdel's figures on every track
pass physics on bay 0 at both types: **0 of 177 steps infeasible at 9 and 0 of 160 at 8**. The
mix is **41.62 s a module on seed 1 (−2.24 against v42) and 41.77 on seed 2 (−2.07)**.

What lands:

- the two opt-in fields, read by `layout/layout_read.cc` and documented in `layout/layout_parts.h`:
  `move_servo_inertia` (`layout/layout_torque.cc`) and `track.overtravel_m`
  (`layout/layout_model.cc`);
- their test, `layout/servo_inertia_test.cc`;
- `make_small.py`, the remedy's layouts (`layouts/`, `rover_cell_v15` and `_m8`, under docs only),
  and these figures.

## R1: the two causes

There is one mechanism behind both. MuJoCo's `implicitfast` integrator treats each position servo's
velocity gain kv (and the joint's damping) implicitly. At the physics run's timestep h = 0.5 ms, a
servo must therefore give **h·kv·q̈ more than inverse dynamics** to reach the plan's acceleration q̈.
The planner's TOPP rows and the torque gate do not count this term:

- a track (kv = 245,000 N s/m): h·kv = **122.5 kg**. On a small arm, whose moving mass is about
  330 kg, that is +37 %. On a KR 210, it is under 10 %.
- a KR 20's joint 1 (kv = 28,437 N m s, from `dampratio` 1): **14.2 kg m²**. A KR 10's joint 2
  (kv = 4,238): 2.1 kg m².

At our track figures (2.0 m/s²) the track caps most of the small arms' moves, so the term stays
within the gate's allowance of about 0.10. At a vendor's 3-8 m/s², TOPP runs the joints and the
track at their limit rows instead, and the term exceeds that allowance.

**Mode 2: pin_arm_b j1 on steps 35-36 and bolt_arm j2 on step 66.**

| step, axis | plan (move time) | q̈ at physics' peak | inverse dynamics | h·kv·q̈ / limit | physics, servos lifted ×4 |
|---|---|---|---|---|---|
| 35 pin_arm_b j1, v42 | 2.2387 s, end held by the track's 2.0 m/s² | 11.84 rad/s² | 0.8591 | 0.104 | **0.9644** |
| 35 pin_arm_b j1, Güdel | 2.2240 s, end held by j1's TOPP row | 22.63 rad/s² | 0.8572 at that sample (0.8591 peak) | 0.199 | **1.0584** |
| 66 bolt_arm j2, v42 | 1.0623 s | — | 0.8337 | — | 0.9244 |
| 66 bolt_arm j2, Güdel | 1.1115 s | 16.49 rad/s² | 0.8888 (TOPP 0.89) | 0.116 | **1.0032** |

- The inverse dynamics is recomputed at the very sample physics plays (`diag.patch`, TRACE). It
  matches the plan's figure: 0.8572 against 0.8591. So the planner times the move it says it
  times. What it leaves out is the servo's h·kv·q̈.
- **Halving the timestep halves every excess** (same plan, h = 0.25 ms; `excess/gudel_lifted_h025.txt`):
  KR 20 joints +0.199 → +0.099, KR 10 +0.114 → +0.056, KR 20 track +0.229 → +0.115, KR 210
  +0.109 → +0.062.

**Mode 1: seven back-to-wait moves hold their TMF-1 track at 4,350 N** (steps 64, 68, 123, 126,
179, 180, 183).

- **Are they TOPP-timed? Yes.** Does the track row include the arm's reaction? Yes. The row is
  `mj_inverse` over all seven axes, and it reads `force_n`. In the trace, the feedforward at
  physics' sample equals inverse dynamics (2,858 against 2,859 N). The row does not bind: these
  moves' tracks reach only **0.60-0.69 of 4,350 N** by inverse dynamics. What binds is TMF-1's
  8 m/s² acceleration row.
- During the 8 m/s² plateau of step 64, physics needs **3,842 N against inverse dynamics' 2,859 N:
  +984 N = h·kv·a = 122.5 kg × 8 m/s² (980 N)**.
- Every small arm waits at an end of its stroke: pin_arm_a −2.6 = `lo`, pin_arm_b 2.6 = `hi`,
  pin_arm_c −2.75 = `lo`, bolt_arm 2.5 = `hi`. The KR 210s wait at 0.0, mid-stroke. The model's
  slide range is the stroke, so the stop is at the end point. The lagging carriage overshoots into
  the soft stop by about 1 mm, and the servo, pulling back at kp = 7.7e6 N/m, clips at 4,350 N.
  The following error is 1.02-1.17 mm (v42: 0.28-0.43 mm at its back-to-wait steps, far from its 6 kN).
- **The stops moved 50 mm beyond the stroke in physics only, same plan** (`physics/gudel_9_stops50mm.txt`):
  10 → **3** infeasible, all seven track clips gone. The small arms' following error drops to
  0.064 mm (the KR 210s' to 0.027 mm). Steps 35, 36 and 66 still fail: that is mode 2.

**255's (a) and (b), and the carriage alone** (bay 0 at 9, seed 1):

| run | plan | infeasible | pin_arm_b j1 (35 / 36) | bolt_arm j2 (66) | small tracks' peak force | following error |
|---|---|---|---|---|---|---|
| v42 | committed | 0 of 177 | 0.9644 / 0.9810 | 0.9244 | ≤ 1,663 N of 6,000 (0.28) | ≤ 0.43 mm |
| **(a)** TMF-1 carriage 78 kg and 4,350 N at our 1.5 m/s, 2.0 m/s² | bay 0 **identical to v42's** (every segment) | **0 of 177**, share 0.808212 | 0.9644 / 0.9810 | 0.9244 | ≤ 1,758 N of 4,350 (0.40) | ≤ 0.43 mm |
| **(b)** our carriage and 6 kN at IRBT 2005's 2.0 m/s, 4.0 m/s² | re-timed | **3 of 177** (35, 36, 66) | 1.0000 / 1.0000 | 1.0000 | ≤ 2,299 N of 6,000 (0.38) | ≤ 0.69 mm |
| carriage 78 kg on v42's plan (physics only) | committed | 0 of 177 | 0.9644 / 0.9810 | 0.9244 | +0.02 | — |

So the carriage mass and the 4,350 N limit do not cause mode 2. The faster timing does. Mode 1
needs the stop at the end point, a track run at TMF-1's 8 m/s² (which raises h·kv·a and the
overshoot), and a limit as low as 4,350 N.

## R2: the remedy (two opt-in fields; absent, nothing changes)

- **`move_servo_inertia`** (an arm's, optional, needs `move_torque_limit`).
  `ArmDynamics` (`layout/layout_torque.cc`) adds h·(kv + damping)·q̈ to each of the arm's seven axes.
  kv comes from the physics model's own actuators, and h is `kServoTimestep`, which is held equal to
  `PhysicsOptions::timestep` by `servo_inertia_test`. The TOPP rows, the legs' torque timing and the
  arm's torque gate all read it. The gate is stricter for an arm that opts in: its figure rises by
  the term, and its limit is not changed.
- **`track.overtravel_m`** (a track's, optional, in [0, 0.1]). A physics model's slide range is the
  stroke widened by this at both ends. The checker and the planner keep the stroke. A track's
  programmed stroke ends inside its mechanical stops. The value 0.01 m is ours; it only has to
  exceed the servo's overshoot, which was 0.064 mm measured with the stops moved out.
- **The layout** (`make_small.py remedy`): 255's Güdel layout (TMF-3 under the KR 210s; TMF-1 at
  3.0 m/s, 8 m/s², 78 kg and 4,350 N under the KR 20s and the KR 10). Both fields are set on the
  four small arms. Every published figure is the maker's, none is raised, and no gate's limit is
  touched.
- **Byte-identity:** v42's three-bay plans, re-planned with this code at seed 1, are byte-identical to
  the committed ones: `rover_cell/plans/rover_cell_v14.json` and `_m8.json` (`cmp`, exit 0). Its
  physics record of bay 0 is byte-identical to `rover_cell/physics/rover_cell_v14.json`.
- **Gates** (`scores/`, the seed-1 plans; computed, not written):

  | gate | 9 | 8 |
  |---|---|---|
  | check rows failed | 0 of 1,056 | 0 of 983 |
  | least clearance | 0.0500 m | 0.0500 m |
  | least work clearance | 0.0187 m | 0.0187 m |
  | torque ratio | pin_arm_a j2 0.8900 ≤ 0.90 | pin_arm_a j2 0.8898 ≤ 0.90 |
  | KR 210 / KR 10 torque | 0.8696 ≤ 0.88 / 0.8897 ≤ 0.93 | 0.8696 / 0.8897 |
  | joint margin | 6.00° | 6.00° |
  | mass in transit | 6,015 kg ≤ 13,608 | 6,015 kg |

## R3: priced on v42 (`rover_cell_v15`, not registered; three bays, `--threads 4`)

The name is the task's. While this ran, task 262 registered v43 under the same name
`rover_cell_v15` on main (`e8435eb`). The layout here is v42 with the remedy; it lives only in
`layouts/`, and it is not main's v43. A later task that registers the remedy on v43 needs a new
name (`make_small.py <name> dir=<D> remedy` takes one, but builds on v42).

| layout | seed | cycle_s at 9 | cycle_s at 8 | mix (s a module) | Δ mix vs v42 | s/module 9 / 8 |
|---|---|---|---|---|---|---|
| v42 | 1 | 390.81 | 354.86 | 43.86 | — | 43.42 / 44.36 |
| v42 | 2 | 390.09 | 355.12 | 43.84 | — | 43.34 / 44.39 |
| Güdel (255; fails physics) | 1 | 366.93 | 336.89 | 41.40 | −2.46 | 40.77 / 42.11 |
| **remedy** | 1 | **368.55** | **338.94** | **41.62** | **−2.24** | 40.95 / 42.37 |
| **remedy** | 2 | **368.18** | **341.93** | **41.77** | **−2.07** | 40.91 / 42.74 |

Every remedy plan is complete, with clearance 0.0500 m and joint margin 6.00° (arm to arm 0.0536 / 0.0530 m at 9 / 8 on seed 1, 0.0538 / 0.0538 m on seed 2). Summaries: `plans/`.

Physics, bay 0 of the seed-1 plans (`physics/remedy_9.txt`, `physics/remedy_8.txt`):

| type | infeasible | physics_share (v42) | least clearance | module_arm | module_arm_a | pin_arm_a | pin_arm_b | pin_arm_c | bolt_arm |
|---|---|---|---|---|---|---|---|---|---|
| 9 | **0 of 177** | 0.7804 (0.8082) | 0.050019 m | 6,531 / 10,545 = 0.619; 0.36 mm | 6,173 / 10,545 = 0.585; 0.07 mm | 3,752 / 4,350 = 0.862; 0.064 mm | 3,752 / 4,350 = 0.863; 0.064 mm | 3,752 / 4,350 = 0.862; 0.064 mm | 2,198 / 4,350 = 0.505; 0.064 mm |
| 8 | **0 of 160** | 0.8107 (0.8400) | 0.050019 m | 6,531 / 10,545 = 0.619; 0.36 mm | 6,000 / 10,545 = 0.569; 0.07 mm | 3,752 / 4,350 = 0.863; 0.064 mm | 3,751 / 4,350 = 0.862; 0.064 mm | 3,752 / 4,350 = 0.862; 0.064 mm | 2,202 / 4,350 = 0.506; 0.064 mm |

- The small arms' tracks now run at their TOPP row: 0.86 of 4,350 N in inverse dynamics, and
  0.862-0.863 in physics.
- The motors' peaks over bay 0 at 9 / 8 are pin_arm_b j2 0.9006 / 0.9006, bolt_arm j2 0.8906 /
  0.8906, module_arm j1 0.9778 / 0.9785 and module_arm_a 0.9647 / 0.9710. The KR 210s do not opt
  in and are where v42 has them.
- `physics_share` is lower than v42's because the bay is shorter while the uncounted dwell is not.

**R5:** the remedy already carries 255's TMF-3 on the KR 210 tracks, so R5 is R3.

## R4: the torque gate's physics excess at the remedy's figures

The remedy's seed-1 plan at 9 was run with every servo lifted ×4: joints by `lift.py`, the tracks by
`diag.patch`'s lift, so that none clips. It was read by 228's rule (`excess.py`; `excess/`)
against the gate's own inverse dynamics, `torque_steps --smooth-legs`.

| model (arms) | the gate's figure | largest excess (step, axis: physics − gate) | 1.0 less it | gate limit now | change? |
|---|---|---|---|---|---|
| KR 20 (pin_arm_a, _b, _c; opted in) | with h·kv·q̈ | **+0.0204** (89 pin_arm_a j1: 0.0204 − 0.0000; on a step under load +0.013, 35 j2 0.9004 − 0.8872) | 0.97 | 0.90 | no |
| KR 10 (bolt_arm; opted in) | with h·kv·q̈ | **+0.0022** (16 j1: 0.3480 − 0.3458) | 0.99 | 0.93 | no |
| KR 20 tracks / KR 10 track | with h·kv·q̈ | +0.0196 / +0.0018 | — | the TOPP row 0.86 / 0.89 | — |
| KR 210 (module_arm, _a; not opted in) | plain | **+0.1087** (178 module_arm j1: 0.9776 − 0.8689) | 0.89 | 0.88 | no |
| *same plan, KR 20, plain inverse dynamics* | plain | +0.1023 (25 pin_arm_a j1) | 0.89 | (0.90) | — |
| *same plan, KR 10, plain* | plain | +0.0942 (124 bolt_arm j1) | 0.90 | (0.93) | — |
| *same plan, small tracks, plain* | plain | +0.2283 (36 pin_arm_b) | 0.77 | — | — |

- **No per-model limit must change.** With `move_servo_inertia`, the gate's figure of a KR 20 or
  a KR 10 is physics' to within 0.02, so 0.90 and 0.93 keep a margin of 0.07 or more. They are not
  raised: R2 forbids loosening.
- The KR 210s at TMF-3 give +0.1087, within the 0.88 that 227 set (+0.1184).
- The gate's limits are left as they are, so **v42 still passes**: it does not opt in, and its
  card is unchanged (pin_arm_b j2 0.8900 ≤ 0.90; AC2).
- **But the per-model constant is not a bound, and on v42 itself it is short.** Re-measured by the
  same rule on v42's committed plan (`excess/v42_lifted_joints.txt`), the KR 20 gives **+0.1221**
  (step 36, pin_arm_b j1 0.9812 against 0.8591), which by the rule is a limit of 0.87. The KR 10
  gives +0.0913 (0.90) and the KR 210 +0.1017 (0.89).
- v42 passes physics all the same (0 of 177, worst 0.9810). The step with the largest excess is not
  the step with the largest figure, because the excess is h·kv·q̈ and not a constant. That is a P1
  matter for the version a later task registers. Opting its arms in to `move_servo_inertia` makes
  the gate's figure physics' own (excess ≤ 0.02), and the limits can then be judged again.
  Not done here: it would re-time v42.

## Reproduce

```
python3 -I docs/rover-cell-small-tracks/make_small.py rover_cell_v15 [dir=D] remedy|small|a|b
python3 -I rover_cell/bay_count/make_m8.py rover_cell_v15          # from a tree whose rover_cell/layouts is D
cd bazel-bin/layout/plan_layout.runfiles/_main
LAYOUT_DIR=D ../../plan_layout rover_cell_v15 --seed 1 --threads 4 --summary --out P.json   # --bays 1: bay 0 alone
cd ../../../physics/run_physics.runfiles/_main
LAYOUT_DIR=D PLAN_DIR=<dir holding rover_cell_v15.json> ../../run_physics rover_cell_v15 --bay 0 [--json]
```

- The separating physics-only runs used `diag.patch`, which is not landed: environment hooks for
  the small tracks' carriage mass and force, a ×K track force lift, stops beyond the stroke, the
  timestep, and a per-sample trace with inverse dynamics at the played sample.
- Lifted runs: `models/` copied and lifted by `docs/rover-cell-r1/run228/lift.py`, with
  `MODELS_DIR` set.
- `excess.py` reads a lifted record against `torque_steps --bay 0 --smooth-legs`. In
  `excess/v42_lifted_joints.txt` the track was not lifted, so read only its joints.
- Timings on 4 cores, one at a time: a three-bay plan 580-870 s, a one-bay plan 292 s,
  physics on bay 0 470-490 s (about 940 s at h = 0.25 ms). `--bays 9` plans nine bays, not one
  bay of 9: (b) was planned so, and only its bay 0 was used.
