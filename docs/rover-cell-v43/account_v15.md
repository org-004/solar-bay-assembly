# rover_cell_v15, bay 0: planned 387.15 s, model 434.76 s, excess -47.61 s
# phases (planned / model s): tube in 3.42 / 3.42, clamp 5.00 / 5.00, rails 164.93 / 143.24, modules 193.21 / 257.12, end 5.36 / 10.75, transfer 15.24 / 15.24

## Per arm (s, bay window)
| arm | moves | moving planned | model, same moves | excess | legs (approach+retreat) | process | tool changes | waiting | busy % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| module_arm | 23 | 77.0 | 80.4 | -3.4 | 16.6 | 50.0 | 0.0 | 243.6 | 37 |
| pin_arm_a | 37 | 70.1 | 54.2 | +15.9 | 27.6 | 152.0 | 0.0 | 137.5 | 64 |
| pin_arm_b | 32 | 70.0 | 52.6 | +17.3 | 23.7 | 123.0 | 0.0 | 170.5 | 56 |
| bolt_arm | 13 | 29.5 | 25.3 | +4.3 | 6.7 | 60.0 | 0.0 | 291.0 | 25 |
| module_arm_a | 21 | 84.9 | 49.7 | +35.3 | 17.5 | 45.0 | 0.0 | 239.7 | 38 |
| pin_arm_c | 12 | 31.7 | 23.1 | +8.6 | 6.7 | 25.0 | 0.0 | 323.8 | 16 |

## Waiting, by whom or what (s)
| arm | bay out | bolt_arm (passing) | for pin_arm_c to take its pin magazine and park | module_arm | module_arm_a | module_arm_a (passing) | pin_arm_a | pin_arm_a (passing) | pin_arm_b | pin_arm_b (passing) | pin_arm_c (passing) | stage end | transfer | tube in |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| module_arm | 91.4 | 0.5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 5.5 | 122.5 | 15.2 | 8.4 |
| pin_arm_a | 7.4 | 0.0 | 0.0 | 0.0 | 61.0 | 7.2 | 0.0 | 0.0 | 9.4 | 0.0 | 31.5 | 0.0 | 12.6 | 8.4 |
| pin_arm_b | 6.6 | 0.0 | 0.0 | 0.0 | 123.1 | 0.8 | 4.4 | 15.0 | 0.0 | 0.0 | 0.0 | 0.0 | 12.2 | 8.4 |
| bolt_arm | 85.1 | 0.0 | 0.0 | 182.2 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 15.2 | 8.4 |
| module_arm_a | 71.5 | 0.0 | 27.8 | 10.2 | 0.0 | 0.0 | 0.0 | 2.0 | 0.0 | 0.0 | 0.0 | 104.6 | 15.2 | 8.4 |
| pin_arm_c | 0.0 | 25.0 | 0.0 | 0.0 | 0.0 | 0.0 | 234.8 | 0.0 | 0.0 | 42.5 | 0.0 | 0.0 | 13.0 | 8.4 |

## Critical path (s)
# path covers 385.95 s of 387.15 s
| on the path | moving planned | model, same moves | legs | process | tool changes | waiting/gaps | events | total |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| pin_arm_a | 49.4 | 38.8 | 22.0 | 130.0 | 0.0 | 8.0 | 0.0 | 209.4 |
| pin_arm_b | 5.8 | 1.8 | 0.7 | 3.0 | 0.0 | 0.0 | 0.0 | 9.5 |
| module_arm_a | 21.2 | 12.7 | 4.9 | 15.0 | 0.0 | 27.8 | 0.0 | 68.8 |
| pin_arm_c | 9.4 | 7.9 | 4.2 | 15.0 | 0.0 | 42.5 | 0.0 | 71.2 |
| tube in | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 3.4 | 3.4 |
| clamp | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 5.0 | 5.0 |
| transfer | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 15.2 | 15.2 |
| release | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| bay out | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 3.4 | 3.4 |
| all | 85.8 | 61.2 | 31.8 | 163.0 | 0.0 | 78.3 | 27.1 | 385.9 |

## On the path, by kind of step (s)
| kind of step | steps | moving planned | model, same moves | legs | process |
|---|---:|---:|---:|---:|---:|
| pin_arm_a: locate | 20 | 37.9 | 29.5 | 8.4 | 60.0 |
| pin_arm_a: swage | 10 | 11.5 | 9.3 | 6.9 | 30.0 |
| pin_arm_a: pin | 20 | 0.0 | 0.0 | 6.7 | 40.0 |
| pin_arm_c: swage | 5 | 9.4 | 7.9 | 4.2 | 15.0 |
| module_arm_a: set module | 3 | 14.0 | 7.6 | 1.2 | 9.0 |
| module_arm_a: take module | 3 | 7.2 | 5.1 | 3.7 | 6.0 |
| pin_arm_b: swage | 1 | 5.8 | 1.8 | 0.7 | 3.0 |

## The path, step by step (arm: steps, s)
-    0.00 ->    3.42 (  3.42) tube in: event
-    3.42 ->    8.42 (  5.00) clamp: event
-    8.42 ->   50.21 ( 41.80) module_arm_a: take module 0, set module 0
-   50.21 ->  130.53 ( 80.31) pin_arm_a: wait, locate 0/0, ..., pin 1/1
-  130.53 ->  140.06 (  9.53) pin_arm_b: wait, swage 1/2
-  140.06 ->  147.68 (  7.62) transfer: event
-  147.68 ->  161.16 ( 13.49) module_arm_a: take module 3, set module 3
-  161.16 ->  257.25 ( 96.09) pin_arm_a: wait, locate 3/0, ..., gap
-  257.25 ->  264.87 (  7.62) transfer: event
-  264.87 ->  278.42 ( 13.55) module_arm_a: take module 6, set module 6
-  278.42 ->  311.37 ( 32.95) pin_arm_a: wait, locate 6/0, ..., pin 6/1
-  311.37 ->  382.53 ( 71.16) pin_arm_c: wait, swage 6/1, ..., swage 8/3
-  382.53 ->  382.53 (  0.00) release: event
-  383.74 ->  387.15 (  3.42) bay out: event

## The excess over the time model, by cause along the path (s)
| cause | s |
|---|---:|
| moves on the path slower than modelled (planned - model) | +24.60 |
| approach and retreat legs on the path (not timed by the model) | +31.81 |
| waits on the path | +78.26 |
| serialized work: the path's modelled moves, process and events less the model's bay (251.27 - 434.76) | -183.49 |
| total (planned - model) | -47.61 |
