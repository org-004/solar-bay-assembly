# Task 351: P2 at the drive the rover carries (dead end, not landed)

Branch `org/351-let-the-rover-s-coarse` (also pushed as `org/351-drive`), on `main` 9d96389.
The first line of each file here is its command. Seed 1, tyres 300 kN/m unless stated.

## The change on the branch

- The scene's drive is the envelope's `drive_force_start` (9,227 N since task 379; the task's
  7,884 N is 327's, before 362/379), read by `RoverMachine`; a0's range is the grade's hold
  plus or minus what is left of it, so |a0| stays within 9,227 N. The scorer counts a0's whole
  force against it (the hold included).
- P2's and P5's drive acceleration: half of (force less the drive's force sensed at rest in P1,
  the grade's hold) on the mass it moves, capped at `accel_travel` 1.0 m/s^2. On flat ground and
  on 15 % it is at the cap (the scene's rover is 2,070 kg laden).
- P6's slide keeps its acceleration (half of 2.5 kN on the mass, 0.568 / 0.580 m/s^2).

## `--mix` (one zero-error draw a type)

| bay | | P1 | P2 | P3 | P4 | P5 | P6 | P7 | P9 | release s | placed s |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 9 | main | 0.300 | 1.093 | 0.928 | 0.030 | 0.000 | 1.569 | 1.687 | 0.480 | 6.088 | 12.114 |
| 9 | branch | 0.300 | 0.824 | 0.927 | 0.030 | 0.000 | 1.549 | 1.688 | 0.480 | 5.798 | 11.825 |
| 8 | main | 0.300 | 1.078 | 0.847 | 0.030 | 0.000 | 1.859 | 1.160 | 0.480 | 5.755 | 11.767 |
| 8 | branch | 0.300 | 0.821 | 0.849 | 0.030 | 0.000 | 1.899 | 1.164 | 0.480 | 5.545 | 11.556 |

Mix 11.940 -> 11.690 s. Residual after P2 (bay / rover roll / rover pitch, mm): 9 0.182 / 0.043 /
0.431 -> 0.098 / 0.058 / 0.410; 8 0.026 / 0.092 / 0.292 -> 0.042 / 0.106 / 0.301. The 8's P6 is
+0.040 s: its seat creep (v_seat) 0.304 -> 0.346 s.

P2's acceleration cap scanned (probe, not in the tree; mix/accel_*.txt):

| cap m/s^2 | 0.568 (main) | 0.6 | 0.7 | 0.8 | 0.9 | 1.0 (branch) |
|---|---|---|---|---|---|---|
| mix s | 11.940 | 12.035 | 11.903 | 11.912 | 11.752 | 11.690 |
| 9 P2 / P6 | 1.093 / 1.569 | 1.063 / 1.809 | 0.984 / 1.549 | 0.921 / 1.819 | 0.868 / 1.564 | 0.824 / 1.549 |
| 8 P2 / P6 | 1.078 / 1.859 | 1.060 / 1.854 | 0.982 / 1.869 | 0.918 / 1.884 | 0.866 / 1.914 | 0.821 / 1.899 |

The 8's seat creep rises with the cap (0.299 s at 0.6 to 0.346-0.361 s at 0.9-1.0); the 9's
creep switches on and off (0.6, 0.8) at random.

## 100 draws (sweeps/)

| sweep | | within | median | mean | P2 | P3 | P5 (draws) | P6 (creep > 1.75 s) | P7 |
|---|---|---|---|---|---|---|---|---|---|
| 9 @ 300 | main | 100/100 | 6.882 | 6.680 | 1.076 | 0.929 | 0.645 (59) | 1.557 | 1.663 |
| 9 @ 300 | branch | 100/100 | 6.621 | 6.567 | 0.825 | 1.025 | 0.654 (52; 7 over 1.5 s, was 1) | 1.589 | 1.663 |
| 8 @ 300 | main | 100/100 | 5.739 | 5.816 | 1.066 | 0.849 | 0.237 (24) | 1.674 (34) | 1.181 |
| 8 @ 300 | branch | 100/100 | 5.634 | 5.672 | 0.841 | 0.849 | 0.248 (25) | 1.738 (53) | 1.186 |
| 8 @ 500 | main | 100/100 | 5.533 | | 1.111 | 0.754 | 0.000 | 1.739 | 1.136 |
| 8 @ 500 | branch | **99/100** | 5.308 | | 0.861 | 0.754 | 0.001 | 1.759 | 1.135 |

Phase columns are means (8 @ 500: medians). P6's median on the 8 @ 300: 1.584 -> 1.854 s.
8 @ 500 draw 54: Z6 2,994 -> **3,006 / 3,000 N**. The other eight sweeps were not run.

## Why: the ring the faster move leaves

- The 9: 17 draws wait over 1 s in P3 (2 on main). Draw 16 (screens/trace_9_300_d16_P2P3.txt):
  the end rings across and vertically at about 1.9 Hz, ±2.4 mm, decaying slowly through P3
  (1.734 s, main 0.924). That frequency is in none of the shaper's modes (across 1.52, yaw 1.55,
  along 2.92, overhangs 2.73, bounce 3.71). Draw 4: P4's vertical residual is 1.7-1.8 mm against
  `tol_fine` 1.4 mm, so it takes three fine moves (P5 3.40 s; main 0).
- The 8: P6 starts about 0.23 s sooner. More draws then enter the seat creep (363: the end's
  ring after the brake lifts the rim gap): 34 -> 53 draws.
- Screens on the 9 (screens/; the 22 draws that lost over 0.15 s plus 10 others, so the means
  are biased against the branch). Mean s: main 6.384, branch 7.022. With across added to the
  drive's shaper: worse on draws 3 and 47. With the bay's mode (6.4 Hz): 6.900. With bounce:
  6.797. On a 20-draw subset: main 6.395, branch 7.374, yaw 6.986, yaw + across 7.265, a 0.8
  m/s^2 cap 6.874. None comes back to main's P3 or P5.

## R5: the drive force P2 uses (zero-error draw, mix/)

| case | peak |a0| N (phase) | of 9,227 | traction (force / weight on the wheels) |
|---|---|---|---|
| flat, 9 / 8 | 2,919 / 2,818 (P2) | 31.6 / 30.5 % | 0.144 / 0.142 |
| +15 % (placed bay uphill), 9 / 8 | 5,781 / 5,632 (P2) | 62.6 / 61.0 % | 0.288 / 0.287 |
| -15 %, 9 / 8 | 5,929 / 5,759 (P2) | 64.3 / 62.4 % | 0.295 / 0.293 |

The entry is unchanged (2,632 / 2,568 N, 6.027 / 6.012 s): it is steering-bound, as 327 found.
Sweep maxima: 3,303 N (9 @ 300 d52), 3,226 N (8 @ 300 d52), 3,316 N (8 @ 500 d52).
