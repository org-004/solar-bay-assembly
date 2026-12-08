# rover_cell_v17_legs_m8, bay 0: planned 328.27 s, model 366.63 s, excess -38.37 s
# phases (planned / model s): tube in 3.42 / 3.42, clamp 5.00 / 5.00, rails 131.01 / 122.03, modules 169.26 / 210.30, end 4.34 / 10.65, transfer 15.24 / 15.24

## Per arm (s, bay window)
| arm | moves | moving planned | model, same moves | excess | legs (approach+retreat) | process | tool changes | waiting | busy % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| module_arm | 21 | 58.3 | 66.4 | -8.1 | 13.7 | 45.0 | 0.0 | 211.3 | 36 |
| pin_arm_a | 37 | 54.0 | 34.9 | +19.1 | 23.2 | 152.0 | 0.0 | 99.0 | 70 |
| pin_arm_b | 26 | 51.2 | 29.3 | +21.9 | 14.7 | 97.0 | 0.0 | 165.3 | 50 |
| bolt_arm | 12 | 16.8 | 14.2 | +2.6 | 6.3 | 54.0 | 0.0 | 251.2 | 23 |
| module_arm_a | 19 | 70.2 | 43.2 | +27.0 | 13.9 | 40.0 | 0.0 | 204.2 | 38 |
| pin_arm_c | 10 | 25.5 | 15.6 | +9.9 | 4.2 | 19.0 | 0.0 | 279.5 | 15 |

## Waiting, by whom or what (s)
| arm | bay out | module_arm | module_arm (passing) | module_arm_a | module_arm_a (passing) | pin_arm_a | pin_arm_a (passing) | pin_arm_b | pin_arm_b (passing) | pin_arm_c (passing) | stage end | transfer | tube in |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| module_arm | 67.5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 120.1 | 15.2 | 8.4 |
| pin_arm_a | 1.8 | 0.0 | 0.0 | 49.3 | 3.8 | 0.0 | 0.0 | 11.4 | 7.5 | 3.8 | 0.0 | 13.0 | 8.4 |
| pin_arm_b | 10.7 | 0.0 | 4.5 | 112.1 | 0.0 | 5.8 | 11.5 | 0.0 | 0.0 | 0.0 | 0.0 | 12.3 | 8.4 |
| bolt_arm | 61.6 | 165.9 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 15.2 | 8.4 |
| module_arm_a | 49.7 | 29.5 | 0.0 | 0.0 | 0.0 | 0.0 | 6.5 | 0.0 | 0.0 | 0.0 | 94.9 | 15.2 | 8.4 |
| pin_arm_c | 6.6 | 0.0 | 0.2 | 0.0 | 0.0 | 236.0 | 0.0 | 0.0 | 16.2 | 0.0 | 0.0 | 12.0 | 8.4 |

## Critical path (s)
# path covers 328.07 s of 328.27 s
| on the path | moving planned | model, same moves | legs | process | tool changes | waiting/gaps | events | total |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| module_arm | 10.5 | 12.0 | 3.1 | 10.0 | 0.0 | 0.0 | 0.0 | 23.5 |
| pin_arm_a | 36.4 | 22.3 | 16.0 | 110.0 | 0.0 | 13.5 | 0.0 | 175.9 |
| pin_arm_b | 12.6 | 5.5 | 3.2 | 23.0 | 0.0 | 3.5 | 0.0 | 42.3 |
| module_arm_a | 25.8 | 15.8 | 5.1 | 18.0 | 0.0 | 1.5 | 0.0 | 50.4 |
| pin_arm_c | 4.9 | 2.5 | 0.7 | 3.0 | 0.0 | 0.2 | 0.0 | 8.8 |
| tube in | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 3.4 | 3.4 |
| clamp | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 5.0 | 5.0 |
| transfer | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 15.2 | 15.2 |
| release | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| bay out | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 3.4 | 3.4 |
| all | 90.3 | 58.0 | 28.0 | 164.0 | 0.0 | 18.7 | 27.1 | 328.1 |

## On the path, by kind of step (s)
| kind of step | steps | moving planned | model, same moves | legs | process |
|---|---:|---:|---:|---:|---:|
| pin_arm_a: locate | 16 | 25.6 | 15.1 | 5.6 | 48.0 |
| pin_arm_a: swage | 10 | 10.8 | 7.2 | 6.3 | 30.0 |
| module_arm_a: set module | 4 | 17.0 | 10.2 | 1.5 | 12.0 |
| pin_arm_a: pin | 16 | 0.0 | 0.0 | 4.0 | 32.0 |
| pin_arm_b: locate | 4 | 7.7 | 3.7 | 1.4 | 12.0 |
| module_arm_a: take module | 3 | 8.8 | 5.6 | 3.5 | 6.0 |
| module_arm: set rail | 2 | 5.6 | 6.6 | 1.2 | 6.0 |
| module_arm: take rail | 2 | 4.9 | 5.4 | 1.8 | 4.0 |
| pin_arm_b: swage | 1 | 4.9 | 1.8 | 0.6 | 3.0 |
| pin_arm_b: pin | 4 | 0.0 | 0.0 | 1.3 | 8.0 |
| pin_arm_c: swage | 1 | 2.6 | 1.2 | 0.7 | 3.0 |
| pin_arm_c: back to wait | 1 | 2.3 | 1.2 | 0.0 | 0.0 |

## The path, step by step (arm: steps, s)
-    0.00 ->    3.42 (  3.42) tube in: event
-    3.42 ->    8.42 (  5.00) clamp: event
-    8.42 ->   31.96 ( 23.54) module_arm: take rail 0, set rail 0, take rail 1, set rail 1
-   31.96 ->   39.58 (  7.62) module_arm_a: wait, set module 0
-   39.58 ->  123.34 ( 83.76) pin_arm_a: wait, locate 0/0, ..., pin 1/1
-  123.34 ->  131.87 (  8.53) pin_arm_b: wait, swage 1/2
-  131.87 ->  139.49 (  7.62) transfer: event
-  139.49 ->  152.01 ( 12.52) module_arm_a: take module 3, set module 3
-  152.01 ->  229.78 ( 77.78) pin_arm_a: wait, locate 3/0, ..., pin 4/1
-  229.78 ->  238.60 (  8.82) pin_arm_c: wait, swage 4/3, back to wait, gap
-  238.60 ->  246.22 (  7.62) transfer: event
-  246.22 ->  276.47 ( 30.25) module_arm_a: take module 6, set module 6, take module 7, set module 7
-  276.47 ->  310.28 ( 33.81) pin_arm_b: wait, locate 7/0, ..., pin 7/1
-  310.28 ->  324.65 ( 14.37) pin_arm_a: wait, swage 7/1, swage 7/0
-  324.65 ->  324.65 (  0.00) release: event
-  324.85 ->  328.27 (  3.42) bay out: event

## The excess over the time model, by cause along the path (s)
| cause | s |
|---|---:|
| moves on the path slower than modelled (planned - model) | +32.22 |
| approach and retreat legs on the path (not timed by the model) | +28.03 |
| waits on the path | +18.71 |
| serialized work: the path's modelled moves, process and events less the model's bay (249.11 - 366.63) | -117.53 |
| total (planned - model) | -38.37 |
