# Task 397: the 8-module bay on the design case's dip, re-run after 396

330 left the 8-module bay at 118/120 on 296's undulation design case: the -0.25 deg dip, draw 2,
broke the joint's axial limit in P7.2 (1,551 / 1,631 N at pile tops 1.21 / 1.47 m). Task 397 was
to add a sensed guard in P7.2, but first to re-run the design case on main after 396 and stop if
the 8 was already 120/120. It is, so no controller change was made.

- undulation/: the twelve design-case points on main at 2ed34d0 (field_placement as at 82c91c5),
  20 draws each, seed 1: **8 120/120, 9 120/120** within every gate and every limit.
  Largest net axial: 8 dip -0.25 deg 994 N (d2, 1.21) and 856 N (d15, 1.47); 8 crest +2 deg 1,326 N
  (d12, 1.21), the design case's highest; 9 1,036-1,213 N.
- screens/: draw 2 of the 8's dip. With 388's P1 snapshot in the settle (the default) the P7.2
  axial is 994 / 820 N; with `--no-p1-imu` (330's P1) it is 1,551 / 1,631 N again, as 330 found.
  388 (324373f) recovered the two draws; 396 does not reach them (the sites sense place
  0.988 / 1.007, on the 300 kN/m table). `mix.txt`: `--mix` 11.498 s a bay, main's figure.

The first line of each file is its command (bazel run --config=opt
//field_placement:placement_sweep -- ARGS).
