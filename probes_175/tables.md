# held-out seeds 175001-175100: 1000 draws (loose 300, nominal 400, tight 300)

## Plan step today

| status | loose | nominal | tight | all | share |
|---|---|---|---|---|---|
| written | 300 | 0 | 0 | 300 | 30.0 % |
| check | 0 | 209 | 107 | 316 | 31.6 % |
| differs | 0 | 0 | 0 | 0 | 0.0 % |
| none | 0 | 191 | 193 | 384 | 38.4 % |

Predicted plannable today: 616 of 1000 = 61.6 % (95 % Wilson 58.5-64.6 %).

## Lacking-move signatures (exact set of moves missing)

The moves the generator names, then those it names once they are added, until it plans (0 draws never do: none).

| signature | count | share | loose | nominal | tight |
|---|---|---|---|---|---|
| (plannable today) | 616 | 61.6 % | 300 | 209 | 107 |
| kr210_only | 115 | 11.5 % | 0 | 77 | 38 |
| pins_+X | 39 | 3.9 % | 0 | 30 | 9 |
| modules_-X | 38 | 3.8 % | 0 | 21 | 17 |
| rails_-X | 28 | 2.8 % | 0 | 22 | 6 |
| kr210_only + modules_-X | 22 | 2.2 % | 0 | 10 | 12 |
| lane4.2_tube>=1.75 | 15 | 1.5 % | 0 | 0 | 15 |
| modules_+X_lane4.2 | 15 | 1.5 % | 0 | 0 | 15 |
| kr210_only + pins_+X | 14 | 1.4 % | 0 | 11 | 3 |
| kr210_only + rails_-X | 14 | 1.4 % | 0 | 10 | 4 |
| lane4.2_tube>=1.75 + modules_+X_lane4.2 | 14 | 1.4 % | 0 | 0 | 14 |
| modules_+X4.0_tube>=1.75 | 10 | 1.0 % | 0 | 0 | 10 |
| kr210_only + lane4.2_tube>=1.75 | 7 | 0.7 % | 0 | 0 | 7 |
| lane4.2_tube>=1.75 + modules_-X | 7 | 0.7 % | 0 | 0 | 7 |
| pins_+X + rails_-X | 5 | 0.5 % | 0 | 4 | 1 |
| kr210_only + lane4.2_tube>=1.75 + modules_+X_lane4.2 | 4 | 0.4 % | 0 | 0 | 4 |
| kr210_only + modules_+X_lane4.2 | 4 | 0.4 % | 0 | 0 | 4 |
| modules_-X + pins_+X | 4 | 0.4 % | 0 | 2 | 2 |
| modules_-X + ur10e_pins_-X_no_kr20 | 4 | 0.4 % | 0 | 1 | 3 |
| bays_+Y_pins_+Y_floor + modules_-X | 3 | 0.3 % | 0 | 2 | 1 |
| bays_+Y_pins_+Y_floor + kr210_only + modules_-X | 2 | 0.2 % | 0 | 1 | 1 |
| kr210_only + lane4.2_tube>=1.75 + modules_-X + pins_+X | 2 | 0.2 % | 0 | 0 | 2 |
| kr210_only + lane4.2_tube>=1.75 + rails_-X | 2 | 0.2 % | 0 | 0 | 2 |
| kr210_only + modules_+X4.0_tube>=1.75 | 2 | 0.2 % | 0 | 0 | 2 |
| kr210_only + modules_+X_lane4.2 + rails_-X | 2 | 0.2 % | 0 | 0 | 2 |
| lane4.2_tube>=1.75 + modules_+X_lane4.2 + pins_+X | 2 | 0.2 % | 0 | 0 | 2 |
| modules_+X4.0_tube>=1.75 + pins_+X | 2 | 0.2 % | 0 | 0 | 2 |
| modules_+X_lane4.2 + rails_-X | 2 | 0.2 % | 0 | 0 | 2 |
| modules_-X + rails_-X | 2 | 0.2 % | 0 | 0 | 2 |
| bays_+Y_pins_+Y_floor + kr210_only + rails_-X | 1 | 0.1 % | 0 | 0 | 1 |
| bays_+Y_pins_+Y_floor + rails_-X | 1 | 0.1 % | 0 | 0 | 1 |
| kr210_only + lane4.2_tube>=1.75 + modules_-X | 1 | 0.1 % | 0 | 0 | 1 |
| kr210_only + modules_+X4.0_tube>=1.75 + rails_-X | 1 | 0.1 % | 0 | 0 | 1 |
| (built, still differs) | 0 | 0.0 % | 0 | 0 | 0 |
| **total** | **1000** | 100 % | 300 | 400 | 300 |

## Draws whose signature holds each move

| move | draws | share | loose | nominal | tight |
|---|---|---|---|---|---|
| kr210_only | 193 | 19.3 % | 0 | 109 | 84 |
| modules_-X | 85 | 8.5 % | 0 | 37 | 48 |
| pins_+X | 68 | 6.8 % | 0 | 47 | 21 |
| rails_-X | 58 | 5.8 % | 0 | 36 | 22 |
| lane4.2_tube>=1.75 | 54 | 5.4 % | 0 | 0 | 54 |
| modules_+X_lane4.2 | 43 | 4.3 % | 0 | 0 | 43 |
| modules_+X4.0_tube>=1.75 | 15 | 1.5 % | 0 | 0 | 15 |
| bays_+Y_pins_+Y_floor | 7 | 0.7 % | 0 | 3 | 4 |
| ur10e_pins_-X_no_kr20 | 4 | 0.4 % | 0 | 1 | 3 |

## Gain per move: draws that become plannable (generate.build re-run)

Share of all 1000 draws. Greedy: the move, then the partner that gains most with it, then the third.

| move | alone | + partner 1 | together | + partner 2 | together (three) |
|---|---|---|---|---|---|
| kr210_only | 115 (11.5 %) | modules_-X | 241 (24.1 %) | pins_+X | 317 (31.7 %) |
| modules_-X | 85 (8.5 %) | kr210_only | 241 (24.1 %) | pins_+X | 317 (31.7 %) |
| pins_+X | 57 (5.7 %) | kr210_only | 195 (19.5 %) | modules_-X | 317 (31.7 %) |
| rails_-X | 55 (5.5 %) | kr210_only | 195 (19.5 %) | modules_-X | 315 (31.5 %) |
| modules_+X_lane4.2 | 19 (1.9 %) | kr210_only | 138 (13.8 %) | modules_-X | 252 (25.2 %) |
| lane4.2_tube>=1.75 | 15 (1.5 %) | kr210_only | 137 (13.7 %) | modules_-X | 275 (27.5 %) |
| modules_+X4.0_tube>=1.75 | 12 (1.2 %) | kr210_only | 129 (12.9 %) | modules_-X | 248 (24.8 %) |
| ur10e_pins_-X_no_kr20 | 0 (0.0 %) | kr210_only | 115 (11.5 %) | modules_-X | 241 (24.1 %) |
| bays_+Y_pins_+Y_floor | 0 (0.0 %) | kr210_only | 115 (11.5 %) | modules_-X | 241 (24.1 %) |

## Greedy sequence from today (plannable rate after each move)

| step | move added | newly plannable | plannable rate | loose | nominal | tight |
|---|---|---|---|---|---|---|
| 0 | (today) | - | 61.6 % | 100.0 % | 52.2 % | 35.7 % |
| 1 | kr210_only | 115 | 73.1 % | 100.0 % | 71.5 % | 48.3 % |
| 2 | modules_-X | 126 | 85.7 % | 100.0 % | 89.2 % | 66.7 % |
| 3 | pins_+X | 76 | 93.3 % | 100.0 % | 100.0 % | 77.7 % |
| 4 | lane4.2_tube>=1.75 | 44 | 97.7 % | 100.0 % | 100.0 % | 92.3 % |
| 5 | rails_-X | 23 | 100.0 % | 100.0 % | 100.0 % | 100.0 % |

All 9 moves together: 384 of 384 blocked draws plannable (100.0 % of all).

