# Task 294: where the joint seats, and the one-period brake

A study, not for `main`. The trace is `field_placement/seat_trace.h` (env `P6_EST=prefix`: one
file per run, `prefix_<modules>_<draw>_<run>`). Two scene-only levers in the controller:
`P6_NO_CAM_CAP` (P6 leaves out the camera's brake cap) and `P6_FF=1` (P6's command moved by the
surge mode's deflection under its own acceleration, (slide_period / 2 pi)^2 x the command's
acceleration).

- `est.py HZ SIGN N TRACE...`: each trace's seat estimates at the step before P6's brake starts,
  in the slide's command coordinate, against the truth (the rim's least gap plus the end face's
  way since P6's start):
  P5 (the shoulder from P5's frames at rest, the controller's `ins_end_`), cam (276's L6: the
  last 4 frames' rim gap less the way made over the latency and half a frame), enc (the last N
  frames' rim gap plus the drive encoder at each frame's stamp), fused (enc plus the carriage's
  accelerometer over the surge mode's omega^2). `lead_cmd` is the end face ahead of the command.
- `show.py TRACE [GAP_M] [EVERY]`: P6's last tens of mm, the end against the command.
- `screen.sh`: the binding draws, base / one-period brake / one-period with `P6_FF`.

Figures (seed 1, profilers 200 Hz, 10 ms latency, sigma 0.05 mm and 0.05 deg a frame):

| source | 9 @ 300, 99 draws: mean / max (mm) | 8 @ 300, 99 draws | 7 binding draws |
|---|---|---|---|
| P5's frames at rest | 0.036 / 0.118 | 0.048 / 0.166 | 0.025 / 0.069 |
| profiler, latency-led (276's L6) | 0.271 / 0.648 | 0.512 / 0.965 | 1.237 / 1.580 |
| profiler + drive encoder | 0.414 / 0.584 | 0.114 / 0.308 | 0.515 / 0.828 |
| profiler + encoder + accelerometer | 0.167 / 0.458 | 0.322 / 0.747 | 0.246 / 0.559 |
| (not a seat estimate) the end ahead of the command | 0.713 / 0.829 | 0.461 / 0.583 | 0.165 / 0.252 |

The one-period brake (`--pre-seat 2 --pre-seat-zone 0.4`) on P5's seat breaks every binding
draw (1,785-3,473 N axial in P6.1); with `P6_FF=1` every one still breaks (axial up to 2,574 N
or a cradle Z up to 3,546 N, 8 @ 150 draw 79). During the brake the end runs up to 3.1 mm ahead of the command
(the tyres and masts under the brake's force) and meets the shoulder at 34 mm/s (9 @ 500, draw
34; 4.8 mm/s with the two-period brake).
