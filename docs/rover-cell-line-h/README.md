# Line H: line G with its small arms timed as physics runs them (task 293)

Run 291 ran line F in physics (`docs/rover-cell-line-physics/`) and found that the torque gate
passed moves the small arms cannot make: on a fixed base the KR 20 rail arms and the KR 10 nut
arms clip at their motors (ratio 1.0) on 33 of their 50 steps, though inverse dynamics put them
at 0.86 and 0.89 of their motors. The per-model limits (0.90, 0.93) were measured on tracked
arms, whose joints rarely run at full acceleration. Line H is line G (v48,
`docs/rover-cell-line-g/`, task 290) with that fixed. It is v49, the chosen rover-cell version.

`python3 -I docs/rover-cell-line-h/make_line_h.py` writes `rover_cell/layouts/rover_cell_line_h.json`
(G from `make_line_g.py`, then the change below); `python3 -I rover_cell/bay_count/make_m8.py
rover_cell_line_h` its twin of 8.

## What changed from G

One field on four arms: `rail_arm_0`, `rail_arm_1` (KR 20) and `nut_arm_0`, `nut_arm_1` (KR 10)
opt in to `move_servo_inertia` (`layout/layout_parts.h`, task 264). Their moves and legs are timed,
and their torque gate read, by inverse dynamics plus h (kv + damping) q̈ on each joint: what
MuJoCo's `implicitfast` integrator asks of a position servo at the physics run's 0.5 ms step
besides inverse dynamics (`library/physics.md`: the excess scales with joint acceleration, not per
model). The gate limits stay 0.90 and 0.93; the moves' and legs' TOPP fractions stay G's. The KR
210 module arms are not opted in: on a fixed base they hold their 0.88 (291: +0.117 against
+0.118).

Chosen over fixed-base limits (KR 20 ≤ ~0.85, KR 10 ≤ ~0.88) because the excess is not a
constant: it is h·(kv+damping)·q̈, so a limit measured on one plan's accelerations is short on
another's (`docs/rover-cell-small-tracks/README.md`: v42's KR 20 needed 0.87 where 0.90 was set),
whereas the servo term makes the gate read physics on every move. It needed no code change.

## Figures (committed plans and physics records)

| | at 9 | at 8 | mix (s a module) |
|---|---|---|---|
| Line H (v49) | 137.03 s | 136.85 s | **16.11** |
| Line G (v48) | 136.52 s | 136.37 s | 16.05 |

One bay of 9 alone 149.41 s (G 148.93). Where the seconds went: in bay 0 at 9 the small arms'
steps take 1.73 s longer in all (rail_arm_0 0.93 s, mostly its rail sets; rail_arm_1 0.38;
nut_arm_0 0.16; nut_arm_1 0.26); the module arms' steps are unchanged to the microsecond. 0.48 s of
it reaches the bay, through the rail station's chain at the stops; the rest is absorbed in waits.
Every gate passes at both types: 0 check rows fail (737 at 9), least clearance 0.053 m, work
0.030 m, 5,812 kg in transit, torque 0.8700 of 0.88 (module arms; KR 20 0.8774 of 0.90, KR 10
0.9112 of 0.93). Bound 85.00 s a bay at both types, `s_per_module_bound` 10.00
(`rover_cell/bound/rover_cell_line_h*.json`, `line_terms.py`).

Bay 0 in physics (`bazel run //physics:run_physics -- rover_cell_line_h --bay 0 --write`, ~3 min
a type here), per arm type; figures at 8 in brackets where they differ:

| Arm type | Steps | Physics ratio, worst | ID (gate) worst on the same steps | Excess physics − ID, largest | Clipped (1.0) | Least clearance | Not counting |
|---|---|---|---|---|---|---|---|
| KR 210 | 27 (24) | 0.9886 (0.9689) | 0.8700 | +0.120 | 0 | 0.0532 m (0.0531) | 0 |
| KR 20 | 30 (27) | 0.8773 | 0.8774 | +0.016 | 0 (F: 13) | 0.000 m (rail 8's set, below) | 1 (F: 14) |
| KR 10 | 20 (18) | 0.9042 | 0.9097 | +0.035 | 0 (F: 20) | 0.0530 m (0.0531) | 0 (F: 20) |

physics_share **0.9496 at 9** (141.88 of 149.41 s), **0.9494 at 8** (141.27 of 148.81 s); not
counted: the strap-bolt and process dwells (7.54 s; no process force in physics). F's 0.8227
left out its index (11.25 s), which on H lies under takes held through it (`takes_early`).
ID figures: `bazel run //layout:torque_steps -- rover_cell_line_h --bay 0 --smooth-legs` and
`docs/rover-cell-line-physics/figures.py`.

## The rail set that does not count (291's R5 finding)

One KR 20 step fails physics, for clearance, not torque: rail_arm_0's set of rail 8 (step 63, at
9 and at 8), where the gripper's jaws go less than 0.5 µm into rail 8's top (printed −0.000000 m) at the start
of the retreat (109.316 s of a step ending 109.570). On F it was rail 3. The jaws grip the rail's
top, so the pair is near by design: the checker counts it only below zero, and at the work point
the two touch exactly. In physics the released rail settles on the tube (place 0's rails end
0.33° round, about 0.4 mm at a jaw's edge) and meets the jaws before they rise: a contact under a
micrometre deep, the same pair the checker exempts by design. The retreat is already straight
up (0.15 m); the touch comes at its first instant. Left as reported (not fixed);
rail 8's set lies under other counted steps, so physics_share does not move. A tolerance of a
few micrometres for pairs near by design in the physics harness, or a 1 mm lift before the jaws
open, would count it.

## Close-ups (run 302)

[`rails.gif`](rails.gif) and [`module.gif`](module.gif), shown in the top README, are the committed
plan played at real time (`viewer_layout --play`, not physics) at stop 3 of bay 0. Since run 302 the
viewer moves the line's hold-down beams and rivet carriages as the plan times them, drawn opaque
yellow (`layout/view_line_motion.h`). To re-shoot them for the next chosen line, start Xvfb
(`library/pictures-and-recordings.md`) and run, with that line's schedule times:

```
# rails 4 and 5: from the rail takes (52.2 s) to the second hold-down lifted (75.9 s)
tools/video/play_gif.sh rover_cell_line_h docs/rover-cell-line-h/rails.gif 960x600 1 52.0 76.2 64 \
    --lookat 0.2,1.43,1.95 --distance 2.8 --azimuth 160 --elevation -12
# module 2: from its take (52.2 s) to the arm's release after the rivets (66.8 s); low angle
tools/video/play_gif.sh rover_cell_line_h docs/rover-cell-line-h/module.gif 960x600 1 52.0 67.0 64 \
    --lookat 0.6,-0.86,1.8 --distance 3.2 --azimuth 215 --elevation 3
```

The times are the plan's steps (`set rail 4` ... `bolt rail 5`, `take module 2`, `set module 2` in
`rover_cell/plans/rover_cell_line_h.json`). 10 frames a second, 64 colours, 720 px wide:
1,537,873 and 1,292,046 bytes.
