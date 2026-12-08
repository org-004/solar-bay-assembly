# Line F in physics, and its lower bound (task 291)

Line F (v47, `rover_cell_line_f` and `_m8`, run 284) is a line of fixed arms: no tracks. Run 291
lets `//physics:run_physics` run trackless arms (`physics/physics_run.cc`: no track servo, its
ratio and error 0; `layout/layout_model.cc`: the carried module on the pallet whose `points`
hold its take) and writes both records (`rover_cell/physics/rover_cell_line_f*.json`).
`figures.py` prints the table below from a record and `torque_steps --smooth-legs` (which now
takes a line's arms, `layout/scorecard_torque.cc`).

```
bazel run //physics:run_physics -- rover_cell_line_f --bay 0 --write      # ~9 min, 1.8 GB
bazel run //layout:torque_steps -- rover_cell_line_f --bay 0 --smooth-legs > /tmp/id.jsonl
python3 -I docs/rover-cell-line-physics/figures.py rover_cell/physics/rover_cell_line_f.json /tmp/id.jsonl
```

## Figures, bay 0 at 9 (at 8 the same arms and worst steps)

| Arm type | Physics motor ratio, worst | ID (gate) on the same steps | Excess physics − ID | Steps clipped (1.0) | Joint error, worst | Cartesian error, worst | Least clearance | Steps not counting |
|---|---|---|---|---|---|---|---|---|
| KR 210 (module arms) | 0.9865 (module_arm_a j2, take module 4) | 0.8691 of 0.88 | +0.117 (assumed +0.118) | 0 of 27 | 0.871 mrad | 1.43 mm (module held) | 0.0532 m | 0 of 27 |
| KR 20 (rail arms) | 1.0000 (j1, set rail 0/4/6/8, back to wait) | 0.8598 of 0.90 | ≥ +0.141 (assumed +0.091) | 13 of 30 | 1.008 mrad | 0.76 mm | 0.0000 m (set rail 3: jaws on the rail's top, near by design) | 14 of 30 |
| KR 10 (nutrunners) | 1.0000 (j2, every bolt and return) | 0.8890 of 0.93 | ≥ +0.111 (assumed +0.066) | 20 of 20 | 0.057 mrad | 0.04 mm | 0.0672 m | 20 of 20 |

- Clipping lasts 6-44 ms a step (12-77 samples of 0.5 ms on KR 20 j1, 88 on KR 10 j2), where
  the plan asks ~16.7 rad/s² of the joint (its speed over `to_full_speed_s`); the arms still
  follow within 1.01 mrad. The physics-safe fractions of 220/227 were measured on tracked arms,
  whose joints rarely run at full acceleration: **on a fixed base they hold for the KR 210
  (+0.117 against +0.118, 0.0135 of margin) and not for the KR 20 or the KR 10.** A KR 20 at
  0.859 and a KR 10 at 0.889 by inverse dynamics clip in physics.
- Every module set ends within the gate: offset 0.56-0.70 mm (gate 3 mm), yaw ≤ 0.0065°
  (0.15°); every rail set within its play (across ≤ 0.029 mm, along ≤ 0.0015 mm, round ≤ 0.049°).
- **physics_share 0.8227 at 9** (144.82 of 176.03 s), **0.8177 at 8** (139.24 of 170.29 s). Not
  counted at 9: transfers 11.25 s (the index; R4, not run), tube in and bay out 4.55 s, clamp
  and release 5.00 s, strap-bolt dwell 4.47 s (process, no force), and 5.94 s of steps run that
  do not count (the clipped KR 20 and KR 10 steps not under a counted step).
- Not run: the rover's index and drive (no rover in the arm model), the hold-down, the rivet
  units, the rivets and the strap's rundown (process dwells, no process force), as before.

## The bound

`rover_cell/bound/bound.md` ("A line of fixed stations"): **84.992 s a bay at 9 and at 8,
`s_per_module_bound` 9.999 s a module**; 18.08 is 8.08 s (x1.81) above it. The rail station's
chain sets it at every stop with rails (set, hold-down, bolt: 10.768 s, then the 3.626 s index),
with the next tube in only when the leader reaches its last stop.
