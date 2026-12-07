# rover_cell_v16_legs, bay 0: planned 379.01 s, model 434.79 s, excess -55.78 s
# phases (planned / model s): tube in 3.42 / 3.42, clamp 5.00 / 5.00, rails 160.20 / 143.24, modules 187.49 / 257.12, end 7.67 / 10.78, transfer 15.24 / 15.24

## Per arm (s, bay window)
| arm | moves | moving planned | model, same moves | excess | legs (approach+retreat) | process | tool changes | waiting | busy % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| module_arm | 23 | 77.0 | 80.4 | -3.4 | 15.2 | 50.0 | 0.0 | 236.8 | 38 |
| pin_arm_a | 37 | 70.1 | 54.2 | +15.9 | 21.9 | 152.0 | 0.0 | 135.0 | 64 |
| pin_arm_b | 32 | 70.0 | 52.6 | +17.3 | 19.6 | 123.0 | 0.0 | 166.4 | 56 |
| bolt_arm | 13 | 29.5 | 25.3 | +4.3 | 6.5 | 60.0 | 0.0 | 282.9 | 25 |
| module_arm_a | 21 | 84.9 | 49.7 | +35.3 | 15.6 | 45.0 | 0.0 | 233.5 | 38 |
| pin_arm_c | 12 | 42.6 | 31.3 | +11.2 | 5.4 | 25.0 | 0.0 | 306.1 | 19 |

## Waiting, by whom or what (s)
| arm | bay out | bolt_arm (passing) | module_arm | module_arm_a | module_arm_a (passing) | pin_arm_a | pin_arm_a (passing) | pin_arm_b | pin_arm_b (passing) | pin_arm_c (passing) | stage end | transfer | tube in |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| module_arm | 89.4 | 0.8 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 1.8 | 121.2 | 15.2 | 8.4 |
| pin_arm_a | 7.0 | 0.0 | 0.0 | 54.1 | 7.0 | 0.0 | 0.0 | 9.3 | 4.0 | 31.0 | 0.0 | 14.2 | 8.4 |
| pin_arm_b | 6.5 | 0.0 | 0.0 | 118.3 | 0.8 | 3.6 | 14.2 | 0.0 | 0.0 | 0.0 | 0.0 | 14.5 | 8.4 |
| bolt_arm | 83.0 | 0.0 | 175.7 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.5 | 0.0 | 15.2 | 8.4 |
| module_arm_a | 69.9 | 0.0 | 34.2 | 0.0 | 0.0 | 0.0 | 2.0 | 0.0 | 0.0 | 0.0 | 103.7 | 15.2 | 8.4 |
| pin_arm_c | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 243.9 | 0.0 | 0.0 | 41.8 | 0.0 | 0.0 | 12.0 | 8.4 |

## Critical path (s)
# path covers 377.81 s of 379.01 s
| on the path | moving planned | model, same moves | legs | process | tool changes | waiting/gaps | events | total |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| module_arm | 11.3 | 12.8 | 3.1 | 10.0 | 0.0 | 1.8 | 0.0 | 26.1 |
| pin_arm_a | 53.4 | 41.7 | 18.3 | 136.0 | 0.0 | 12.6 | 0.0 | 220.3 |
| module_arm_a | 18.5 | 11.0 | 3.3 | 13.0 | 0.0 | 0.0 | 0.0 | 34.8 |
| pin_arm_c | 9.4 | 7.9 | 3.4 | 15.0 | 0.0 | 41.8 | 0.0 | 69.5 |
| tube in | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 3.4 | 3.4 |
| clamp | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 5.0 | 5.0 |
| transfer | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 15.2 | 15.2 |
| release | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| bay out | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 3.4 | 3.4 |
| all | 92.6 | 73.4 | 28.0 | 174.0 | 0.0 | 56.1 | 27.1 | 377.8 |

## On the path, by kind of step (s)
| kind of step | steps | moving planned | model, same moves | legs | process |
|---|---:|---:|---:|---:|---:|
| pin_arm_a: locate | 20 | 37.9 | 29.5 | 6.9 | 60.0 |
| pin_arm_a: swage | 12 | 13.0 | 10.5 | 6.2 | 36.0 |
| pin_arm_a: pin | 20 | 0.0 | 0.0 | 5.1 | 40.0 |
| pin_arm_c: swage | 5 | 9.4 | 7.9 | 3.4 | 15.0 |
| module_arm_a: set module | 3 | 14.0 | 7.6 | 0.9 | 9.0 |
| module_arm: set rail | 2 | 5.6 | 6.6 | 1.2 | 6.0 |
| module_arm: take rail | 2 | 5.7 | 6.2 | 1.8 | 4.0 |
| module_arm_a: take module | 2 | 4.5 | 3.4 | 2.4 | 4.0 |
| pin_arm_a: back to wait | 1 | 2.6 | 1.7 | 0.0 | 0.0 |

## The path, step by step (arm: steps, s)
-    0.00 ->    3.42 (  3.42) tube in: event
-    3.42 ->    8.42 (  5.00) clamp: event
-    8.42 ->   34.51 ( 26.09) module_arm: take rail 0, set rail 0, take rail 1, set rail 1
-   34.51 ->   42.53 (  8.02) module_arm_a: wait, set module 0
-   42.53 ->  135.91 ( 93.38) pin_arm_a: wait, locate 0/0, ..., gap
-  135.91 ->  143.53 (  7.62) transfer: event
-  143.53 ->  156.87 ( 13.34) module_arm_a: take module 3, set module 3
-  156.87 ->  251.35 ( 94.48) pin_arm_a: wait, locate 3/0, ..., gap
-  251.35 ->  258.97 (  7.62) transfer: event
-  258.97 ->  272.38 ( 13.41) module_arm_a: take module 6, set module 6
-  272.38 ->  304.85 ( 32.47) pin_arm_a: wait, locate 6/0, ..., pin 6/1
-  304.85 ->  374.39 ( 69.54) pin_arm_c: wait, swage 6/1, ..., swage 8/3
-  374.39 ->  374.39 (  0.00) release: event
-  375.60 ->  379.01 (  3.42) bay out: event

## The excess over the time model, by cause along the path (s)
| cause | s |
|---|---:|
| moves on the path slower than modelled (planned - model) | +19.20 |
| approach and retreat legs on the path (not timed by the model) | +28.04 |
| waits on the path | +56.08 |
| serialized work: the path's modelled moves, process and events less the model's bay (274.49 - 434.79) | -160.30 |
| total (planned - model) | -55.78 |
