# pin_arm_c's magazine at platform b's +Y end: priced on v43, not registered (task 267)

**Nothing is registered.** `rover_cell_v16` / `rover_cell_v16_m8` is v43 (`rover_cell_v15`) with
pin_arm_c's pin magazine nest (stock `pins_2`, item `pin_lane_b`'s `nest_0`) moved from y −2.3 to
y +2.3. That is the +Y end of platform b, the mirror of `pins_1` on platform a. pin_arm_c's
`pins_take` stop moves from −2.0 to +2.0, and the pick point sits 0.051 m above the nest, as `pins`'
has since 248. Against v43 the mix is **42.04 s a module on seed 1 (−0.70)** and **42.31 on seed 2
(−0.77)**. Every gate passes at both types, and physics finds no infeasible step on bay 0 at either
type.

It was registered as v44 on the branch `org/267-stage-1-s-opening-the-first-v16-on-v43`. Before it
landed, task 268 registered v44 `rover_cell_v15_legs` (legs timed by TOPP, mix 42.08) on main. The
task says to re-price on a changed chosen version or register nothing, and the time left did not
cover a re-price at both seeds with its mixed run and physics. So the layout stays on that branch, and
main gets this account and the verifier fix below. `make_v16.py OUT_DIR BASE NAME`
makes the same change on another base, such as v15_legs.

## Why module 0's set waited (R1)

Two rules in the planner's scheduler (`Planner::Schedule`, `layout/layout_plan.cc`) together make the
wait.

1. **The staged magazine rule.** A `module_set` block waits until every magazine park of its stage is
   placed and has ended. This is the loop over `blocks_` with `pb.magazine`, whose reason is "for X
   to take its pin magazine and park". The park block is built in `Planner::Assemble` (`magazine =
   staged_ && now[a].last_kind == "pins_take"`, the park after a `pins_take`). The take's moves are
   planned in the stage's rails-only world: `Lead(stage, ... "pins_take" ? "rails" ...)`. Three
   readers hold the same rule:
   - the critical path, `layout/layout_critical.cc` ("a module set after its stage's magazine takes
     and their parks");
   - the verifier, `StagedFaults` in `layout/layout_plan_stages.cc` ("before arm X has taken its pin
     magazine");
   - the header, `layout/layout_plan_stages.h` ("the magazine", run 022: "the take's approach pose
     is nearer a set module 0 than the clearance allows").

   pin_arm_c's first hole (swage 1/3) is in stage 1, so its magazine is a stage-1 magazine. Every
   stage-1 set waits for it.
2. **The schedule's conflict check.** `Planner::Check` tests a block against every arm's placed
   timeline. It holds the block's arm at its end pose until all of those timelines end. When the
   block conflicts, the scheduler shifts it in steps of 0.25 s (`kShiftS`) until it is clear.
   - An instrumented run (`switches.patch`, `PLAN_SCHED_DEBUG`) shows the order. pin_arm_c's take
     (step 60) is ready at 8.42 s. It is first refused against module_arm, which stands at rail 0's
     take retreat holding the rail, at 14.38 s.
   - It is refused again against module_arm carrying rail 1 (20.88 s). Then it is refused against
     bolt_arm bolting rails 0 and 1 (31.45 s, pin_arm_c link 3 to bolt_arm link 1).
   - Each time, the other arm's block was placed first. Those blocks are ready later, but pin_arm_c's
     block does not fit before them.
   - The take finally starts at 33.42 s, **25.00 s** after it is ready. The nest at y −2.3 and the
     stop at −2.0 put pin_arm_c's take in the corner where module_arm takes rails from the rack
     beyond platform b's −Y end, and where bolt_arm bolts rails 0 and 1.

   The same take also holds module_arm's take of rail 2 for 5.50 s ("for pin_arm_c to pass"). That
   wait is off stage 1's path on v43.

So module_arm_a, holding module 0 since 14.35 s, waits **27.77 s**, until pin_arm_c's park ends at
42.13 s. Rail 1's set, the set's own need, ends at 33.03 s.

**Bays 1 and 2 carry the same waits** (`waits.py`, committed seed-1 plans). Each later bay starts its
take at the tube's arrival (R10), so the set ends earlier after the clamp.

| plan, bay | stage 1 (s) | module_arm_a waits for the magazine (s) | pin_arm_c waits for an arm to pass (s) | module_arm waits for pin_arm_c (s) |
|---|---:|---:|---:|---:|
| v43 at 9, bay 0 / 1 / 2 | 131.64 / 127.23 / 125.63 | 27.77 / 28.16 / 28.38 | 25.00 / 25.00 / 25.00 | 5.50 each |
| v43 at 8, bay 0 / 1 / 2 | 134.53 / 130.22 / 129.09 | 27.77 / 28.10 / 28.37 | 25.00 / 25.00 / 25.00 | 5.50 each |
| v16 at 9, bay 0 / 1 / 2 | 129.23 / 124.07 / 123.97 | 0 | 0 | 1.75 each |
| v16 at 8, bay 0 / 1 / 2 | 125.21 / 120.15 / 120.01 | 0 | 0 | 0.25 each |

## The bound (R2): two switches on v43, three bays

`switches.patch` holds environment switches, which are not on main.

- `MAG_NO_GATE` drops the set's wait for the magazine, in the planner and in the verifier's rule.
  This is "that wait removed".
- `MAG_GHOST` lets pin_arm_c's take and park pass through every arm, so the magazine costs stage 1
  nothing.

Both plans fail the verifier: the take meets module 0 at −0.0131 m (gate only) and the rails' arm
at −0.0421 m (ghost). They are bounds, not plans.

| plan | seed | at 9 (s) | at 8 (s) | mix (s a module) | Δ vs v43 |
|---|---|---:|---:|---:|---:|
| v43 | 1 | 379.47 | 347.14 | 42.742 | — |
| v43, set not gated by the magazine | 1 | 378.38 | 342.63 | 42.412 | −0.33 |
| v43, set not gated by the magazine | 2 | 380.78 | 345.84 | 42.742 | −0.34 (v43 s2 43.078) |
| v43, pin_arm_c's take and park take no room | 1 | 372.88 | 337.13 | 41.765 | −0.98 |

The gate alone is worth only 0.33 s a module. With the set free, module_arm's rails 0 and 1 bind
(24.62 s from the clamp), then the set of module 0. Next, module_arm's 5.50 s wait for pin_arm_c,
still in the way at the −Y end, delays rail 3's set. That delays module 2's set, then module 1's set
(87.59 s at 9, as on v43), and pin_arm_a's chain over module 1 waits for it. The ceiling of 0.98
counts the take's whole footprint, so the remedy moves the magazine, not the rule.

## The remedy (R3): where the magazine is

The remedy is a layout change. Every reader honours it as it is: the planner, the critical path, the
verifier, the checker (983 / 1056 rows, 0 failed) and physics. `make_v16.py` writes the layout.

One verifier fix came with it.

- The mixed run (9,9,9,8,8,8,9) faulted at each 8-module bay's stage 1→2 transfer. pin_arm_c, going
  back to wait under `ways_when_clear`, came within 0.041 to 0.045 m of `holder_rover_mast_3`.
- At 8 modules the rover grips at hold_2/hold_6, not hold_3/hold_7. `WaysFaults`
  (`layout/layout_ways.cc`) measured every bay of a run in bay 0's scene, so a twin's bay was
  measured against the 9-module masts.
- The same bays, planned in v16_m8's own three-bay plan, verify clean (least 0.0535 m), with the
  same schedule to the millisecond.
- `WaysFaults` now measures each bay in its own layout's first stage scene. For a plan of one
  layout that is the same scene object, so nothing changes: `verify_plan_dump <name> 1 1000 all` is
  byte-identical before and after for v14, v15, v15_legs and v16 and their twins. v15's three-bay
  re-plans with the fix are byte-identical to the committed plans, and its cards recompute unchanged.

The first try kept the pick point at 0.050 m above the nest. Physics then found pin_arm_c's nose
0.049991 m from the nest, so the pick point went to 0.051 m, as `pins` did in task 248.

| layout | seed | at 9 (s) | at 8 (s) | mix | Δ mix vs v43 |
|---|---|---:|---:|---:|---:|
| v43 | 1 | 379.47 | 347.14 | 42.742 | — |
| v43 | 2 | 382.01 | 350.31 | 43.078 | — |
| **v16** | 1 | **377.06** | **337.65** | **42.042** | **−0.700** |
| **v16** | 2 | 377.87 | 341.34 | 42.306 | −0.772 |

Every plan is complete with 0 faults, clearance 0.0500 m and joint margin 6.00°.

| seed 1 | v43 | v16 |
|---|---|---|
| s a module at 9 | 42.16 | 41.90 |
| s a module at 8 (the worse type) | 43.39 | 42.21 |
| changeover 9→8 / 8→9 | −4.36 / −1.88 | −3.98 / −1.38 |
| `assumed_s` at 9 / 8 | 180.88 / 160.41 | 182.34 / 161.04 |
| `physics_share` at 9 / 8 | 0.7915 / 0.8339 | 0.7884 / 0.8321 |
| physics infeasible steps, bay 0, at 9 / 8 | 0 of 177 / 0 of 160 | 0 of 177 / 0 of 160 |
| `torque_ratio` (pin_arm_b j2) | 0.8900 of 0.90 | 0.8900 of 0.90 |
| work clearance (C16) | 0.0187 m | 0.0187 m |
| pin_arm_c's nest in physics | 0.050027 m | 0.050991 m |

## What binds stage 1 now (`account_v16*.md`)

Module 0's set ends 34.45 s after the clamp at 9 (v43 41.80) and 32.95 s at 8. At 9 it ends 29.2 to
29.8 s after the clamp in bays 1 and 2. It waits only for rail 1's set.

The path opens on module_arm's take and set of rails 0 and 1: 26.37 s at 9, including a 1.75 s wait
for pin_arm_c's park to pass, and 24.87 s at 8. Then comes module_arm_a's set of module 0 (8.09 s),
then pin_arm_a's locate and pin chain over modules 0 and 1. Inside that chain, pin_arm_a waits for
module 1's set, which still follows rail 3's set through module 2's.

Stage 1 ends with pin_arm_b's swage 1/2 and the arms clearing the bay at 9, and with pin_arm_c's
swage 1/3 at 8. The pin chain does not hold stage 1 from its first second: about 34 s of rails and
the first set come first. A fourth pin arm would not change that opening.

## Files

| file | what |
|---|---|
| `make_v16.py` | writes `rover_cell_v16.json` from v15 (the layout is on the branch named above); then `rover_cell/bay_count/make_m8.py rover_cell_v16` |
| `switches.patch` | the diagnostic switches of the bound (`PLAN_SCHED_DEBUG`, `MAG_NO_GATE`, `MAG_WORLD`, `MAG_GHOST`); not on main |
| `waits.py` | per bay: stage 1, the set's wait for a magazine, pin_arm_c's and module_arm's waits to pass |
| `plans/` | `plan_layout --summary` of every plan above (`bound_*`: `MAG_NO_GATE`; `ceiling_*`: `MAG_GHOST`) |
| `physics_rover_cell_v16*.txt` | `run_physics --bay 0 --write` |
| `account_v16*.md` | `tools/time/account.py <plan> --bay 0` |

`MAG_WORLD`, which plans every take in its stage's modules' world, cannot plan pin_arm_a's take. The
nest of `pins` meets module 0 at −0.0207 m, which is run 022's finding, so the staged magazine rule
stays.
