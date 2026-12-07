# V1 with a fourth pin arm, planned (task 277)

Base: v44 on main (cd84e4c), `rover_cell_v15_legs` (9 modules) and `rover_cell_v15_legs_m8` (8), the
chosen version when this run started and when it ended. Lever: 272's V1 pin chain (h0, then h2, then h3
and h1 located and pinned at once by two arms, the four swages after both) with its fourth KR 20,
`pin_arm_d`, on a second carriage of pin_arm_c's beam (`docs/rover-cell-fourth-pin-arm/`).

**Result: the rule is on main; nothing is registered.** The planner, the verifier, the critical path
and the bound now read one V1 rule behind an opt-in layout field, and every registered plan and bound
stays byte-identical. No V1 candidate gets a complete plan: at both types and both seeds, bay 0's
schedule blocks in stage 3. Through stages 1 and 2 the candidate is **26.6 s and 51.5 s behind v44**
(9 modules, seed 1, one bay). So the plans realize **0 % of 272's −2.74 s a module**; the gap goes
the wrong way. This meets the task's dead-end rule (seed 1, bay 0, both types, under 0.3 s a module
after a try at the wait pose), so the run stopped there. Physics (R3) and the margins (R6) were not
run, because there is no complete bay 0 plan to run them on.

## R1: the rule (`order.pin_chain`)

| file | what |
|---|---|
| `layout/pin_chain.h` | The rule, header only: `V1Needs`, `V1LocateAfter`, `V1SwageAfter`; `"serial"` (absent) or `"h0_h2_then_h3_h1"`. |
| `layout/layout.h`, `layout/layout.cc` | `order.pin_chain`, optional. V1 is refused without `swage_after_pins`, and any other value is refused. |
| `layout/layout_pin_chain.{h,cc}` | `HoleStepNeeds`: a hole step's needs on a bay's step list. It is the serial rule unchanged, and V1 by `(kind, index)` wherever the steps stand (`borrowed_last` puts pin_arm_d's steps last). `DependsOn`: a walk over the blocks' dependencies. |
| `layout/layout_plan.cc` | `needs_of` calls `HoleStepNeeds`. Under V1 only, giving way never makes a block wait for a block that already waits for it (a cycle). When that would happen, the blocked arm's last block gives way to the standing arm's next block instead. |
| `layout/layout_replay.cc`, `layout/layout_critical.cc` | The verifier's order of work and the critical path's needs, by the same rule. |
| `rover_cell/bound/bound.{h,cc}`, `layout_terms.py`, `bound.md` | The bound file's optional `bay.pin_chain`, which `layout_terms.py --write` takes from the layout. The window graph's module chain follows `V1LocateAfter` / `V1SwageAfter`. |
| `layout/pin_chain_test.cc` | The rule, `HoleStepNeeds` serial and V1 (steps moved in the list), and the field: opt-in, values, refused without `swage_after_pins`. |
| `layout/pin_chain_verify_test.cc` | The verifier on stage 1 of the candidate's plan (`plans/stage1_v1d_s1.json`). With the field: 0 faults in the hole order. On the same layout without it: 3 (`arm pin_arm_d starts step 57 (locate 0/3) at 82.508 s, before step 30 (swage 0/0) has ended at 113.280 s`). |
| `rover_cell/bound/bound_test.cc` | `TestPinChainV1`: on v44's files V1 gives −10.000 s at both types, and an unknown chain is refused. |

**Off by default.** v44's three-bay plan, planned again with this planner (`--seed 1`), is
`cmp`-identical to `rover_cell/plans/rover_cell_v15_legs.json`
(`plans/identity_rover_cell_v15_legs_s1_b3.txt`, 803 s). `layout_terms.py --write` on v44's two bound
files gives identical files. The suite, which replays every committed plan and checks every card, passes
(`tools/check.sh`).

**The bound** (`cycle_bound`, v44's files with `bay.pin_chain` added): 168.067 → **158.067 s** at 9 and
159.163 → **149.163 s** at 8, a mix of 19.25 → 18.07 s a module. V1 takes one locate and pin (5 s) off
the module chain's path tail of stages 2 and 3. A fourth pin station (`--stations pin_arms=4`) adds
nothing more in this model. 272's floors (CP-SAT, as set) priced the arm; this bound does not.

## Platform b: pin_arm_d cannot pass bolt_arm

272's checker passes pin_arm_d waiting at y 1.0 (`rover_cell_v15_legs_pin_d`), but the planner cannot
plan with it there. bolt_arm (KR 10, beam at x 1.0755) bolts rails along the whole deck (track −2.31 to
2.26), and pin_arm_d (x 1.507) stands on the next beam. Moves are planned against the other arms' wait
poses. bolt_arm's moves 13, 16, 78 and 79 (`wait → strap_bolt 0`, …) are not found within 640,000
iterations. Their straight line is blocked at link 1 to link 1, **0.0523 m against the 0.053 the
planner keeps** (C16's 0.050 + pad 0.003). The two carriages cannot pass each other in any of the 16
wait poses screened for pin_arm_d (`--why`, budgets 5000):

| pin_arm_d wait (joints, deg; track) | result |
|---|---|
| pin_arm_c's pose, j1 0 / −20 / −40 / −60, track 1.0 | bolt_arm link 1 or tool 0.0506–0.0530 m from pin_arm_d's link 3/5: moves not found |
| j1 −90, j2 −15, tracks 0.7 / 1.0 / 1.3; j1 −60 at 1.3 | at 1.0, the checker fails (rover −100 mm, strap bolt 6, 0.0196 m). Otherwise 0.0503–0.0520 m: not found |
| j2 +20 or +30, j1 −90 / −60 (leaning toward the lane) | checker: link 3 into the rover's body, or into bolt_arm's beam |
| j1 +90 / +45 (toward +X) | checker: link 2/3 into module_arm's base (−0.25 m) |
| stow pose (0, −170, 160, 0, 60, 0) at 1.0 / 1.6 / 2.0 | link 1 to link 1 0.0509–0.0525 m: not found (the bases, whatever the pose) |
| pin_arm_c's pose at the +Y end, 2.6, j1 0 / 90 / 180 | checker: 0.0345 m to `pin_feeder_b`, module_arm's beam, or bolt_arm at strap bolt 4 (0.0228 m) |
| **stow pose at 2.6, bolt_arm waiting at −2.31, pin_arm_c idle in its stow pose at −2.75** | **checker passes (1,072 rows with d3s1, 1,071 with d3n); every move found** |

So the only arrangement that plans puts the carriages in order along y: bolt_arm waits below
pin_arm_d's work and pin_arm_d above bolt_arm's. pin_arm_c's moves would pass bolt_arm's wait, so
pin_arm_c works no hole. Its magazine row, the stock `pins_2` and its stops go, and pin_arm_d's take is
point 2. This is R5's wait pose. The +Y end in the stow pose no longer blocks pin_arm_c, which is idle,
but pin_arm_d now waits for bolt_arm to pass (below).

## R2: the candidate, planned

`candidates/rover_cell_v15_legs_v1d.json` (+ `_m8`, `make_m8.py`'s twin), made by
`make_v1.py … d3n+cidle` with the waits above. pin_arm_a and pin_arm_b keep each of their modules' h0,
h2 and h1 and every swage. pin_arm_d locates and pins h3 of every module, at once with the owner's h1.

The splits tried, all one bay (each 5–18 min on 4 cores):

| split (`make_v1.py`) | pin_arm_d does | result, 9 modules, seed 1 |
|---|---|---|
| d3s1 (+c) | h3 lp + swages h3, h1 | pin_arm_c's magazine take fails the gap row in stage 3 (+c on 6/1). With 1/3 kept: bolt_arm's moves not found (above) |
| d3s1 + cidle, waits above | as d3s1 | blocked in stage 3: pin_arm_b at 7/1 against pin_arm_d's swage 6/3, two gives in a cycle (seed 1, 638 s; seed 2, 534 s) |
| d3 + cidle | h3 lp + swage h3 | blocked in stage 2: pin_arm_a's swage 3/2 against pin_arm_d standing at h3 after its pin (0.0487 m, link 5 to link 5) |
| d1 + cidle | h1 lp + swage (h3 at 0 and 3) | blocked in stage 1: pin_arm_a's swage 0/2 against pin_arm_d at 0/3 (0.0427 m) |
| **d3n + cidle** (`rover_cell_v15_legs_v1d`) | h3 lp only | **stages 1–2 plan; stage 3 blocks** (table below) |

An arm with no step ready stands at its last hole. If pin_arm_d swages, it stands at h3 while the
owner swages h2 and h0, 43–49 mm away, under the 50 mm C16 keeps between arms. The owner's swages
need pin_arm_d's pin (V1), so giving way cannot untie it. With the cycle check, the planner refuses
the give that would deadlock; but there is no move that sends an idle arm out of the way.

**R2's table** (bay 0, one bay, `stages.py`; v44 from its committed seed-1 plans; s):

| | v44, 9 | **V1 + pin_arm_d, 9, seed 1** | seed 2 | v44, 8 | **V1 + pin_arm_d, 8, seed 1** | seed 2 |
|---|---:|---:|---:|---:|---:|---:|
| stage 1 ends | 141.05 | 167.70 (+26.65) | 166.07 | 144.18 | 167.83 (+23.65) | 168.84 |
| stage 1: last set → tail | 86.70 → 54.36 | 82.24 → 85.46 | 82.96 → 83.11 | 86.70 → 57.48 | 82.24 → 85.58 | 82.98 → 85.86 |
| stage 2 ends | 254.52 | 306.03 (+51.51) | 309.20 | 257.55 | 309.90 (+52.35) | 308.67 |
| stage 2: last set → tail | 198.49 → 56.03 | 224.75 → 81.27 | 222.44 → 86.76 | 201.63 → 55.92 | 225.30 → 84.60 | 224.34 → 84.34 |
| stage 3 / bay | 381.15 | blocked at 362.38 | blocked at 357.62 | 349.74 | blocked at 362.87 | blocked at 361.85 |
| bound (V1 rule on the bound file) | 168.07 | 158.07 | | 159.16 | 149.16 | |

There are no figures for the mix, each type over three bays, or the changeover: no V1 plan of a bay
completes, so there is no three-bay plan to measure. The dead-end rule stops the run before them.

**What binds** (`stages_v1d.txt`; `stages_v44.txt` for v44):

- **Stage 1** (+26.6 s at 9). pin_arm_d leaves its wait at the +Y end and must pass bolt_arm, which is
  bolting the stage's rails. It waits 26.2 s (56.3–82.5 s, "for bolt_arm to pass", link 1 to bolt_arm's
  base) before its first h3 (0/3). pin_arm_a, whose swages need that pin under V1, waits 30.2 s
  (63.3–93.5 s). pin_arm_b waits 51.0 s before locate 2/1 for pin_arm_d to pass: pin_arm_d works h3
  of module 2 and then waits there for pin_arm_a's pin 1/2. V1 is realized at module 1 only: locate 1/1
  and locate 1/3 both run 128.0–133 s. At module 0, h1 comes 30 s before h3, and at module 2, h3 comes
  33 s before h1.
- **Stage 2** (+24.9 s more). The same arms and waits: pin_arm_d waits 19.5 s for bolt_arm before 3/3,
  pin_arm_a waits 21.8 s for pin 3/3, and pin_arm_b waits 52.0 s before 5/1 for pin_arm_d to pass.
- **Stage 3**: blocked at both types and both seeds. pin_arm_d's locate 6/3 and pin_arm_b's locate 7/2
  are neighbours over rail 7 (0.011–0.053 m). pin_arm_b stands at 7/2 (or pin_arm_d at 6/3), and the
  gives run out. In the d3s1 split the block is pin_arm_b at 7/1 against pin_arm_d's swage 6/3.

## R3: physics

Not run. `run_physics --bay 0` needs every take and set of bay 0 in the plan. On stage 1's plan it
stops: `run_physics: module_take 3: the plan has no times for the take and the set`. The planner holds
two arms at one module at the 0.053 m it keeps between arms. The blocked moves above are the pairs it
could not hold: 0.0427–0.0529 m.

## R4: verdict

**Register nothing; the rule and these docs land.** 0 % of 272's −2.74 s a module is realized. The
partial plans run +26.6 s (stage 1) and +51.5 s (through stage 2) behind v44 at 9, and stage 3 does not
plan. What holds the rest:

1. **bolt_arm and pin_arm_d on neighbouring beams of platform b cannot pass each other**: 0.0523 m
   between their links 1, against 0.053. 272's wait at y 1.0 makes bolt_arm's moves unfindable. The
   arrangement that plans (pin_arm_d at the +Y end, bolt_arm at −2.31, pin_arm_c idle) costs pin_arm_c's
   7 swages and a 19–26 s wait for bolt_arm before pin_arm_d's first hole of stages 1 and 2. Under V1 the
   owner's swages wait for that pin (30.2 and 21.8 s).
2. **At one module and across neighbouring modules, the arms stand in each other's way.** pin_arm_d at h3
   blocks the owner's h2/h0 swages (43–49 mm), and pin_arm_b's h1/h2 of the next module (51–52 s of
   waits in stages 1 and 2, the stage-3 block). 272's pair check measured h3 against h1 at one module
   (0.489 m and more), not h3 against h2/h0 or against the neighbouring module.
3. **The planner leaves an idle arm at its last hole.** An idle arm that goes back to wait (or aside)
   when it blocks a needed step would remove the deadlocks. That is a planner change this task did not
   price.

## Commands

From the repository's root; plans from the runfiles, one planner at a time (two four-pin-arm planners
side by side were OOM-killed here).

```sh
D=docs/rover-cell-v1-planned
bazel build --config=agent //layout:plan_layout //layout:check_layout //rover_cell/bound:cycle_bound
W="wait=bolt_arm:-2.31 wait=pin_arm_c:-2.75@0,-170,160,0,60,0 dtrack=2.6 dwait=0,-170,160,0,60,0"
python3 -I $D/make_v1.py $D/candidates rover_cell_v15_legs_v1d d3n+cidle "<title in the file>" $W
R=$PWD/bazel-bin/layout/plan_layout.runfiles/_main; C=$PWD/$D/candidates
for n in rover_cell_v15_legs_v1d rover_cell_v15_legs_v1d_m8; do for s in 1 2; do
  (cd $R && LAYOUT_DIR=$C ../../plan_layout $n --bays 1 --seed $s --summary \
     --out /tmp/${n}_s$s.json)    # exit 1: "the schedule is blocked" (plans/*_b1.txt)
done; done
python3 -I $D/stages.py /tmp/rover_cell_v15_legs_v1d_s1.json …      # stages_v1d.txt
python3 -I $D/stages.py rover_cell/plans/rover_cell_v15_legs.json rover_cell/plans/rover_cell_v15_legs_m8.json  # stages_v44.txt
# stage 1 alone (the verifier test's plan):  … plan_layout rover_cell_v15_legs_v1d --bays 1 --first-step 1 --last-step 68 --out $D/plans/stage1_v1d_s1.json
# a wait-pose probe: make_v1.py … dwait=J1,..,J6 dtrack=Y, then plan_layout NAME --bays 1 --why 13 --why 16 --why 78 --budgets 5000
# the bound: add "pin_chain": {"value": "h0_h2_then_h3_h1", "basis": "…"} to a copy's "bay", then
bazel-bin/rover_cell/bound/cycle_bound <copy>.json --stations pin_arms=4
# identity: plan_layout rover_cell_v15_legs --seed 1 --out /tmp/v44.json; cmp /tmp/v44.json rover_cell/plans/rover_cell_v15_legs.json
bazel test --config=agent //layout:pin_chain_test //layout:pin_chain_verify_test //rover_cell/bound:bound_test
```

| file | what |
|---|---|
| `make_v1.py` | The candidates: 272's `rover_cell_v15_legs_pin_d` re-split (d3, d3s1, d3n, d1; `+c`, `+cc`, `+cidle`) with `order.pin_chain` V1, optional waits (`dwait`, `dtrack`, `wait=ARM:Y@J`); the twin by `make_m8.make_m8`. |
| `candidates/` | `rover_cell_v15_legs_v1d` and `_m8` (checker 1,071 / 1,071 at 9 and 998 / 998 at 8). |
| `plans/` | `plan_layout --summary` of the four one-bay plans (blocked), stage 1's plan and summary, and v44's identity re-plan. |
| `stages.py`, `stages_v1d.txt`, `stages_v44.txt` | The stage ends, tails, last steps and waits above. |

## Readings and assumptions

- "The candidate pair rebuilt on the base": 272's geometry on v44 unchanged, except the waits that the
  planner needs (above). pin_arm_c stays in the cell, idle, so that the base's arms are kept, and its
  magazine goes with its work.
- "Paired with pin_arm_a/b": pin_arm_d takes h3 of every module, because it reaches no h1 of modules 0
  and 3. The owner keeps h0, h2 and h1.
- The giving-way change counts as part of "the planner's needs" for V1: without it, V1 plans block in a
  cycle that the rule itself creates. It runs only under V1.
- The dead-end measure is read on stage ends, since no one-bay plan completes: through stage 2,
  (51.51 + 52.35) / 17 = **+6.1 s a module worse**, against the 0.3 s gain the rule asks for.
