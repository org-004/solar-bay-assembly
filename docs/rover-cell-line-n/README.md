# Line N: line M within the KR 210's physics limits with the pair gripper (task 385)

Line M (v54, task 368) timed its module arm at 0.87 of its motors' torque against the KR 210's
gate of 0.88. That gate was measured on arms that carry one module. Run 369 measured L's module
arm in physics with the two-module gripper (`docs/rover-cell-line-l-physics/`). Physics read
+0.131 over inverse dynamics on frame 2's take, where frame 1 holds its module 0.572 m off the
flange's axis, and j3 clipped at 1.000. M inherits that module path. So M's 17.39 s a module was
not physics-feasible as planned.

Line N is M with the module arm timed within limits that physics holds, and with a physics
record for every arm:

- **0.86** while the arm holds one module off the flange's axis: `held` "module" (frame 1's module
  alone) or "module pair open" (frame 2 taking);
- **0.88**, the model's limit, otherwise: holding nothing, or the closed pair.

Nothing else differs from M: same arms, tools, layout and mass rows.

To make it (run from the repository's root):

    python3 -I docs/rover-cell-line-n/make_line_n.py      # rover_cell/layouts/rover_cell_line_n.json
    python3 -I rover_cell/bay_count/make_m8.py rover_cell_line_n
    python3 -I docs/rover-cell-line-n/rows_n.py [--check] # every M row of rows.csv counts N too
    python3 -I docs/rover-cell-line-n/record.py rover_cell_line_n rover_cell_line_n_m8 [--steps]
    python3 -I docs/rover-cell-line-n/excess.py rover_cell_line_n STEPS.jsonl   # STEPS: torque_steps -- rover_cell_line_n --bay 0
    python3 -I docs/rover-cell-line-n/swap_and_pick.py rover_cell/plans/rover_cell_line_n{,_m8}.json

## The limit in the gate and the planner (R1; `layout/torque_limits.{h,cc}`)

- **The limit.** `TorqueLimitOf(arm, held)` gives the limit for a segment. A KR 210 R2700-2 whose
  tool has a `pair` gets `kTorqueLimitKr210Pair` (0.86) on segments that hold one module off the
  axis, and its model's 0.88 on the rest. Time-optimal legs follow the same rule. Every other arm
  keeps its model's limit, and so does a KR 210 with a single-module gripper: v13's module arms
  stay at 0.88.
- **The gate.** `ComputeArmTorque` in `layout/scorecard_torque.cc` holds every segment to its own
  limit. An arm's figure is the segment with the least margin. When an arm has a pair, the basis
  adds `kTorqueLimitPairBasis`. Under this gate L and M now fail the torque gate (0.87 against
  0.86), and their cards are refreshed to say so. Single-module cards are unchanged.
- **The planner.** `plan_layout` refuses a pair arm whose timing fields go over these limits
  (`TimingOverLimit`, exit 1):
  - without `off_axis_torque_limit`, move_torque_limit, move_time_optimal and leg_time_optimal
    must each be at most 0.86;
  - with `off_axis_torque_limit`, that field must be at most 0.86 and the other three at most
    0.88;
  - a pair arm must have move_torque_limit.

  The new arm field `off_axis_torque_limit` (`layout/layout_parts.h`) times the arm's
  off-axis moves and legs at that fraction (`MoveTorqueTimer`, `layout/layout_torque.cc`).
  M at 0.87 is now refused.
- **Test.** `//layout:torque_limits_test` covers the limits by arm and held state, the refusal,
  the gate, and the chosen card's module arm.

## Excess by what the arm holds (R3)

`excess.py` gives each module-arm step's physics ratio minus its inverse-dynamics ratio, at the
same joint, at vendor limits (run 228's offset, valid where nothing clips). A step's class is the
most demanding thing it holds. The limit a class allows is 1.0 less its largest excess, rounded
down.

| class (steps) | N at 0.86 throughout, 9 / 8 | N adopted, 9 / 8 | limit it allows |
|---|---|---|---|
| one module off the axis (frame 1 alone, or pair open) | +0.1301 / +0.1301 (step 41 j3) | +0.1302 / +0.1302 (step 41 j3) | **0.86** |
| holding nothing (back to wait) | +0.1043 / +0.1063 | +0.1063 / +0.1084 | 0.89, held at the model's 0.88 |
| the closed pair (sets) | +0.0705 / +0.1139 (m8 step 95 j6) | +0.0720 / +0.1162 (m8 step 95 j6) | 0.88 |

The excess that sets 0.86 comes only from the off-axis single-module hold. The other segments
allow 0.88. The off-axis hold itself is not removed. Frame 2's take needs it, with the modules
standing on edge on pallets beside the arm (`layout/layout_pair.h`). Changing that would mean a
different take or different pallets, and the pallets' placement is task 382's study. What this
task does is shorten the time spent at the low limit: only the off-axis segments run at 0.86.

| module_arm timing | 9 / 8: cycle_s | s a module (mix) | physics worst KR 210, 9 / 8 | clips | physics_share 9 / 8 |
|---|---|---|---|---|---|
| M (v54): 0.87 throughout | 149.64 / 145.98 | 17.390 | not run (L at 0.87: 1.000 j3, step 41) | (L: 1 / 1) | 0 (no record) |
| 0.86 throughout (screen) | 150.16 / 146.40 | 17.445 | 0.9890 j3 step 41 / 0.9890 j3 step 41 | 0 / 0 | 0.902 / 0.906 |
| **N: 0.86 off the axis, 0.88 otherwise** | **149.62 / 145.97** | **17.388** | **0.9891 j3 step 41 / 0.9952 j6 step 95** | **0 / 0** | **0.903 / 0.906** |

Splitting the limit gives back all of M's seconds: 17.388 s against M's 17.390. The 0.86-throughout
screen costs 0.057 s a module more. The cost of the split is a thinner physics margin. On the bay of
8, step 95 (the pair's set of module 6) reads 0.9952 at j6, 0.0048 from a clip. Under the
0.86-throughout timing it read 0.9727.

## Physics record (R2; `rover_cell/physics/rover_cell_line_n{,_m8}.json`)

Bay 0 of both types was run in physics (`run_physics -- <name> --bay 0 --write`, about 5 min a
type, 127 and 114 steps). Nothing is infeasible and nothing clips (no ratio reaches 1.0). Each
arm's worst torque ratio in physics:

| arm | model | 9 modules | 8 modules | gate (inverse dynamics) |
|---|---|---|---|---|
| module_arm | KR 210 R2700-2 | 0.9891 j3, step 41 (take module 1) | 0.9952 j6, step 95 (set module 6) | 0.86 off axis / 0.88 |
| rail_arm_0 | KR 20 R1810-2 | 0.8628 j3, step 4 | 0.8628 j3, step 4 | 0.90 |
| rail_arm_1 | KR 20 R1810-2 | 0.8737 j2, step 6 | 0.8737 j2, step 6 | 0.90 |
| nut_arm_0 / _1 | KR 10 R1100-2 | 0.9042 j2, steps 5 / 8 | 0.9042 j2, steps 5 / 8 | 0.93 |
| rivet_arm_0a | KR 10 R1100-2 | 0.8919 j1, step 45 | 0.8905 j1, step 24 | 0.93 |
| rivet_arm_0b | KR 10 R1100-2 | 0.8920 j1, step 102 | 0.8915 j1, step 25 | 0.93 |
| rivet_arm_1a | KR 10 R1100-2 | 0.8918 j2, step 58 | 0.8919 j1, step 103 | 0.93 |
| rivet_arm_1b | KR 10 R1100-2 | 0.8918 j2, step 59 | 0.8920 j1, step 102 | 0.93 |

physics_share is 0.903 (9) and 0.906 (8). These are the first counted shares of the chosen line
since v54, whose share was 0. The KR 10s with the 8.28 kg twin head read at most 0.892, as run
332 found with an 8 kg head on line K.

## The twin head's A6 swap and the presenter pick (R4; `swap_and_pick.py`)

Neither the A6 swap nor the presenter pick is a segment of the plan. `swap_and_pick.py` reads the
committed plan to see whether each fits where it is assigned.

- **A6 swap.** Each tack-to-finish move is compared with the A6's own time for that move's turn
  plus a half turn, taken the shorter way within ±350°: 1.5 × travel / 433°/s + the 0.3 s settle
  (run 350's rule; a bare half turn is 0.92 s).
- **Presenter pick.** Each wait at the wait pose between two modules is compared with one
  presenter visit. A visit is the arm's longest move there and back, then for each nose its
  approach, a 1.0 s dwell (ours) and its retreat, with one half turn between the two noses.

| N | swap: least slack | presenter: least wait / visit / slack |
|---|---|---|
| 9 modules | +0.137 s (rivet_arm_0b, 1a: 1.057 s moves) | rivet_arm_0a 16.45 / 7.84 / +8.61 s |
| 8 modules | +0.137 s | rivet_arm_1a, 1b 9.67 / 7.37 / +2.30 s |

Both fit, so they change the seconds by 0.000 s. M's plans give the same slack (+0.137 s and
+2.27 s).

## Test of the chosen record (R5; `//rover_cell:chosen_physics_test`)

`rover_cell/physics_check/chosen_physics_test.py` runs in `tools/check.sh` with the suite. It fails
when either type of the chosen version has no committed physics record. It also fails when the
record does not match the current layout and plan files (both sha256s), when it holds no
`arm_steps`, or when any step's torque ratio reaches 1.0. It also checks itself on copies of the
record with a changed plan and with a clip. It runs no physics. On v54 it failed, since there was
no record.

## Mixed runs

`THREADS=1 docs/rover-cell-line-mixed/run_mixed.sh rover_cell_line_n` (about 13 min a run at one
thread): both exit 0, planned and verified.

| run | s a module (span / 51) | changeover | least clearance / arm to arm |
|---|---|---|---|
| 9,9,9,8,8,8 | 17.044 (869.25 s) | 9 → 8: +4.67 s | 0.0530 / 0.0534 m |
| 8,8,8,9,9,9 | 17.192 (876.81 s) | 8 → 9: −8.80 s | 0.0529 / 0.0534 m |

M's were 17.04 and 17.19 (`docs/rover-cell-line-mixed/README.md`).
