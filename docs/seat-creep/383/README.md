# Task 383: removing P6's seat creep from what the rover senses (nothing landed)

Branch `org/383-seat-creep`, on `main` 9d96389 (task 330). The branch's controller is main's
unless an environment probe is set (`--mix` 11.9402 s, identical). Every file here starts with
its command; `p6_table.sh` and `sweep_summary.sh` are task 363's.

## Outcome

No sensed variant held the 8-module bay at 500 kN/m with main's shapers (`--site-place 1.993`)
within every limit and also cut `--mix` by 0.10 s or more. Per the task's constraint nothing was
landed; this closes the creep as a lever until P7's margins at 8 @ 500 or the site's sensed
place are made robust.

## Baseline (main after 330)

`b8_500_place1.993.txt`: 8 @ 500 pinned, 100/100 within, creep (P6 > 1.75 s) 41 of 100, P6
median 1.739 s, release median 5.533 s; tightest Z6 2,997 / 3,000 N (d39), axial 1,349 N (d82).
The sensed place is 1.993 unpinned too, so this is also main's unpinned 8 @ 500.

## What the creep is (traces/)

After the brake (150 -> 20 -> 2 mm/s) the rover's body surges on its tyres: the carriage's
encoder moves at 1-5 mm/s while the camera's rim gap stays 0.25-0.45 mm, and the end falls up to
0.6 mm behind its command (`end-cmd`). The 2 mm/s crawl then needs 0.24-0.33 s more. What the
creep's wait buys at 8 @ 500 is a smaller ring in the masts' forces when P7.1 starts (pitch-axis
force range over 0.3 s: 290-360 N on main against 400-520 N without the wait,
`screens/m5.txt`, `screens/g5.txt`). P7.1's Z6 peak (the far end landing on its saddle)
moves by +-50 N with that ring's phase. Averaging P7's saddle reading over 0.4 s instead of
15 ms (a probe since removed) changed Z6 by only 8-15 N: the cause is the ring, not the sensing.

## Variants (screens/: 8 @ 500 pinned, main's tightest draws d25-d96 and d82; mix/)

| variant | what decides | worst screened draw | `--mix` s (main 11.940) |
|---|---|---|---|
| zone 0.55 (363) | command's place | Z6 3,041 d39 | 11.770 |
| G: gap servo, crawl + 10/20/40 per s of the camera's gap | camera gap | Z6 2,979 d28; axial 1,360 d82 (20/s) | 11.900 / 11.897 / 11.879 |
| S: seat zone on the camera's gap 0.3 mm (command zone 0.1) | camera gap | Z6 3,053 d39; axial 1,630 d82 | 11.770 |
| S + P7 braking 0.8 m/s^2 | camera gap | axial 1,719 d82 (P7.2) | 12.501 (site place flips to robust, 1.164) |
| S + rate gate (P6 ends when the gap's rate is < 3 mm/s) + braking 0.8 | camera gap and its rate | Z6 2,934 d39 (5 draws, all within) | 12.540 (site place 1.123-1.199: robust shapers) |
| S + rate gate, braking 1.0 | as above | Z6 3,014 d34 | 12.496 (flips) |
| surge damper 0.05 / 0.06 s (sensed force balance) | body's speed | Z6 3,009-3,010 d39; axial 1,686 d25 (0.06) | 11.727 (0.06, place 0.954: 0.004 inside) |
| surge 0.06 + braking 0.8 | body's speed | axial 1,686 d25 (P6 seat: the end leads its command by 1.3 mm and meets the shoulder at 10 mm/s) | 11.835 |
| surge 0.04 + braking 0.8 | body's speed | axial 1,633 d82 | not run |
| zone 0.55 + surge 0.06 + braking 0.8 | mixed | axial 2,004 d25 (seat) | 13.404 (flips) |
| surge 0.06 + braking 0.8 + S | mixed | P6 2.0-2.5 s (slower than main) | 13.380 (flips) |
| G 20/s + surge 0.04 | mixed | Z6 3,023 d28 | 11.875 |

Two things bind every variant. (1) At 8 @ 500 main is at 99.9 % of Z6 and 90 % of axial; any change
in when and how P7 begins moves Z6 by +-50 N and P7.2's or the seat's axial by 10-40 %, so
a single screened draw breaks. (2) Any change to P6's end or to P7 also changes the site's first
bay (robust table) and so the rover's ring-down after its release: at 300 kN/m main senses place
1.021 (window 0.95-1.05) and the variants sense 0.87-1.20. Outside the window the site takes the
robust shapers and `--mix` loses 0.6-0.7 s, which is more than the creep is worth (at most 0.17-0.26 s).

## Probes on the branch (placement_control.cc, seat_speed.h; all off by default)

`SG` gap-servo gain (1/s), `SO` its onset (mm); `SZ` camera seat zone (mm); `RB` rate bound
(mm/s), `RW` its window (s), `HOLD` hold the command while the rate is over the bound inside the
seat band; `DBGP7` prints the state as P7 begins. `placement_control.cc` is 1,018 lines with them
(over the 1,000 cap): not for landing as is.

## The pinned 100-draw sweep of the rate-gate variant

`V_8_500_place1.993.txt`, summary in `sweep_summary.txt` (S + rate gate holding + braking 0.8):
**99/100 within**; creep 41 -> 0 of 100, P6 median 1.739 -> 1.499 s, release median 5.533 ->
5.328 s, placed 11.147 -> 10.954 s; d82 breaks axial, 1,596 / 1,500 N in P7.2 (main 1,349);
next Z6 2,955 N (d34; main 2,997 d39). Without the hold, d82 screened at 881 N but the crawl
then pushes the shoulder (1,168-1,217 N in the seat on `--mix`). Its `--mix` flips the 300 site
place (12.540 s), so it fails the task's `--mix` requirement whatever the sweeps give: the next
lever is the site's mode sensing (place 1.021, 0.029 inside its window on main), not P6.
