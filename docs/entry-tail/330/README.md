# Task 330: the entry's sway damping on by default

Run 311's entry damping (the bay's pitch through the carriage's pitch, the across sway through
the side-shift, both from the grip IMU; the hand-over waits for both commands to be small) is
the default; --no-entry-tail gives main before it (its --mix prints main's 12.3290 s exactly).

- --mix: 12.329 -> 11.940 s a bay (9 12.585 -> 12.114, 8 12.074 -> 11.767; 6.053 -> 5.921
  without the entry).
- No P7 change: on 305's row support the draws that broke under 311 sit well inside the
  axial limit with the damping on (screens/: 9 @ 200 d61 1,092 -> 1,120 N, 9 @ 500 d34
  1,181 -> 1,008 N, 8 @ 500 d82 1,347 -> 1,349 N; P7 1.905 / 1.589 / 0.978 -> 0.967 s).
- sweeps/: the ten standard sweeps, 100 draws, seed 1, 3 threads, --each: 1,000 / 1,000 within
  every limit, C16 included. Tightest: Z6 2,997 / 3,000 N (8 @ 500 d39).
- seat-band/: 279's 0.10 mm seat band on top (--seat-band 0.1): 9 @ 150 100/100 (d37 1,378 N)
  but 8 @ 500 97/100 (Z6 3,030 N d39): not landed.
- undulation/: 296's design-case points, 20 draws each: 9 120/120 (296: 119/120), 8 118/120
  (296: 120/120). The 8 at crest -0.25 deg breaks on draw 2 at both pile tops, net axial in
  P7.2 1,551 / 1,631 N; without the damping the same draw is 1,478 / 1,472 N (98.5 %).

The first line of each file is its command (bazel run --config=opt
//field_placement:placement_sweep -- ARGS).

A line added on a throwaway branch to time a docs-only publish run (task 453, AC2).
