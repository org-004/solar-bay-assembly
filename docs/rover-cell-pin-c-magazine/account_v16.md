# rover_cell_v16, bay 0: planned 384.74 s, model 434.79 s, excess -50.05 s
# phases (planned / model s): tube in 3.42 / 3.42, clamp 5.00 / 5.00, rails 161.18 / 143.24, modules 192.12 / 257.12, end 7.79 / 10.78, transfer 15.24 / 15.24

## Per arm (s, bay window)
| arm | moves | moving planned | model, same moves | excess | legs (approach+retreat) | process | tool changes | waiting | busy % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| module_arm | 23 | 77.0 | 80.4 | -3.4 | 16.6 | 50.0 | 0.0 | 241.1 | 37 |
| pin_arm_a | 37 | 70.1 | 54.2 | +15.9 | 27.6 | 152.0 | 0.0 | 135.1 | 65 |
| pin_arm_b | 32 | 70.0 | 52.6 | +17.3 | 23.7 | 123.0 | 0.0 | 168.1 | 56 |
| bolt_arm | 13 | 29.5 | 25.3 | +4.3 | 6.7 | 60.0 | 0.0 | 288.5 | 25 |
| module_arm_a | 21 | 84.9 | 49.7 | +35.3 | 17.5 | 45.0 | 0.0 | 237.3 | 38 |
| pin_arm_c | 12 | 42.6 | 31.3 | +11.2 | 6.7 | 25.0 | 0.0 | 310.5 | 19 |

## Waiting, by whom or what (s)
| arm | bay out | bolt_arm (passing) | module_arm | module_arm_a | module_arm_a (passing) | pin_arm_a | pin_arm_a (passing) | pin_arm_b | pin_arm_b (passing) | pin_arm_c (passing) | stage end | transfer | tube in |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| module_arm | 91.4 | 0.5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 1.8 | 123.8 | 15.2 | 8.4 |
| pin_arm_a | 7.4 | 0.0 | 0.0 | 54.4 | 5.8 | 0.0 | 0.0 | 9.4 | 4.0 | 31.5 | 0.0 | 14.2 | 8.4 |
| pin_arm_b | 6.6 | 0.0 | 0.0 | 119.4 | 0.8 | 3.3 | 15.0 | 0.0 | 0.0 | 0.0 | 0.0 | 14.7 | 8.4 |
| bolt_arm | 85.1 | 0.0 | 179.3 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.5 | 0.0 | 15.2 | 8.4 |
| module_arm_a | 71.5 | 0.0 | 34.2 | 0.0 | 0.0 | 0.0 | 2.0 | 0.0 | 0.0 | 0.0 | 105.9 | 15.2 | 8.4 |
| pin_arm_c | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 247.4 | 0.0 | 0.0 | 42.5 | 0.0 | 0.0 | 12.2 | 8.4 |

## Critical path (s)
# path covers 383.54 s of 384.74 s
| on the path | moving planned | model, same moves | legs | process | tool changes | waiting/gaps | events | total |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| module_arm | 11.3 | 12.8 | 3.3 | 10.0 | 0.0 | 1.8 | 0.0 | 26.4 |
| pin_arm_a | 53.4 | 41.7 | 23.1 | 136.0 | 0.0 | 11.3 | 0.0 | 223.8 |
| module_arm_a | 18.5 | 11.0 | 3.7 | 13.0 | 0.0 | 0.0 | 0.0 | 35.1 |
| pin_arm_c | 9.4 | 7.9 | 4.2 | 15.0 | 0.0 | 42.5 | 0.0 | 71.2 |
| tube in | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 3.4 | 3.4 |
| clamp | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 5.0 | 5.0 |
| transfer | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 15.2 | 15.2 |
| release | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| bay out | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 3.4 | 3.4 |
| all | 92.6 | 73.4 | 34.3 | 174.0 | 0.0 | 55.5 | 27.1 | 383.5 |

## On the path, by kind of step (s)
| kind of step | steps | moving planned | model, same moves | legs | process |
|---|---:|---:|---:|---:|---:|
| pin_arm_a: locate | 20 | 37.9 | 29.5 | 8.4 | 60.0 |
| pin_arm_a: swage | 12 | 13.0 | 10.5 | 8.0 | 36.0 |
| pin_arm_a: pin | 20 | 0.0 | 0.0 | 6.7 | 40.0 |
| pin_arm_c: swage | 5 | 9.4 | 7.9 | 4.2 | 15.0 |
| module_arm_a: set module | 3 | 14.0 | 7.6 | 1.2 | 9.0 |
| module_arm: set rail | 2 | 5.6 | 6.6 | 1.5 | 6.0 |
| module_arm: take rail | 2 | 5.7 | 6.2 | 1.8 | 4.0 |
| module_arm_a: take module | 2 | 4.5 | 3.4 | 2.5 | 4.0 |
| pin_arm_a: back to wait | 1 | 2.6 | 1.7 | 0.0 | 0.0 |

## The path, step by step (arm: steps, s)
-    0.00 ->    3.42 (  3.42) tube in: event
-    3.42 ->    8.42 (  5.00) clamp: event
-    8.42 ->   34.78 ( 26.37) module_arm: take rail 0, set rail 0, take rail 1, set rail 1
-   34.78 ->   42.87 (  8.09) module_arm_a: wait, set module 0
-   42.87 ->  137.64 ( 94.77) pin_arm_a: wait, locate 0/0, ..., gap
-  137.64 ->  145.26 (  7.62) transfer: event
-  145.26 ->  158.75 ( 13.49) module_arm_a: take module 3, set module 3
-  158.75 ->  254.84 ( 96.09) pin_arm_a: wait, locate 3/0, ..., gap
-  254.84 ->  262.46 (  7.62) transfer: event
-  262.46 ->  276.01 ( 13.55) module_arm_a: take module 6, set module 6
-  276.01 ->  308.96 ( 32.95) pin_arm_a: wait, locate 6/0, ..., pin 6/1
-  308.96 ->  380.12 ( 71.16) pin_arm_c: wait, swage 6/1, ..., swage 8/3
-  380.12 ->  380.12 (  0.00) release: event
-  381.32 ->  384.74 (  3.42) bay out: event

## The excess over the time model, by cause along the path (s)
| cause | s |
|---|---:|
| moves on the path slower than modelled (planned - model) | +19.20 |
| approach and retreat legs on the path (not timed by the model) | +34.32 |
| waits on the path | +55.52 |
| serialized work: the path's modelled moves, process and events less the model's bay (274.49 - 434.79) | -160.30 |
| total (planned - model) | -50.05 |
