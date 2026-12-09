# Task 388: P1's snapshot in the entry's settle, corrected by the grip IMU

`--p1-imu` (on by default; `--no-p1-imu` is main before it, byte-identical to its `records/mix_sweep.txt`).
The camera captures back to back from the end of the entry's motion (task 253's captures). P2 starts
at the hand-over, when the sensed bound is met, from the latest capture that is over by then.
That capture is corrected from what the rover senses (`field_placement/p1_imu.h`):

- **Turn:** the grip IMU's rates (with noise and bias, as `SwayDamper` reads them) are integrated from
  the capture's middle to the hand-over. The neck and the saddle are moved by that turn about the grip, at
  the controller's own reaches (EndY, FarY).
- **Along:** the grip's shift from rest is −(f − f_rest)/ω². Here f is the IMU's specific force along,
  averaged over 20 ms about the capture's middle. f_rest is its mean over whole periods of the settle.
  ω is the surge the controller's shapers take from the site's sensed modes. Without this step, 9 @ 500
  d52 put the end 0.86 mm past the neck's tip in P3 at 2,293 N.
- **Surge damper's bias:** this was P1's 0.30 s mean. With P1 at 0 s it came from one sample, and the
  drive's hold drifted by about 2 mm (9 @ 150 d56: the end 0.46 mm from the tip at P4, against an aim of
  3 mm). It is now the same mean taken over the settle's last 0.30 s after the motion, from the same sensors.

Across and vertical shifts of the grip are not corrected. Nothing is read from the scene. There is no
per-type or per-tyre constant. When the settle is shorter than one capture, P2 waits for the end of the
capture under way (P1 0.10-0.25 s; 8 and 9 @ 500).

`--each` lines carry `P1 at P4 z / pitch / x / tip`. This is the snapshot's error as the scene's truth
gives it at P4's start (`AimError`): z and pitch less what P2 aimed at, the across offset, and the neck's
tip from the end face along its axis (P2 aims 3 mm). It includes P2's own residual and the snapshot's
noise (σ 0.08 mm, 0.05° a rotation).

## Sweeps (`sweeps/`, seed 1, 100 draws; 300 kN/m from `--mix --sweep 100`)

Before is `--no-p1-imu`, after is the default. Settle is the entry's median. P1→P2 is P1's median.
Placed is the median with the entry. Fine moves counts draws whose P5 is over 0.1 s. The drive force,
at its cap by design, is left out of the tightest margins.

| sweep | within before → after | settle s | P1→P2 s | placed s (with entry) | fine moves | three tightest after (draw) |
|---|---|---|---|---|---|---|
| 9 @ 150 | 100/100 → 100/100 | 1.671 → 1.671 | 0.300 → 0.000 | 14.826 → 14.469 (-0.357) | 75 → 77 | drive travel 0.3701/0.4 92.5 % (d94); axial 1372/1500 91.5 % (d42); cradle Z7 force 2651/3000 88.4 % (d47) |
| 8 @ 150 | 100/100 → 100/100 | 1.787 → 1.787 | 0.300 → 0.000 | 14.148 → 13.883 (-0.265) | 65 → 67 | cradle Z6 force 2897/3000 96.6 % (d39); drive travel 0.3708/0.4 92.7 % (d94); cradle Z2 height over its top 1.909/2.2 86.8 % (d34) |
| 9 @ 200 | 100/100 → 100/100 | 1.130 → 1.130 | 0.300 → 0.000 | 15.206 → 14.834 (-0.372) | 64 → 57 | drive travel 0.3703/0.4 92.6 % (d94); cradle Z3 height over its top 1.91/2.2 86.8 % (d34); cradle Z7 height over its top 1.909/2.2 86.8 % (d34) |
| 8 @ 200 | 100/100 → 100/100 | 1.217 → 1.217 | 0.300 → 0.000 | 14.451 → 14.191 (-0.260) | 54 → 57 | drive travel 0.3707/0.4 92.7 % (d94); cradle Z6 force 2704/3000 90.1 % (d54); cradle Z2 height over its top 1.909/2.2 86.8 % (d34) |
| 9 @ 300 | 100/100 → 100/100 | 0.616 → 0.616 | 0.300 → 0.000 | 13.045 → 12.731 (-0.314) | 59 → 61 | drive travel 0.3705/0.4 92.6 % (d94); cradle Z3 force 2729/3000 91.0 % (d21); cradle Z7 force 2699/3000 90.0 % (d2) |
| 8 @ 300 | 100/100 → 100/100 | 0.602 → 0.602 | 0.300 → 0.000 | 11.855 → 11.560 (-0.295) | 24 → 23 | cradle Z6 force 2844/3000 94.8 % (d36); drive travel 0.3706/0.4 92.7 % (d94); cradle Z2 height over its top 1.909/2.2 86.8 % (d34) |
| 9 @ 400 | 100/100 → 100/100 | 0.606 → 0.606 | 0.300 → 0.000 | 12.883 → 12.535 (-0.348) | 20 → 11 | axial 1407/1500 93.8 % (d62); drive travel 0.3705/0.4 92.6 % (d94); cradle Z3 height over its top 1.909/2.2 86.8 % (d34) |
| 8 @ 400 | 100/100 → 100/100 | 1.371 → 1.371 | 0.300 → 0.000 | 13.010 → 12.711 (-0.299) | 6 → 5 | drive travel 0.3705/0.4 92.6 % (d94); cradle Z6 force 2725/3000 90.8 % (d34); cradle Z2 height over its top 1.909/2.2 86.8 % (d34) |
| 9 @ 500 | 100/100 → 100/100 | 0.196 → 0.196 | 0.300 → 0.104 | 12.166 → 11.565 (-0.601) | 45 → 38 | cradle Z3 force 2822/3000 94.1 % (d47); drive travel 0.3707/0.4 92.7 % (d94); cradle Z7 force 2705/3000 90.2 % (d82) |
| 8 @ 500 | 100/100 → 100/100 | 0.191 → 0.191 | 0.300 → 0.109 | 11.147 → 10.935 (-0.212) | 3 → 0 | cradle Z6 force 2996/3000 99.9 % (d37); axial 1426/1500 95.1 % (d82); drive travel 0.3707/0.4 92.7 % (d94) |

## R2: P1's error at P4 in truth, 9 @ 300 (the `--mix --sweep 100` draws of the 9)

| 9 @ 300, 100 draws | z error median (abs) | z p95 (abs) | pitch median (abs) | pitch p95 (abs) | z > tol_fine 1.4 mm | fine moves |
|---|---|---|---|---|---|---|
| before (`--no-p1-imu`) | 1.014 mm | 2.103 mm | 0.435 mrad | 1.694 mrad | 31 | 59 |
| after | 0.863 mm | 2.025 mm | 0.662 mrad | 1.896 mrad | 27 | 61 |

The correction keeps the snapshot's error where waiting for P1 had it. The z error over tol_fine
(1.4 mm) is 31 → 27 draws, and fine moves are 59 → 61. The pitch error is up 0.23 mrad in median
(the ring left at the hand-over; the tolerance is 3.5 mrad).

## `--mix` (`mix/`) and the mix sweep

| | before | after |
|---|---|---|
| `--mix`, s a bay (9 / 8) | 11.940 (12.114 / 11.767) | **11.498** (11.791 / 11.206) |
| without the entry | 5.921 | 5.479 |
| `--mix --sweep 100`, placed medians with the entry (9 / 8), their mean | 13.045 / 11.855, 12.450 | 12.731 / 11.560, **12.146** (−0.305) |
| the same, hand-over to release, mean of the 200 draws | 6.249 | 5.960 (−0.288) |

## R5 (`--bound-less-plan`, off)

The along part of the hand-over bound now reads the specific force less the drive's planned
acceleration (`entry_sway.h`). On `--mix` it shortens both entries by 0.05 s, but the 8's release grows
by 0.146 s: 11.498 → 11.522 s (`mix/mix_r5.txt`). In single draws it moved the settle only for 9 @ 300
d0 (0.618 → 0.536 s). It was not swept and is not in the default.
