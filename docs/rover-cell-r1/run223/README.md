# Task 223: the pin and bolt arms timed within their torque, a correction of v39

v39 (`rover_cell_v11`) timed the KR 20 pin arms and the KR 10 bolt arm from datasheet joint
speeds only: by inverse dynamics its plan asks up to 1.4499 of pin_arm_b's joint 2 (task 220's
gate fails it), and physics found 118 of 173 steps of bay 0 infeasible (task 204). v40
(`rover_cell_v12`, twin `rover_cell_v12_m8`) is v39 with `move_torque_limit` on the small arms
(`docs/rover-cell-r1/make_small_torque.py`): 0.86 on the KR 20s and 0.85 on the KR 10, one
hundredth under task 220's gate (0.87, 0.86), as the KR 210s time at 0.90 under 0.92. Nothing
else changed. It is a correction, not an improvement: the figure rises.

## Files

- `v12_s1.txt`, `v12_s2.txt`, `v12_m8_s1.txt`, `v12_m8_s2.txt`: `plan_layout --summary` at
  seeds 1 and 2 (seed 1 is committed). `v12_mix_s1.txt`: the mixed run 9,9,9,8,8,8,9.
- `v12_a0_s1.txt`, `v12_m8_a0_s1.txt`: the same layouts planned with the KR 20 and KR 10
  armature set to zero (a scratch models directory, `MODELS_DIR`), the lower end of the
  uncertainty. Not committed as plans.
- `slowed.py` and `slowed.txt`: each arm's seconds of moves and legs in bay 0, v11 against v12.
- `torque_moves_rover_cell_v12.txt`: `bazel run //layout:torque_moves -- rover_cell_v12`
  (every arm since this task), each segment's inverse-dynamics demand.
- `physics_rover_cell_v12.txt`, `physics_rover_cell_v12_m8.txt`: `run_physics --bay 0 --write`.
- `bolt_arm_step12_retreat_j2.txt`: the bolt arm's joint 2 in physics on step 12's retreat,
  every 0.5 ms tick above 0.85 of its limit: plan time, ratio, the reference's angle, speed and
  acceleration (1 ms central differences, as physics takes them) and the tracking error. Made
  with a local print in `physics/physics_arm.cc`, not committed.

## Figures

| | v39 (v11) | v40 (v12) | v40, armature 0 |
|---|---|---|---|
| cycle_s at 9, seed 1 | 451.72 | **468.32** | 452.81 |
| cycle_s at 8, seed 1 | 406.10 | **416.55** | 407.10 |
| s a module, mix, seed 1 | 50.46 | **52.05** | 50.58 |
| cycle_s at 9 / 8, seed 2 | 447.05 / 404.92 | 461.85 / 413.54 | |
| s a module, mix, seed 2 | 50.12 | 51.49 | |
| six bays 9,9,9,8,8,8 (mixed run) | 50.27 | 51.86 | |
| changeover 9 to 8 / 8 to 9 | -4.81 / -4.34 s | -0.43 / -0.98 s | |
| motor_torque_ratio, 9 / 8 | 1.4499 / 1.4499 FAIL | 0.8597 / 0.8598 pass | |
| physics: steps infeasible, 9 / 8 | 118 of 173 / - | 9 of 173 / 8 of 156 | |
| physics_share, 9 / 8 | 0.5462 / 0.5392 | 0.8044 / 0.8086 | |

Bay 0, seconds of motion added (`slowed.txt`), at 9 modules: pin_arm_a legs +8.05, moves +2.49;
pin_arm_b legs +7.91, moves +2.53; bolt_arm legs +2.58, moves +0.18; the KR 210s unchanged.
Every leg of the three small arms is slowed (least scale 0.60 KR 20, 0.61 KR 10); 12, 8 and 1 of
their moves. 23.7 s of motion added becomes 16.6 s of cycle at 9 and 10.5 s at 8.

## The armature (R1)

No published figure was found. KUKA publishes neither rotor inertia nor gear ratio for the
KR 20 R1810-2 or the KR 10 R1100-2; the vendor description (kroshu kuka_robot_descriptions
`d2fa437`) has no armature, and its KR 20 commit is titled "without inertial values"; a search
for an identified dynamic model of the KR 10 R1100 found none. 204's values stay and are marked
ours in `models/kr20_r1810_2.xml` and `models/kr10_r1100_2.xml`. With the armature at zero the
mix is 50.58 s, so the correction lies between +0.12 and +1.59 s a module.

The 2.18 rad/s^2 "published" for KR 20 joint 2 is `max_acceleration` of `joint_2` in the same
repository's `config/kr20_r1810_2_joint_limits.yaml` (2.1816488105066743), a MoveIt planning
limit in a file whose header says it overrides the URDF; no derivation is given and the KR 10's
file has joint 2 at 1.73 against joint 6 at 125. It is not a vendor dynamic figure and is not
used.

## What physics still finds (R4)

- **bolt_arm joint 2 at 1.0000 on its strap-bolt steps** (12, 13, 14, 71, 72, 73, 128, 129 at 9;
  12, 14, 71, 72, 73, 126, 127 at 8). Inverse dynamics reads 0.776 on those steps (the
  retreat), physics with the servos lifted x4 reads 1.004 to 1.022. The excess is the leg's
  reference, not the motor: a leg is played piecewise-linearly through its 25 joint-space
  waypoints, so the joint speed jumps at each waypoint. Physics differentiates the reference over
  1 ms at every 0.5 ms tick and so feeds a reference acceleration that alternates 1.7 to 5.5
  rad/s^2 every ~11 ms (`bolt_arm_step12_retreat_j2.txt`); inverse dynamics samples every 5 ms
  and meets few of those kinks. The clip lasts single ticks: tracking error at most 0.05 mrad,
  0.02 mm at the tool. Removing it needs a smooth leg reference (or inverse dynamics sampled at
  the waypoints), not slower timing.
- **step 17 (pin_arm_a takes a pin magazine), clearance 0.049981 m against 0.050 m**: the plan
  itself is at 0.0500 m there (the scorecard's least clearance, at 10.45 s) and the servo's
  0.03 mm of lag takes 0.02 mm of it.
- No KR 20 step is clipped: pin_arm_a peaks at 0.9543, pin_arm_b at 0.9600 (both j2).
