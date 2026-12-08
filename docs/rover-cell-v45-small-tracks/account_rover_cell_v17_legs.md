# rover_cell_v17_legs, bay 0: planned 355.04 s, model 407.56 s, excess -52.53 s
# phases (planned / model s): tube in 3.42 / 3.42, clamp 5.00 / 5.00, rails 143.58 / 133.47, modules 182.53 / 239.86, end 5.28 / 10.57, transfer 15.24 / 15.24

## Per arm (s, bay window)
| arm | moves | moving planned | model, same moves | excess | legs (approach+retreat) | process | tool changes | waiting | busy % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| module_arm | 23 | 64.2 | 72.9 | -8.7 | 15.2 | 50.0 | 0.0 | 225.6 | 36 |
| pin_arm_a | 37 | 54.8 | 35.3 | +19.5 | 22.8 | 152.0 | 0.0 | 125.5 | 65 |
| pin_arm_b | 32 | 52.6 | 35.7 | +16.9 | 18.7 | 123.0 | 0.0 | 160.7 | 55 |
| bolt_arm | 13 | 19.4 | 15.0 | +4.4 | 7.0 | 60.0 | 0.0 | 268.7 | 24 |
| module_arm_a | 21 | 79.4 | 48.3 | +31.1 | 15.6 | 45.0 | 0.0 | 215.0 | 39 |
| pin_arm_c | 12 | 28.6 | 17.9 | +10.7 | 5.7 | 25.0 | 0.0 | 295.8 | 17 |

## Waiting, by whom or what (s)
| arm | bay out | module_arm | module_arm (passing) | module_arm_a | module_arm_a (passing) | pin_arm_a | pin_arm_a (passing) | pin_arm_b | pin_arm_b (passing) | pin_arm_c (passing) | stage end | transfer | tube in |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| module_arm | 87.3 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 114.6 | 15.2 | 8.4 |
| pin_arm_a | 6.1 | 0.0 | 0.0 | 49.8 | 5.2 | 0.0 | 0.0 | 9.9 | 1.2 | 30.5 | 0.0 | 14.2 | 8.4 |
| pin_arm_b | 5.8 | 0.0 | 0.0 | 111.8 | 1.0 | 3.8 | 16.2 | 0.0 | 0.0 | 0.0 | 0.0 | 13.7 | 8.4 |
| bolt_arm | 81.2 | 163.9 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 15.2 | 8.4 |
| module_arm_a | 66.1 | 29.5 | 0.0 | 0.0 | 0.0 | 0.0 | 1.8 | 0.0 | 0.0 | 0.0 | 93.9 | 15.2 | 8.4 |
| pin_arm_c | 0.5 | 0.0 | 0.2 | 0.0 | 0.0 | 231.6 | 0.0 | 0.0 | 41.8 | 0.0 | 0.0 | 13.3 | 8.4 |

## Critical path (s)
# path covers 355.04 s of 355.04 s
| on the path | moving planned | model, same moves | legs | process | tool changes | waiting/gaps | events | total |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| module_arm | 10.5 | 12.0 | 3.1 | 10.0 | 0.0 | 0.0 | 0.0 | 23.5 |
| pin_arm_a | 40.7 | 26.0 | 17.9 | 130.0 | 0.0 | 6.5 | 0.0 | 195.2 |
| module_arm_a | 17.5 | 10.7 | 3.3 | 13.0 | 0.0 | 0.0 | 0.0 | 33.8 |
| pin_arm_c | 11.9 | 7.5 | 4.2 | 18.0 | 0.0 | 41.4 | 0.0 | 75.5 |
| tube in | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 3.4 | 3.4 |
| clamp | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 5.0 | 5.0 |
| transfer | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 15.2 | 15.2 |
| release | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| bay out | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 3.4 | 3.4 |
| all | 80.6 | 56.2 | 28.5 | 171.0 | 0.0 | 47.9 | 27.1 | 355.0 |

## On the path, by kind of step (s)
| kind of step | steps | moving planned | model, same moves | legs | process |
|---|---:|---:|---:|---:|---:|
| pin_arm_a: locate | 20 | 29.6 | 18.9 | 7.1 | 60.0 |
| pin_arm_a: swage | 10 | 9.8 | 6.1 | 5.5 | 30.0 |
| pin_arm_a: pin | 20 | 0.0 | 0.0 | 5.3 | 40.0 |
| pin_arm_c: swage | 6 | 9.5 | 6.2 | 4.2 | 18.0 |
| module_arm_a: set module | 3 | 12.9 | 7.6 | 0.9 | 9.0 |
| module_arm: set rail | 2 | 5.6 | 6.6 | 1.2 | 6.0 |
| module_arm: take rail | 2 | 4.9 | 5.4 | 1.8 | 4.0 |
| module_arm_a: take module | 2 | 4.5 | 3.1 | 2.4 | 4.0 |
| pin_arm_c: back to wait | 1 | 2.4 | 1.2 | 0.0 | 0.0 |
| pin_arm_a: back to wait | 1 | 1.4 | 1.0 | 0.0 | 0.0 |

## The path, step by step (arm: steps, s)
-    0.00 ->    3.42 (  3.42) tube in: event
-    3.42 ->    8.42 (  5.00) clamp: event
-    8.42 ->   31.96 ( 23.54) module_arm: take rail 0, set rail 0, take rail 1, set rail 1
-   31.96 ->   39.58 (  7.62) module_arm_a: wait, set module 0
-   39.58 ->  126.44 ( 86.87) pin_arm_a: wait, locate 0/0, ..., gap
-  126.44 ->  134.06 (  7.62) transfer: event
-  134.06 ->  146.58 ( 12.52) module_arm_a: take module 3, set module 3
-  146.58 ->  224.36 ( 77.78) pin_arm_a: wait, locate 3/0, ..., pin 4/1
-  224.36 ->  233.18 (  8.82) pin_arm_c: wait, swage 4/3, back to wait, gap
-  233.18 ->  240.80 (  7.62) transfer: event
-  240.80 ->  254.42 ( 13.62) module_arm_a: take module 6, set module 6
-  254.42 ->  284.97 ( 30.56) pin_arm_a: wait, locate 6/0, ..., pin 6/1
-  284.97 ->  351.62 ( 66.65) pin_arm_c: wait, swage 6/1, ..., swage 8/3
-  351.62 ->  351.62 (  0.00) release: event
-  351.62 ->  355.04 (  3.42) bay out: event

## The excess over the time model, by cause along the path (s)
| cause | s |
|---|---:|
| moves on the path slower than modelled (planned - model) | +24.39 |
| approach and retreat legs on the path (not timed by the model) | +28.47 |
| waits on the path | +47.92 |
| serialized work: the path's modelled moves, process and events less the model's bay (254.26 - 407.56) | -153.30 |
| total (planned - model) | -52.53 |
