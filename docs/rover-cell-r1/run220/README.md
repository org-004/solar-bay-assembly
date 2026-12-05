# Run 220: the motor torque gate over every arm, at physics-safe limits

What set the limits of `motor_torque_ratio` (`layout/scorecard_torque.h`, `TorqueLimitOf`).

## Files

- `torque_steps_rover_cell_v11{,_m8}.jsonl`: `bazel run //layout:torque_steps -- <name> --bay 0`,
  every gated arm's demand by inverse dynamics, step by step, joints 1-6 and the track.
- `lifted_rover_cell_v11{,_m8}.json`: `bazel run //physics:run_physics -- <name> --bay 0 --json`
  on main 8aeca4f with `lift.diff` applied: the KR 20 and KR 10 servos' `forcerange` four times
  the vendor's, nothing else changed, so that no servo clips. 391 s and 380 s on 4 cores.
- `offset.py`: physics against inverse dynamics, per arm, seam allowed (its docstring).

```
python3 -I docs/rover-cell-r1/run220/offset.py docs/rover-cell-r1/run220/lifted_rover_cell_v11.json \
    docs/rover-cell-r1/run220/torque_steps_rover_cell_v11.jsonl --lifted 4
```

## Result

Largest excess of physics over inverse dynamics, unclipped (lifted), seam allowed:

| model | arms | v11 | v11_m8 | limit |
|---|---|---|---|---|
| KR 210 | module_arm, module_arm_a | +0.0781 (module_arm j1, step 59: 0.9746 - 0.8965) | +0.0781 | **0.92** |
| KR 20 | pin_arm_a, pin_arm_b | +0.1281 (pin_arm_b j2, step 164: 1.5556 - 1.4275) | +0.1280 | **0.87** |
| KR 10 | bolt_arm | +0.1388 (bolt_arm j1, step 178: 1.2580 - 1.1192) | +0.1021 | **0.86** |

Where inverse dynamics is at most 1.0 (the range of a passing plan) the largest are smaller:
KR 210 +0.0781, KR 20 +0.1117 (pin_arm_a j5), KR 10 +0.0598 (track). The limits use the larger,
over every load. On the committed records of 204 (vendor limits, servos clipping) the KR 20 and
KR 10 have no step that is unclipped and not after a clipped one in its chain; read naively
they give +0.3364 (bolt_arm j3, step 62, the step after a clipped strap bolt).

**Seam.** Physics counts the samples just after a step's end to the next step, while the
lagging servo still decelerates from the first. `back to wait` after a swage then reads up to
1.18 in physics against its own 0.44 by inverse dynamics (+0.74), while the swage before it
asks 1.43. `offset.py` sets each step against the larger of its own and the step before it in
the same run.

**Caveats.** Armature, kp and damping of the KR 20 and KR 10 are 204's (the KR 210's scaled),
not sourced; the excess depends on them. The physics excess is roughly proportional to load
(physics / inverse dynamics 1.08 to 1.12 at the worst axis of each chain), so a single offset
measured at loads above 1.0 is conservative at the limit.
