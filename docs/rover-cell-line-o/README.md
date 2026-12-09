# Line O: line N's module pallets where the KR 210 swings less, on lighter docks (task 387)

Task 382 (`docs/rover-cell-pallet-presentation/`) studied line L's two module pallets: where they
stand, the stands under them, and a pallet set straight on the levelled bed. Line O lands its
recommendation on the chosen line N (v55, task 385):

- **The pallets move.** Pallet 0 (frame 1) goes to (−4.55, −2.05), yaw 90, beside platform a's
  −X side. Pallet 1 (frame 2) goes to (−2.70, −3.85), yaw 180, beyond platform a's −Y end with
  its glass toward +Y. Each pallet's port moves with its deck.
- **The module arm's wait pose moves with them**, to `[62, −65, 155, −31, −67, 283]` over the new
  pallet 0 (N: `[150, −65, 155, 62, −76, 246]`).
- **The take's retreat is given in the pallet's own frame** (R1, below), so the yaw-180 pallet's
  module leaves its stack instead of being dragged through it.
- **Lighter docks.** Each pallet stands on one fabricated steel dock, 90.4 kg (derived, 382's
  `steel_table()`), in place of two Uline H-2508 stands of 113.4 kg each. The take height stays
  0.752 m.
- **The KR 210 is timed at 0.86 throughout** (N: 0.86 off the axis, 0.88 otherwise), because
  physics on O's plans clipped at 0.88 (below).

To make it (run from the repository's root):

    python3 -I docs/rover-cell-line-o/make_line_o.py         # rover_cell/layouts/rover_cell_line_o.json
    python3 -I rover_cell/bay_count/make_m8.py rover_cell_line_o
    python3 -I docs/rover-cell-line-o/rows_o.py [--check]    # O's rows of rows.csv (runs skid.py)
    python3 -I docs/rover-cell-line-o/margins.py             # R4: per-joint physics, C16 gaps
    python3 -I docs/rover-cell-line-o/make_line_o.py --bed --name rover_cell_line_o_bed --dir DIR

## R1: a take's leg in its pallet's frame (`layout/layout_line.h`, `PalletLegDirection`)

An approach rule's `approach_frame` or `retreat_frame` may now be `"pallet"`. The direction is
then given in the frame of the pallet the module_take point is on: the layout's frame turned
about z by the pallet's `yaw_deg`, as the scene places the pallet. A pallet of modules on edge
stacks them along its +y with the glass toward −y. So `[0, −0.7071, 0.7071]` draws the module out
of the stack and up at 45° at any yaw. At yaw 90 that is exactly lines L-N's world leg
`[0.7071, 0, 0.7071]`.

- **Checker.** `Checker::WalkLeg` (`layout/layout_check.cc`) walks a `"pallet"` leg in that
  direction. The planner takes its legs from the checker. A `"pallet"` leg on a point that is not
  a take from a pallet is reported as a zero direction.
- **Reader.** `layout_read.cc` accepts `"pallet"` beside `"tool"` and `"world"`.
- **Test.** `//layout:pallet_frame_test` checks that a take's retreat leaves the stack at yaws 0,
  90, 135, 180 and 270. It checks that yaw 90 gives L-N's world leg, that the old world leg runs
  along the stack at yaw 180 (into the next module), and that the reader takes the frame. With the
  function returning the rule's direction unchanged (the old world-frame leg), 3 of its 5 tests
  fail.
- Existing layouts keep `"world"`, so their checks and plans are unchanged.

## Seconds: two seeds, both types

| | N (v55) | O at N's timing (0.86 off axis / 0.88) | **O at 0.86 throughout** |
|---|---|---|---|
| cycle_s 9 / 8, seed 1 (committed) | 149.62 / 145.97 | 147.54 / 141.36 | **148.10 / 141.83** |
| s a module (mix), seed 1 | 17.388 | 16.994 | **17.054** |
| cycle_s 9 / 8, seed 2 | — | 148.91 / 142.43 | **149.41 / 142.83** |
| s a module (mix), seed 2 | — | 17.138 | **17.191** |
| physics, bay 0: clips 9 / 8 | 0 / 0 | **1** (step 120 j3, 1.000) / 0 | **0 / 0** |
| least clearance (plan) | 0.0530 | 0.0530 | 0.0530 |

Moving the pallets gains 0.33 s a module on seed 1 (17.388 → 17.054) at the slower timing. That is
within 382's 0.39-0.57 s on L.

## Physics (`rover_cell/physics/rover_cell_line_o{,_m8}.json`)

At N's timing, O's bay of 9 clipped: the KR 210's j3 reached 1.000 at step 120 (setting the pair,
modules 8 and 7). `excess.py` on that plan shows where the excess moved. N's binding class was
the off-axis single-module hold (+0.130). On O it is the closed pair's set (+0.1217, a lower
bound because it clipped). The off-axis takes now read at most +0.1135. The new take geometry
holds frame 1's module differently, and the swing to the set is shorter and harder.

Timed at 0.86 throughout, O has 0 clips in both types. The planner allows no off-axis limit above
0.86, so the split cannot be inverted. The KR 210's worst physics ratio per joint (`margins.py`):

| joint | bay of 9 | bay of 8 |
|---|---|---|
| j1 | 0.9591 (step 41, take module 1) | 0.9591 (step 41) |
| j2 | 0.9162 (step 41) | 0.9162 (step 41) |
| j3 | **0.9883** (step 120, set module 8) | 0.9555 (step 113, take module 7) |
| j4 | 0.9439 (step 41) | 0.9439 (step 41) |
| j5 | 0.9254 (step 116, back to wait) | 0.9143 (step 32, back to wait) |
| j6 | 0.9760 (step 98, set module 6) | 0.9725 (step 95, set module 6) |

Every other arm reads as on N: KR 20 at most 0.8737, KR 10 at most 0.9042. physics_share is 0.912
(9).

## Mass (`rover_cell/mass/rows.csv`, `rows_o.py`)

| item | N | O | change | basis |
|---|---|---|---|---|
| docks under the two pallets | 4 × 113.4 = 453.6 kg (Uline H-2508) | 2 × 90.4 = 180.9 kg (fabricated) | −272.8 kg | published → derived |
| module arm pedestal (`skid.py` on the plans) | 645.0 kg | 665.0 kg | +20.0 kg | derived |
| **mass in transit** | **7,908.0 kg** | **7,655.2 kg** | **−252.8 kg** | |

- **The dock.** It is 382's derived dock: S355 RHS/SHS, a 2.45 × 1.15 m top at 0.752 m, the long
  beams at 21 MPa under the full 1.3 t pallet. The lightest published option, two Little Giant
  SPS-4048-AH-LR a pallet (223.2 kg both, published), would be 42.3 kg heavier. The forklift sets
  the pallet on the dock and draws its forks out of the pallet's own pockets. Nothing is craned.
- **The skids.** `docs/rover-cell-skids/skid.py --layout rover_cell_line_o --rows` was re-run on
  O's plans, through `base_wrench`'s data, now in `docs/rover-cell-rivet-crosstalk/data/`. The
  KR 210's changing moment from look to set grew, and its pedestal moves from 645 to 665 kg.
  Every other skid and pedestal row equals N's.

## C16 around the pallets (`margins.py`, 382's geometry, against 0.050 m)

| pallet | what | platform a | platform b | bays_out lane | tubes_in lane | other deck |
|---|---|---|---|---|---|---|
| 0 (−4.55, −2.05, yaw 90) | deck | 0.631 | 4.910 | 2.590 | 5.243 | 0.084 |
| 0 | fork strip | 1.751 | 6.030 | 3.710 | 6.056 | 1.199 |
| 1 (−2.70, −3.85, yaw 180) | deck | 0.261 | 2.424 | **0.089** | 6.404 | 0.084 |
| 1 | fork strip | 1.381 | 2.777 | **0.089** | 7.511 | 1.152 |

The lane is taken as ±1.4 m beyond platform a's −Y end (382). Pallet 1's 0.089 m is to the
bays_out lane, not to the platform's end, which is 0.261 m away. 382's README says the platform's
end. The forklift that brings pallet 1 works from −Y, beside the departing rover's lane.

## R3: the pallets on the bed (not adopted)

`make_line_o.py --bed` sets both pallets on the bed (the pallet's own deck at 0.14 m, ours) with
the take's retreat 60° up, as 382 proposed. Nothing else changes, and it is timed at 0.86 throughout.

| | O (docks) | O on the bed |
|---|---|---|
| one bay of 9, seed 1 (screen) | 160.99 s | 166.72 s (+5.73) |
| cycle_s 9 / 8, seed 1 | 148.10 / 141.83 | 156.82 / 147.88 |
| s a module (mix), seed 1 | 17.054 | **17.924** (0.076 under) |
| cycle_s 9 / 8, seed 2 | 149.41 / 142.83 | 158.17 / 148.38 |
| s a module (mix), seed 2 | 17.191 | **18.033 (fails the gate)** |

The bed would save another 180.9 kg, but it fails the gate on seed 2. It is not registered, and
it had no physics run. The bed take costs about 0.87 s a module, close to 382's +0.889 on L.

## Mixed runs

`THREADS=4 docs/rover-cell-line-mixed/run_mixed.sh rover_cell_line_o`: both runs exit 0, planned and
verified, with 0 faults. The second run was planned by hand with the script's own command, because the
first call's shell was stopped mid-run.

| run | s a module (span / 51) | changeover | least clearance / arm to arm |
|---|---|---|---|
| 9,9,9,8,8,8 (999888) | 16.705 (851.98 s) | 9 → 8: +4.55 s | 0.0530 / 0.0534 m |
| 8,8,8,9,9,9 (888999) | 16.645 (848.92 s) | 8 → 9: −5.32 s | 0.0530 / 0.0534 m |

