# rover_cell_v15_m8, bay 0: planned 355.08 s, model 392.32 s, excess -37.24 s
# phases (planned / model s): tube in 3.42 / 3.42, clamp 5.00 / 5.00, rails 150.53 / 130.56, modules 176.73 / 227.45, end 4.16 / 10.65, transfer 15.24 / 15.24

## Per arm (s, bay window)
| arm | moves | moving planned | model, same moves | excess | legs (approach+retreat) | process | tool changes | waiting | busy % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| module_arm | 21 | 68.9 | 72.6 | -3.7 | 15.0 | 45.0 | 0.0 | 226.2 | 36 |
| pin_arm_a | 37 | 70.5 | 54.2 | +16.3 | 27.8 | 152.0 | 0.0 | 104.7 | 71 |
| pin_arm_b | 26 | 63.0 | 43.0 | +20.0 | 18.2 | 97.0 | 0.0 | 176.9 | 50 |
| bolt_arm | 12 | 26.7 | 24.2 | +2.4 | 6.0 | 54.0 | 0.0 | 268.4 | 24 |
| module_arm_a | 19 | 75.3 | 43.7 | +31.7 | 15.5 | 40.0 | 0.0 | 224.2 | 37 |
| pin_arm_c | 10 | 27.1 | 19.4 | +7.7 | 4.9 | 19.0 | 0.0 | 304.1 | 14 |

## Waiting, by whom or what (s)
| arm | bay out | bolt_arm (passing) | for pin_arm_c to take its pin magazine and park | module_arm | module_arm_a | module_arm_a (passing) | pin_arm_a | pin_arm_a (passing) | pin_arm_b | pin_arm_b (passing) | pin_arm_c (passing) | stage end | transfer | tube in |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| module_arm | 71.0 | 0.8 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 5.5 | 125.3 | 15.2 | 8.4 |
| pin_arm_a | 0.6 | 0.0 | 0.0 | 0.0 | 61.4 | 7.5 | 0.0 | 0.0 | 11.0 | 0.0 | 3.5 | 0.0 | 12.3 | 8.4 |
| pin_arm_b | 10.7 | 0.0 | 0.0 | 0.0 | 124.1 | 0.0 | 6.2 | 15.2 | 0.0 | 0.0 | 0.0 | 0.0 | 12.2 | 8.4 |
| bolt_arm | 63.6 | 0.0 | 0.0 | 181.2 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 15.2 | 8.4 |
| module_arm_a | 52.9 | 0.0 | 27.8 | 10.5 | 0.0 | 0.0 | 0.0 | 2.0 | 0.0 | 0.0 | 0.0 | 107.4 | 15.2 | 8.4 |
| pin_arm_c | 5.4 | 25.0 | 0.0 | 0.0 | 0.0 | 0.0 | 237.4 | 0.0 | 0.0 | 14.8 | 0.0 | 0.0 | 13.1 | 8.4 |

## Critical path (s)
# path covers 355.08 s of 355.08 s
| on the path | moving planned | model, same moves | legs | process | tool changes | waiting/gaps | events | total |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| pin_arm_a | 49.0 | 36.2 | 20.4 | 116.0 | 0.0 | 10.5 | 0.0 | 195.9 |
| pin_arm_b | 14.4 | 7.8 | 4.2 | 23.0 | 0.0 | 3.2 | 0.0 | 44.9 |
| module_arm_a | 30.6 | 17.8 | 6.9 | 20.0 | 0.0 | 29.8 | 0.0 | 87.3 |
| tube in | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 3.4 | 3.4 |
| clamp | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 5.0 | 5.0 |
| transfer | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 15.2 | 15.2 |
| release | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| bay out | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 3.4 | 3.4 |
| all | 94.0 | 61.9 | 31.5 | 159.0 | 0.0 | 43.5 | 27.1 | 355.1 |

## On the path, by kind of step (s)
| kind of step | steps | moving planned | model, same moves | legs | process |
|---|---:|---:|---:|---:|---:|
| pin_arm_a: locate | 16 | 33.0 | 23.6 | 6.7 | 48.0 |
| pin_arm_a: swage | 12 | 15.9 | 12.6 | 8.8 | 36.0 |
| module_arm_a: set module | 4 | 19.0 | 10.2 | 1.9 | 12.0 |
| pin_arm_a: pin | 16 | 0.0 | 0.0 | 5.0 | 32.0 |
| module_arm_a: take module | 4 | 11.6 | 7.6 | 5.0 | 8.0 |
| pin_arm_b: locate | 4 | 9.1 | 6.1 | 1.8 | 12.0 |
| pin_arm_b: swage | 1 | 5.3 | 1.8 | 0.7 | 3.0 |
| pin_arm_b: pin | 4 | 0.0 | 0.0 | 1.8 | 8.0 |

## The path, step by step (arm: steps, s)
-    0.00 ->    3.42 (  3.42) tube in: event
-    3.42 ->    8.42 (  5.00) clamp: event
-    8.42 ->   50.21 ( 41.80) module_arm_a: take module 0, set module 0
-   50.21 ->  133.95 ( 83.74) pin_arm_a: wait, locate 0/0, ..., pin 1/1
-  133.95 ->  142.95 (  8.99) pin_arm_b: wait, swage 1/2
-  142.95 ->  150.57 (  7.62) transfer: event
-  150.57 ->  164.06 ( 13.49) module_arm_a: take module 3, set module 3
-  164.06 ->  260.28 ( 96.23) pin_arm_a: wait, locate 3/0, ..., gap
-  260.28 ->  267.90 (  7.62) transfer: event
-  267.90 ->  299.88 ( 31.98) module_arm_a: take module 6, set module 6, take module 7, set module 7
-  299.88 ->  335.76 ( 35.88) pin_arm_b: wait, locate 7/0, ..., pin 7/1
-  335.76 ->  351.66 ( 15.90) pin_arm_a: wait, swage 7/1, swage 7/0
-  351.66 ->  351.66 (  0.00) release: event
-  351.66 ->  355.08 (  3.42) bay out: event

## The excess over the time model, by cause along the path (s)
| cause | s |
|---|---:|
| moves on the path slower than modelled (planned - model) | +32.11 |
| approach and retreat legs on the path (not timed by the model) | +31.52 |
| waits on the path | +43.51 |
| serialized work: the path's modelled moves, process and events less the model's bay (247.94 - 392.32) | -144.38 |
| total (planned - model) | -37.24 |
