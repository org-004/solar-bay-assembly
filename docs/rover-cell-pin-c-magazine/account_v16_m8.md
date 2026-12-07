# rover_cell_v16_m8, bay 0: planned 345.75 s, model 392.35 s, excess -46.60 s
# phases (planned / model s): tube in 3.42 / 3.42, clamp 5.00 / 5.00, rails 145.28 / 130.56, modules 172.66 / 227.45, end 4.16 / 10.68, transfer 15.24 / 15.24

## Per arm (s, bay window)
| arm | moves | moving planned | model, same moves | excess | legs (approach+retreat) | process | tool changes | waiting | busy % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| module_arm | 21 | 68.9 | 72.6 | -3.7 | 15.0 | 45.0 | 0.0 | 216.9 | 37 |
| pin_arm_a | 37 | 70.5 | 54.2 | +16.3 | 27.8 | 152.0 | 0.0 | 95.4 | 72 |
| pin_arm_b | 26 | 63.0 | 43.0 | +20.0 | 18.2 | 97.0 | 0.0 | 167.6 | 52 |
| bolt_arm | 12 | 26.7 | 24.2 | +2.4 | 6.0 | 54.0 | 0.0 | 259.1 | 25 |
| module_arm_a | 19 | 75.3 | 43.7 | +31.7 | 15.5 | 40.0 | 0.0 | 214.9 | 38 |
| pin_arm_c | 10 | 37.3 | 27.6 | +9.7 | 4.9 | 19.0 | 0.0 | 284.5 | 18 |

## Waiting, by whom or what (s)
| arm | bay out | bolt_arm (passing) | module_arm | module_arm_a | module_arm_a (passing) | pin_arm_a | pin_arm_a (passing) | pin_arm_b | pin_arm_b (passing) | pin_arm_c (passing) | stage end | transfer | tube in |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| module_arm | 71.0 | 0.8 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.2 | 121.2 | 15.2 | 8.4 |
| pin_arm_a | 0.6 | 0.0 | 0.0 | 52.6 | 5.8 | 0.0 | 0.0 | 11.0 | 1.0 | 3.5 | 0.0 | 12.6 | 8.4 |
| pin_arm_b | 10.7 | 0.0 | 0.0 | 118.9 | 0.0 | 6.3 | 10.8 | 0.0 | 0.0 | 0.0 | 0.0 | 12.5 | 8.4 |
| bolt_arm | 63.6 | 0.0 | 171.9 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 15.2 | 8.4 |
| module_arm_a | 52.9 | 0.0 | 33.0 | 0.0 | 0.0 | 0.0 | 2.0 | 0.0 | 0.0 | 0.0 | 103.3 | 15.2 | 8.4 |
| pin_arm_c | 5.4 | 0.0 | 0.0 | 0.0 | 0.0 | 245.9 | 0.0 | 0.0 | 14.8 | 0.0 | 0.0 | 10.1 | 8.4 |

## Critical path (s)
# path covers 345.75 s of 345.75 s
| on the path | moving planned | model, same moves | legs | process | tool changes | waiting/gaps | events | total |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| module_arm | 11.3 | 12.8 | 3.3 | 10.0 | 0.0 | 0.2 | 0.0 | 24.9 |
| pin_arm_a | 49.0 | 36.2 | 20.4 | 116.0 | 0.0 | 9.7 | 0.0 | 195.1 |
| pin_arm_b | 9.1 | 6.1 | 3.5 | 20.0 | 0.0 | 3.2 | 0.0 | 35.9 |
| module_arm_a | 27.9 | 16.1 | 5.6 | 18.0 | 0.0 | 2.0 | 0.0 | 53.6 |
| pin_arm_c | 5.3 | 3.6 | 0.9 | 3.0 | 0.0 | 0.0 | 0.0 | 9.3 |
| tube in | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 3.4 | 3.4 |
| clamp | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 5.0 | 5.0 |
| transfer | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 15.2 | 15.2 |
| release | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| bay out | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 3.4 | 3.4 |
| all | 102.6 | 74.8 | 33.8 | 167.0 | 0.0 | 15.2 | 27.1 | 345.8 |

## On the path, by kind of step (s)
| kind of step | steps | moving planned | model, same moves | legs | process |
|---|---:|---:|---:|---:|---:|
| pin_arm_a: locate | 16 | 33.0 | 23.6 | 6.7 | 48.0 |
| pin_arm_a: swage | 12 | 15.9 | 12.6 | 8.8 | 36.0 |
| module_arm_a: set module | 4 | 19.0 | 10.2 | 1.9 | 12.0 |
| pin_arm_a: pin | 16 | 0.0 | 0.0 | 5.0 | 32.0 |
| pin_arm_b: locate | 4 | 9.1 | 6.1 | 1.8 | 12.0 |
| module_arm_a: take module | 3 | 8.9 | 5.9 | 3.8 | 6.0 |
| module_arm: set rail | 2 | 5.6 | 6.6 | 1.5 | 6.0 |
| module_arm: take rail | 2 | 5.7 | 6.2 | 1.8 | 4.0 |
| pin_arm_c: swage | 1 | 5.3 | 3.6 | 0.9 | 3.0 |
| pin_arm_b: pin | 4 | 0.0 | 0.0 | 1.8 | 8.0 |

## The path, step by step (arm: steps, s)
-    0.00 ->    3.42 (  3.42) tube in: event
-    3.42 ->    8.42 (  5.00) clamp: event
-    8.42 ->   33.28 ( 24.87) module_arm: take rail 0, set rail 0, take rail 1, set rail 1
-   33.28 ->   41.37 (  8.09) module_arm_a: wait, set module 0
-   41.37 ->  124.36 ( 82.99) pin_arm_a: wait, locate 0/0, ..., pin 1/1
-  124.36 ->  133.62 (  9.26) pin_arm_c: wait, swage 1/3
-  133.62 ->  141.24 (  7.62) transfer: event
-  141.24 ->  154.73 ( 13.49) module_arm_a: take module 3, set module 3
-  154.73 ->  250.96 ( 96.23) pin_arm_a: wait, locate 3/0, ..., gap
-  250.96 ->  258.58 (  7.62) transfer: event
-  258.58 ->  290.56 ( 31.98) module_arm_a: take module 6, set module 6, take module 7, set module 7
-  290.56 ->  326.44 ( 35.88) pin_arm_b: wait, locate 7/0, ..., pin 7/1
-  326.44 ->  342.34 ( 15.90) pin_arm_a: wait, swage 7/1, swage 7/0
-  342.34 ->  342.34 (  0.00) release: event
-  342.34 ->  345.75 (  3.42) bay out: event

## The excess over the time model, by cause along the path (s)
| cause | s |
|---|---:|
| moves on the path slower than modelled (planned - model) | +27.85 |
| approach and retreat legs on the path (not timed by the model) | +33.82 |
| waits on the path | +15.24 |
| serialized work: the path's modelled moves, process and events less the model's bay (268.84 - 392.35) | -123.51 |
| total (planned - model) | -46.60 |
