# The order of module sets under take_ahead (run 208): no order beats v35's

Base: `rover_cell_v8_ta` (v35, chosen; 456.17 s at 9 modules, its twin `rover_cell_v8_ta_m8`
419.77 s at 8; mix (cycle_s 8 + cycle_s 9) / 17 = **51.53 s a module**). v35's order is run 142's
(`0,2,1, 3,5,4, 7,6,8`), chosen when a module's take still waited for its rails' bolts.
Result: **a negative one.** Every other per-stage order tried loses at both bay types; the
closest, `021 453 768`, mixes 52.85 s a module (+1.32; seed 2 52.80). Nothing was registered.

## How the candidates were chosen

- Stages are separable: a stage's bay-0 span (clamp or transfer end to the next transfer) depends
  only on its own order (columns "stages" below: a stage not changed keeps v35's span to 0.1 s,
  and `012 345 678`'s spans are the three single-stage spans). So the search is per stage:
  every one of the 6 orders of each stage with the other two at v35's (5 + 5 + 5 candidates),
  then the order 192's waits point to in all three stages at once (each set in its rails' bolt
  order, `012 345 678`). 142 tried 4 orders on one type.
- Each candidate is planned at 9 and at 8 modules, three bays, seed 1, `sample_s` 0.01, every
  plan complete and verified. The 8-module twin is `make_m8.py`'s, whose rule always orders
  stage 3 at 8 as 6,7: the stage-3 candidates' twins are v35_m8's layout data exactly, so their
  8-module figure is v35_m8's. Stage 3 at 8 as 7,6 was planned on its own (`m8 S3 7,6`).
- Run 188's swage split on v35's order (R4), both types.

## Candidates (seed 1)

| candidate | order (S1 S2 S3) | cycle_s 9 | cycle_s 8 | mix s/module | vs v35 | bay-0 stages 1/2/3 at 9 (s) | how chosen |
|---|---|---:|---:|---:|---:|---|---|
| v35 (base) | 021 354 768 | 456.17 | 419.77 | 51.53 | +0.00 | 153.8/134.2/143.0 | v35 = run 142's order |
| o012354768 | 012 354 768 | 472.82 | 435.49 | 53.43 | +1.90 | 170.5/134.2/143.0 | S1 in bolt order |
| o102354768 | 102 354 768 | 480.90 | 438.73 | 54.10 | +2.57 | 178.0/134.2/143.0 | S1 |
| o120354768 | 120 354 768 | 467.71 | 431.50 | 52.89 | +1.37 | 164.8/134.2/143.0 | S1, pin_arm_a's 2nd module first |
| o201354768 | 201 354 768 | 500.63 | 467.09 | 56.92 | +5.40 | 197.9/134.2/143.0 | S1 single module first (130) |
| o210354768 | 210 354 768 | 503.83 | 465.34 | 57.01 | +5.48 | 201.5/134.2/143.0 | S1 reversed |
| o021345768 | 021 345 768 | 470.29 | 438.36 | 53.45 | +1.92 | 153.8/153.9/143.0 | S2 in bolt order |
| o021435768 | 021 435 768 | 473.95 | 441.64 | 53.86 | +2.33 | 153.8/155.0/143.0 | S2 |
| o021453768 | 021 453 768 | 469.33 | 429.13 | 52.85 | +1.32 | 153.8/150.2/143.0 | S2 |
| o021534768 | 021 534 768 | 503.39 | 463.43 | 56.87 | +5.35 | 153.8/183.6/143.0 | S2 single first |
| o021543768 | 021 543 768 | 505.81 | 469.31 | 57.36 | +5.83 | 153.8/185.6/143.0 | S2 reversed |
| o021354678 | 021 354 678 | 470.36 | 419.77 | 52.36 | +0.83 | 153.8/134.2/157.1 | S3 in bolt order (142's c4) (m8 = v35_m8: same layout data) |
| o021354687 | 021 354 687 | 468.36 | 419.77 | 52.24 | +0.72 | 153.8/134.2/155.3 | S3 (m8 = v35_m8: same layout data) |
| o021354786 | 021 354 786 | 472.08 | 419.77 | 52.46 | +0.94 | 153.8/134.2/159.3 | S3 pin_arm_b's two first (m8 = v35_m8: same layout data) |
| o021354867 | 021 354 867 | 468.28 | 419.77 | 52.24 | +0.71 | 153.8/134.2/155.6 | S3 (m8 = v35_m8: same layout data) |
| o021354876 | 021 354 876 | 485.83 | 419.77 | 53.27 | +1.74 | 153.8/134.2/170.7 | S3 reversed (m8 = v35_m8: same layout data) |
| o012345678 | 012 345 678 | 501.13 | 454.07 | 56.19 | +4.66 | 170.5/153.9/157.1 | all stages in bolt order |
| m8 S3 7,6 | (8 only) 021 354 76 | (456.17) | 451.19 | 53.37 | +1.85 | 153.8/134.2/143.0 | S3 at 8 reversed (make_m8's rule gives 6,7) |
| swage split | 021 354 768 + 188 split | 470.66 | 439.66 | 53.55 | +2.02 | 162.1/137.0/148.0 | R4 |

Seed 2 of the two closest (s): `o120354768` 464.60 / 432.03 (mix 52.74), `o021453768`
468.55 / 428.97 (mix 52.80); v35 453.93 / 419.13 (run 192).

## Why v35's order holds under take_ahead

`tools/time/account.py` on bay 0 of each plan: in every stage the critical path is the rails up to
the first set module's second rail, that rail's bolt, the set, then the serial work of the pin arm
that has two of the stage's modules (stage 1: pin_arm_a on 0 and 1, then pin_arm_b's swages of
module 1; stage 2: pin_arm_a on 3 and 4; stage 3: pin_arm_b on 7 and 8, 95.8 s). v35 sets that
arm's first module first, the earliest its bolts allow; its second module is set while the arm is
still on the first, so the arm never waits for it. Any other first module either needs a later
rail's bolt (`021 354 687`: module 8, set second, waits for rail 9's bolt and pin_arm_b's 81.5 s start there, stage 3 +12.3 s) or leaves the other
pin arm's module to be set last, and that module's work then ends the stage (`012`: module 2 set
at 100 s, 78 s of pin_arm_b after it, stage 1 +16.7 s). The ~100 s a bay module_arm_a holds a
module (192) is the wait for the first set's bolts in each stage, which no order removes.

## Reproduce

```
python3 -I docs/rover-cell-order/make_orders.py OUT 021453768 ...   # candidates and their twins
cd bazel-bin/layout/plan_layout.runfiles/_main
LAYOUT_DIR=OUT ../../plan_layout rover_cell_v8_ta_o021453768 --seed 1 --summary --out P.json
```

Planned at `b888710` with two planners of 2 cores each (taskset), 380-1,530 s a plan (median
about 650 s), no memory kill; 206 (`89abf2d`) re-plans single-count plans byte-identical.
