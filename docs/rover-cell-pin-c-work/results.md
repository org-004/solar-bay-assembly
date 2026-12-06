# AC3: v41 and the finalist f, three bays, seeds 1 and 2 (analyze.py mix)

| layout | seed | cycle_s at 9 | cycle_s at 8 | mix s a module | Δ9 | Δ8 | Δ mix |
|---|---:|---:|---:|---:|---:|---:|---:|
| rover_cell_v13 | 1 | 414.51 | 377.11 | 46.57 | +0.00 | +0.00 | +0.00 |
| rover_cell_v13 | 2 | 414.75 | 377.86 | 46.62 | +0.00 | +0.00 | +0.00 |
| rover_cell_v13_f | 1 | 408.87 | 377.00 | 46.23 | -5.64 | -0.11 | -0.34 |
| rover_cell_v13_f | 2 | 411.27 | 380.11 | 46.55 | -3.47 | +2.26 | -0.07 |

# Bay 0 per stage and pin arm (analyze.py stage): work, moves, legs, waits

## rover_cell_v13, seed 1

| stage | span | arm | work | moves | legs | waits on (s) |
|---|---:|---|---:|---:|---:|---|
| 1 | 149.8 | pin_arm_a | 62.0 | 27.0 | 10.3 | pass pin_arm_b 10.5, step of module_arm_a 40.1 |
| 1 | 149.8 | pin_arm_b | 39.0 | 35.0 | 7.5 | step of module_arm_a 67.3, step of pin_arm_a 1.1 |
| 1 | 149.8 | pin_arm_c | 7.0 | 12.0 | 1.8 | pass bolt_arm 26.7, step of pin_arm_a 102.3 |
| 2 | 114.0 | pin_arm_a | 58.0 | 28.1 | 10.3 | pass pin_arm_b 2.8, step of module_arm_a 14.9 |
| 2 | 114.0 | pin_arm_b | 35.0 | 18.6 | 7.1 | pass pin_arm_a 2.2, step of module_arm_a 48.8, step of pin_arm_a 2.3 |
| 2 | 114.0 | pin_arm_c | 3.0 | 6.4 | 0.7 | step of pin_arm_a 103.9 |
| 3 | 127.6 | pin_arm_a | 32.0 | 23.7 | 7.1 | other: bay out 6.4, pass module_arm_a 0.8, pass pin_arm_c 31.8, step of module_arm_a 15.5, step of pin_arm_b 10.4 |
| 3 | 127.6 | pin_arm_b | 49.0 | 22.4 | 9.2 | other: bay out 6.5, pass module_arm_a 2.2, pass pin_arm_a 4.8, step of module_arm_a 33.6 |
| 3 | 127.6 | pin_arm_c | 15.0 | 14.6 | 4.2 | pass pin_arm_b 44.2, step of pin_arm_a 49.4 |

## rover_cell_v13, seed 2

| stage | span | arm | work | moves | legs | waits on (s) |
|---|---:|---|---:|---:|---:|---|
| 1 | 151.4 | pin_arm_a | 62.0 | 28.2 | 10.3 | pass pin_arm_b 10.8, step of module_arm_a 40.2 |
| 1 | 151.4 | pin_arm_b | 39.0 | 34.7 | 7.5 | step of module_arm_a 68.0, step of pin_arm_a 2.2 |
| 1 | 151.4 | pin_arm_c | 7.0 | 10.8 | 1.8 | pass bolt_arm 26.7, step of pin_arm_a 105.1 |
| 2 | 114.1 | pin_arm_a | 58.0 | 28.0 | 10.3 | pass pin_arm_b 3.0, step of module_arm_a 14.9 |
| 2 | 114.1 | pin_arm_b | 35.0 | 18.7 | 7.1 | pass pin_arm_a 2.0, step of module_arm_a 48.8, step of pin_arm_a 2.5 |
| 2 | 114.1 | pin_arm_c | 3.0 | 6.8 | 0.7 | step of pin_arm_a 103.6 |
| 3 | 129.7 | pin_arm_a | 32.0 | 23.1 | 7.1 | other: bay out 7.2, pass module_arm_a 0.5, pass pin_arm_c 32.0, step of module_arm_a 16.0, step of pin_arm_b 11.8 |
| 3 | 129.7 | pin_arm_b | 49.0 | 23.5 | 9.2 | other: bay out 6.1, pass module_arm_a 3.8, pass pin_arm_a 3.8, step of module_arm_a 34.3 |
| 3 | 129.7 | pin_arm_c | 15.0 | 14.6 | 4.2 | pass pin_arm_b 46.0, step of pin_arm_a 49.9 |

## rover_cell_v13_f, seed 1

| stage | span | arm | work | moves | legs | waits on (s) |
|---|---:|---|---:|---:|---:|---|
| 1 | 149.6 | pin_arm_a | 62.0 | 27.2 | 10.3 | pass pin_arm_b 10.0, step of module_arm_a 40.1 |
| 1 | 149.6 | pin_arm_b | 39.0 | 34.9 | 7.5 | step of module_arm_a 67.3, step of pin_arm_a 0.9 |
| 1 | 149.6 | pin_arm_c | 7.0 | 11.9 | 1.8 | pass bolt_arm 26.7, step of pin_arm_a 102.2 |
| 2 | 115.0 | pin_arm_a | 53.0 | 26.3 | 9.3 | pass pin_arm_b 2.8, step of module_arm_a 14.9, step of pin_arm_c 8.7 |
| 2 | 115.0 | pin_arm_b | 35.0 | 18.4 | 7.1 | pass pin_arm_a 4.0, step of module_arm_a 48.9, step of pin_arm_a 1.6 |
| 2 | 115.0 | pin_arm_c | 8.0 | 7.3 | 0.7 | step of pin_arm_a 99.1 |
| 3 | 122.6 | pin_arm_a | 32.0 | 22.8 | 7.1 | other: bay out 28.9, pass module_arm_a 1.2, pass pin_arm_c 3.0, step of module_arm_a 16.8, step of pin_arm_b 10.8 |
| 3 | 122.6 | pin_arm_b | 39.0 | 17.4 | 6.6 | other: bay out 2.0, pass module_arm_a 2.8, pass pin_arm_a 4.0, step of module_arm_a 35.7, step of pin_arm_c 15.1 |
| 3 | 122.6 | pin_arm_c | 25.0 | 17.4 | 5.2 | pass pin_arm_b 15.8, step of pin_arm_a 51.2, step of pin_arm_b 8.1 |

## rover_cell_v13_f, seed 2

| stage | span | arm | work | moves | legs | waits on (s) |
|---|---:|---|---:|---:|---:|---|
| 1 | 151.8 | pin_arm_a | 62.0 | 27.9 | 10.3 | pass pin_arm_b 10.8, step of module_arm_a 40.9 |
| 1 | 151.8 | pin_arm_b | 39.0 | 35.1 | 7.5 | pass pin_arm_a 0.2, step of module_arm_a 68.0, step of pin_arm_a 2.0 |
| 1 | 151.8 | pin_arm_c | 7.0 | 11.7 | 1.8 | pass bolt_arm 26.7, step of pin_arm_a 104.6 |
| 2 | 116.2 | pin_arm_a | 53.0 | 27.7 | 9.3 | pass pin_arm_b 3.0, step of module_arm_a 14.9, step of pin_arm_c 8.4 |
| 2 | 116.2 | pin_arm_b | 35.0 | 19.6 | 7.1 | pass pin_arm_a 3.0, step of module_arm_a 49.4, step of pin_arm_a 2.2 |
| 2 | 116.2 | pin_arm_c | 8.0 | 6.0 | 0.7 | step of pin_arm_a 101.6 |
| 3 | 125.0 | pin_arm_a | 32.0 | 22.8 | 7.1 | other: bay out 29.2, pass module_arm_a 0.8, pass pin_arm_b 0.8, pass pin_arm_c 3.5, step of module_arm_a 16.2, step of pin_arm_b 12.7 |
| 3 | 125.0 | pin_arm_b | 39.0 | 18.0 | 6.6 | other: bay out 2.0, pass module_arm_a 4.8, pass pin_arm_a 4.5, step of module_arm_a 35.0, step of pin_arm_c 15.1 |
| 3 | 125.0 | pin_arm_c | 25.0 | 17.9 | 5.2 | pass pin_arm_b 18.0, step of pin_arm_a 50.2, step of pin_arm_b 8.7 |

## rover_cell_v13_m8, seed 1

| stage | span | arm | work | moves | legs | waits on (s) |
|---|---:|---|---:|---:|---:|---|
| 1 | 149.1 | pin_arm_a | 62.0 | 30.0 | 10.2 | pass pin_arm_b 5.5, step of module_arm_a 41.4 |
| 1 | 149.1 | pin_arm_b | 39.0 | 29.5 | 7.5 | pass pin_arm_a 2.8, step of module_arm_a 66.6, step of pin_arm_a 3.7 |
| 1 | 149.1 | pin_arm_c | 7.0 | 11.9 | 1.8 | pass bolt_arm 26.7, step of pin_arm_a 101.7 |
| 2 | 118.0 | pin_arm_a | 58.0 | 28.1 | 10.3 | pass pin_arm_b 6.8, step of module_arm_a 14.9 |
| 2 | 118.0 | pin_arm_b | 35.0 | 26.6 | 6.4 | step of module_arm_a 48.6, step of pin_arm_a 1.5 |
| 2 | 118.0 | pin_arm_c | 3.0 | 6.4 | 0.7 | step of pin_arm_a 107.9 |
| 3 | 90.5 | pin_arm_a | 32.0 | 19.2 | 7.4 | pass module_arm_a 1.0, pass pin_arm_c 3.5, step of module_arm_a 16.2, step of pin_arm_b 11.2 |
| 3 | 90.5 | pin_arm_b | 23.0 | 15.1 | 4.3 | other: bay out 10.6, pass pin_arm_a 3.0, step of module_arm_a 34.6 |
| 3 | 90.5 | pin_arm_c | 9.0 | 10.4 | 2.5 | other: bay out 5.3, pass pin_arm_b 15.2, step of pin_arm_a 48.1 |

## rover_cell_v13_m8, seed 2

| stage | span | arm | work | moves | legs | waits on (s) |
|---|---:|---|---:|---:|---:|---|
| 1 | 150.2 | pin_arm_a | 62.0 | 29.3 | 10.2 | pass pin_arm_b 7.2, step of module_arm_a 41.5 |
| 1 | 150.2 | pin_arm_b | 39.0 | 29.7 | 7.5 | pass pin_arm_a 3.0, step of module_arm_a 67.6, step of pin_arm_a 3.5 |
| 1 | 150.2 | pin_arm_c | 7.0 | 11.0 | 1.8 | pass bolt_arm 26.7, step of pin_arm_a 103.8 |
| 2 | 118.1 | pin_arm_a | 58.0 | 28.0 | 10.3 | pass pin_arm_b 7.0, step of module_arm_a 14.9 |
| 2 | 118.1 | pin_arm_b | 35.0 | 25.3 | 6.4 | step of module_arm_a 48.9, step of pin_arm_a 2.5 |
| 2 | 118.1 | pin_arm_c | 3.0 | 6.8 | 0.7 | step of pin_arm_a 107.6 |
| 3 | 90.6 | pin_arm_a | 32.0 | 18.5 | 7.4 | pass module_arm_a 1.8, pass pin_arm_c 4.0, step of module_arm_a 15.7, step of pin_arm_b 11.2 |
| 3 | 90.6 | pin_arm_b | 23.0 | 15.4 | 4.3 | other: bay out 9.8, pass pin_arm_a 3.0, step of module_arm_a 35.1 |
| 3 | 90.6 | pin_arm_c | 9.0 | 10.0 | 2.5 | other: bay out 4.7, pass pin_arm_b 15.8, step of pin_arm_a 48.6 |

## rover_cell_v13_f_m8, seed 1

| stage | span | arm | work | moves | legs | waits on (s) |
|---|---:|---|---:|---:|---:|---|
| 1 | 148.7 | pin_arm_a | 62.0 | 30.2 | 10.2 | pass pin_arm_b 5.0, step of module_arm_a 41.3 |
| 1 | 148.7 | pin_arm_b | 39.0 | 29.2 | 7.5 | pass pin_arm_a 2.5, step of module_arm_a 66.6, step of pin_arm_a 3.8 |
| 1 | 148.7 | pin_arm_c | 7.0 | 11.9 | 1.8 | pass bolt_arm 26.7, step of pin_arm_a 101.3 |
| 2 | 119.0 | pin_arm_a | 53.0 | 26.3 | 9.3 | pass pin_arm_b 6.8, step of module_arm_a 14.9, step of pin_arm_c 8.7 |
| 2 | 119.0 | pin_arm_b | 35.0 | 25.6 | 6.4 | pass pin_arm_a 0.8, step of module_arm_a 49.5, step of pin_arm_a 1.8 |
| 2 | 119.0 | pin_arm_c | 8.0 | 7.3 | 0.7 | step of pin_arm_a 103.0 |
| 3 | 89.9 | pin_arm_a | 32.0 | 18.7 | 7.4 | pass module_arm_a 0.8, pass pin_arm_c 3.8, step of module_arm_a 16.1, step of pin_arm_b 11.2 |
| 3 | 89.9 | pin_arm_b | 23.0 | 13.4 | 4.3 | other: bay out 10.7, pass pin_arm_a 4.0, step of module_arm_a 34.6 |
| 3 | 89.9 | pin_arm_c | 9.0 | 10.9 | 2.5 | other: bay out 4.8, pass pin_arm_b 14.8, step of pin_arm_a 48.1 |

## rover_cell_v13_f_m8, seed 2

| stage | span | arm | work | moves | legs | waits on (s) |
|---|---:|---|---:|---:|---:|---|
| 1 | 150.0 | pin_arm_a | 62.0 | 29.4 | 10.2 | pass pin_arm_b 7.0, step of module_arm_a 41.4 |
| 1 | 150.0 | pin_arm_b | 39.0 | 29.7 | 7.5 | pass pin_arm_a 2.8, step of module_arm_a 67.6, step of pin_arm_a 3.5 |
| 1 | 150.0 | pin_arm_c | 7.0 | 11.3 | 1.8 | pass bolt_arm 26.7, step of pin_arm_a 103.2 |
| 2 | 120.1 | pin_arm_a | 53.0 | 27.5 | 9.3 | pass pin_arm_b 7.0, step of module_arm_a 14.9, step of pin_arm_c 8.4 |
| 2 | 120.1 | pin_arm_b | 35.0 | 25.7 | 6.4 | pass pin_arm_a 0.8, step of module_arm_a 49.9, step of pin_arm_a 2.4 |
| 2 | 120.1 | pin_arm_c | 8.0 | 6.0 | 0.7 | step of pin_arm_a 105.5 |
| 3 | 91.3 | pin_arm_a | 32.0 | 18.5 | 7.4 | pass module_arm_a 1.8, pass pin_arm_c 4.0, step of module_arm_a 16.2, step of pin_arm_b 11.4 |
| 3 | 91.3 | pin_arm_b | 23.0 | 16.0 | 4.3 | other: bay out 10.3, pass pin_arm_a 2.0, step of module_arm_a 35.7 |
| 3 | 91.3 | pin_arm_c | 9.0 | 10.7 | 2.5 | other: bay out 4.8, pass pin_arm_b 15.2, step of pin_arm_a 49.2 |
