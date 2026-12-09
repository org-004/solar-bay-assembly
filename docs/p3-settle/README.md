# P3, the settle before the joint is sought (task 306)

What P3 waits on and what task 306 changed (`field_placement/settle_bound.h`, `placement_control.cc`
SettledSplit, `kAxisModes`, `placement_run.h` RunSettings `split_settle`, `settle_share`, `along_drift`).

- Before (main 624e3b6), at 300 kN/m and zero errors: P3 = the shaper tail of the slowest moving axis
  (yaw: the bay's 6.5 Hz, the overhangs' 2.73 / 3.35 Hz and the yaw's 1.55 / 1.73 Hz ZVs, 0.584 / 0.516 s
  for 9 / 8 modules) + one window of half the across period (0.328 / 0.320 s) + 14 ms of latency and frame;
  the check (x and z ranges within 2 tol = 2.66 mm) never bound there. Over the 9's sweep it waited on the
  height in 12 of 63 draws (to 0.61 s), never on x.
- After: the yaw shaped for the bay and the yaw only; the across and the height windows each from their
  own axes' end; both 0.35 of the period of the slowest sensed mode that moves the end, with the range
  limit 2 tol (1 - cos(pi f w)) that bounds the same amplitude as before; and the along position's drift
  within seat_gap / surge_hp (0.2 mm/s), since P6's distance comes from it.
- Files: the ten standard sweeps on the landed tree, 100 draws, seed 1 (`mix100.txt` for 300 kN/m, both
  bays, also `field_placement/records/mix_sweep.txt`; `b*_k150`, `b*_k200`, `b*_k400`, `b*_k500`); the
  first line of each file is its command.
- `on305/` (branch `org/306-p3` only): the change rebased onto task 305, `--mix` at zero errors (12.280 s,
  main 12.329) and three screens; 8 modules at 500 kN/m draw 39 reaches Z6 3,006 / 3,000 N (305 alone: 2,996 N,
  draw 25), so the rebased change does not hold every limit as it stands.
