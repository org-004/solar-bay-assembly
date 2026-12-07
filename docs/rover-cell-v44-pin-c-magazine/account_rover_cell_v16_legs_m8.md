# rover_cell_v16_legs_m8, bay 0: planned 340.20 s, model 392.35 s, excess -52.16 s
# phases (planned / model s): tube in 3.42 / 3.42, clamp 5.00 / 5.00, rails 144.19 / 130.56, modules 168.20 / 227.45, end 4.16 / 10.68, transfer 15.24 / 15.24

## Per arm (s, bay window)
| arm | moves | moving planned | model, same moves | excess | legs (approach+retreat) | process | tool changes | waiting | busy % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| module_arm | 21 | 68.9 | 72.6 | -3.7 | 13.7 | 45.0 | 0.0 | 212.6 | 38 |
| pin_arm_a | 37 | 70.5 | 54.2 | +16.3 | 22.3 | 152.0 | 0.0 | 95.4 | 72 |
| pin_arm_b | 26 | 63.0 | 43.0 | +20.0 | 14.8 | 97.0 | 0.0 | 165.4 | 51 |
| bolt_arm | 12 | 26.7 | 24.2 | +2.4 | 5.9 | 54.0 | 0.0 | 253.6 | 25 |
| module_arm_a | 19 | 75.3 | 43.7 | +31.7 | 13.9 | 40.0 | 0.0 | 211.0 | 38 |
| pin_arm_c | 10 | 37.3 | 27.6 | +9.7 | 4.0 | 19.0 | 0.0 | 279.9 | 18 |

## Waiting, by whom or what (s)
| arm | bay out | bolt_arm (passing) | module_arm | module_arm_a | module_arm_a (passing) | pin_arm_a | pin_arm_a (passing) | pin_arm_b | pin_arm_b (passing) | pin_arm_c (passing) | stage end | transfer | tube in |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| module_arm | 69.6 | 0.8 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.2 | 118.3 | 15.2 | 8.4 |
| pin_arm_a | 0.6 | 0.0 | 0.0 | 52.1 | 6.0 | 0.0 | 0.0 | 11.1 | 1.0 | 3.5 | 0.0 | 12.7 | 8.4 |
| pin_arm_b | 10.6 | 0.0 | 0.0 | 117.3 | 0.0 | 6.5 | 10.2 | 0.0 | 0.0 | 0.0 | 0.0 | 12.4 | 8.4 |
| bolt_arm | 62.1 | 0.0 | 167.9 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 15.2 | 8.4 |
| module_arm_a | 52.1 | 0.0 | 32.7 | 0.0 | 0.0 | 0.0 | 1.8 | 0.0 | 0.0 | 0.0 | 100.8 | 15.2 | 8.4 |
| pin_arm_c | 5.4 | 0.0 | 0.0 | 0.0 | 0.0 | 241.4 | 0.0 | 0.0 | 14.8 | 0.0 | 0.0 | 9.9 | 8.4 |

## Critical path (s)
# path covers 340.20 s of 340.20 s
| on the path | moving planned | model, same moves | legs | process | tool changes | waiting/gaps | events | total |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| module_arm | 11.3 | 12.8 | 3.1 | 10.0 | 0.0 | 0.2 | 0.0 | 24.6 |
| pin_arm_a | 49.0 | 36.2 | 16.3 | 116.0 | 0.0 | 10.2 | 0.0 | 191.5 |
| pin_arm_b | 9.1 | 6.1 | 3.1 | 20.0 | 0.0 | 3.0 | 0.0 | 35.2 |
| module_arm_a | 27.9 | 16.1 | 5.1 | 18.0 | 0.0 | 1.8 | 0.0 | 52.7 |
| pin_arm_c | 5.3 | 3.6 | 0.7 | 3.0 | 0.0 | 0.0 | 0.0 | 9.1 |
| tube in | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 3.4 | 3.4 |
| clamp | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 5.0 | 5.0 |
| transfer | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 15.2 | 15.2 |
| release | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| bay out | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 3.4 | 3.4 |
| all | 102.6 | 74.8 | 28.3 | 167.0 | 0.0 | 15.2 | 27.1 | 340.2 |

## On the path, by kind of step (s)
| kind of step | steps | moving planned | model, same moves | legs | process |
|---|---:|---:|---:|---:|---:|
| pin_arm_a: locate | 16 | 33.0 | 23.6 | 5.5 | 48.0 |
| pin_arm_a: swage | 12 | 15.9 | 12.6 | 7.0 | 36.0 |
| module_arm_a: set module | 4 | 19.0 | 10.2 | 1.5 | 12.0 |
| pin_arm_a: pin | 16 | 0.0 | 0.0 | 3.8 | 32.0 |
| pin_arm_b: locate | 4 | 9.1 | 6.1 | 1.6 | 12.0 |
| module_arm_a: take module | 3 | 8.9 | 5.9 | 3.5 | 6.0 |
| module_arm: set rail | 2 | 5.6 | 6.6 | 1.2 | 6.0 |
| module_arm: take rail | 2 | 5.7 | 6.2 | 1.8 | 4.0 |
| pin_arm_c: swage | 1 | 5.3 | 3.6 | 0.7 | 3.0 |
| pin_arm_b: pin | 4 | 0.0 | 0.0 | 1.5 | 8.0 |

## The path, step by step (arm: steps, s)
-    0.00 ->    3.42 (  3.42) tube in: event
-    3.42 ->    8.42 (  5.00) clamp: event
-    8.42 ->   33.01 ( 24.59) module_arm: take rail 0, set rail 0, take rail 1, set rail 1
-   33.01 ->   41.03 (  8.02) module_arm_a: wait, set module 0
-   41.03 ->  122.56 ( 81.53) pin_arm_a: wait, locate 0/0, ..., pin 1/1
-  122.56 ->  131.63 (  9.07) pin_arm_c: wait, swage 1/3
-  131.63 ->  139.25 (  7.62) transfer: event
-  139.25 ->  152.60 ( 13.34) module_arm_a: take module 3, set module 3
-  152.60 ->  246.97 ( 94.37) pin_arm_a: wait, locate 3/0, ..., gap
-  246.97 ->  254.59 (  7.62) transfer: event
-  254.59 ->  285.97 ( 31.38) module_arm_a: take module 6, set module 6, take module 7, set module 7
-  285.97 ->  321.15 ( 35.19) pin_arm_b: wait, locate 7/0, ..., pin 7/1
-  321.15 ->  336.78 ( 15.63) pin_arm_a: wait, swage 7/1, swage 7/0
-  336.78 ->  336.78 (  0.00) release: event
-  336.78 ->  340.20 (  3.42) bay out: event

## The excess over the time model, by cause along the path (s)
| cause | s |
|---|---:|
| moves on the path slower than modelled (planned - model) | +27.85 |
| approach and retreat legs on the path (not timed by the model) | +28.27 |
| waits on the path | +15.24 |
| serialized work: the path's modelled moves, process and events less the model's bay (268.84 - 392.35) | -123.51 |
| total (planned - model) | -52.16 |
