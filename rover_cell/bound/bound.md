# A lower bound on the cycle time

`cycle_s` is the time a bay over a run of B bays: (end of the last bay's `bay_out` − start of
bay 0's `tube_in`) / B, with B = 3 (`docs/scorecard.md`). This page derives a floor on it
that no layout can beat for given process times, leg lengths, speeds, numbers of stations and
exchange times, under the time model of `src/` (the one `plan_layout` and `score_layout` use).
The program `cycle_bound` computes it from a parameter file; its test checks v25's figure and a
small bay computed by hand.

```
bazel run --config=opt //rover_cell/bound:cycle_bound -- rover_cell/bound/v25.json
bazel run --config=opt //rover_cell/bound:cycle_bound -- rover_cell/bound/rover_provisional.json \
    --stations fastening=1,2,3,4 --sensitivity
bazel run --config=opt //rover_cell/bound:cycle_bound -- rover_cell/bound/rover_cell_v1.json --levers
bazel test --config=opt //rover_cell/bound:bound_test
python3 -I rover_cell/bound/v25_gap.py      # where v25's plan spends what the bound does not
python3 -I rover_cell/bound/layout_terms.py rover_cell/bound/rover_cell_v1.json \
    layouts/rover_cell_v1.json plans/rover_cell_v1.json [--write]   # stages and moves from a layout
```

| File | What it is |
|---|---|
| `bound.h`, `bound.cc` | The bound: parameter file, precedence graph, terms. |
| `cycle_bound.cc` | The program: each term, the bound, the binding term, each stage and the split of the stage term; a sweep of stations; halving each parameter; the levers. |
| `bound_test.cc` | v25's figure (and that it is at most 375.27 s), a small bay and a staged bay by hand, the leg and move laws, v1 at most its plan, refusals. |
| `layout_terms.py` | Reads a layout, its plan, the arm models and the catalogue and writes a parameter file's `staging` and `stations.<group>.motion` (run 116). |
| `v25.json` | The retired cell's v25, every value from its layout, plan figures and scorecard, with its basis. |
| `rover_provisional.json` | The rover cell, every value `assumed: <reason>`. |
| `rover_cell_v1.json` | The rover cell's first planned layout (run 107), every value from its layout, plan and scorecard; its stages and moves from `layout_terms.py` (run 116). |
| `rover_cell_v2.json` | The rover cell on the shared envelope's portal (run 115), made as `rover_cell_v1.json`; its stages and moves from `layout_terms.py`. |
| `rover_cell_v2_ma2_follow.json`, `rover_cell_v2_ma2_pin3.json` | The two pin-arm levers on v2_ma2 (run 131, below), made as `rover_cell_v2_ma2.json`. |
| `rover_cell_v2_ma2.json` | v2 with a second module arm (run 125, `layouts/rover_cell_v2_ma2.json`, not planned): v2's KR 210 sets the rails (group `rail_arm`), a second KR 210 on platform a sets the modules (group `module_arm`); v2's values otherwise, its stages and moves from `layout_terms.py` with v2's plan for `transfer_s`. |
| `rover_cell_v3.json` | v2's file with v3's legs (run 118: approach and retreat legs at 0.5 m/s and 3.0 m/s^2) and plan; stages and moves from `layout_terms.py`. |
| `v25_gap.py` | Splits v25's committed plan (or the plan named) into the bound's categories (standard library only). |

## The bay and its precedence graph

A bay (`library/parts`, `docs/bay-hardware.md`): R = 10 rails, M = 9 modules, module m resting
on rails m and m+1 (neighbours share a rail), H = 4 M = 36 holes, each with one pin. Every step
of one bay and what it waits for:

| Step | Count | Waits for | Touches the bay |
|---|---|---|---|
| `tube_in`, `clamp` (the hand-over of the tube) | 1 | the previous bay's lane being free (below) | — |
| `rail_take` r | R | — (from a rack into a magazine) | no |
| `rail_set` r | R | `clamp`, `rail_take` r | yes |
| `strap_bolt` r | R | `rail_set` r | yes |
| `module_take` m | M | — (from the pallet) | no |
| `module_set` m | M | `clamp`, `module_take` m, `rail_set` m, `rail_set` m+1 | yes |
| `pins_take` | ⌈B H / pins a magazine⌉ / B a bay | — | no |
| `locate` h | H | `module_set` m(h) | yes |
| `pin` h | H | `locate` h, a pin in the tool | yes |
| `swage` h | H | `pin` h | yes |
| `release` | 1 | every `strap_bolt` and `swage` | — |
| `bay_out` | 1 | `release` | — |

Left out on purpose, because a layout chooses them and a floor may not: a module waiting for
its rails' bolts (v25's `modules_start: after_their_rails`), the order of modules, tool
changes (v25's pin arms A and C change between nutrunner and pin tool twice a bay; a station
with both tools or a dedicated bolt station has none), and the move from the pallet to the
bay (its length depends on where the pallet stands).

## Floors of one step

- **Process**: `process_s` of its kind, per part (per magazine for `pins_take`).
- **Visit**: a station comes to a work pose, approaches, works, retreats. The time model times
  a leg of length L as max(1.5 L / v, sqrt(6 L / a)) (`LegDuration`, `src/layout_replay.cc`;
  joint speed limits can only lengthen it), with v, a = `leg_speed`, `leg_accel` for an
  approach and `retreat_speed`, `retreat_accel` for a retreat, L = the kind's `approach_m`,
  `retreat_m`. Every planned move ends with `settle_s` at rest (`src/layout_plan_data.h`), and
  every visit is entered by a move (two visits are at different poses). A visit's floor is
  approach + retreat + `settle_s`.
- **Visits a bay**: one per `rail_set`, `strap_bolt`, `module_set`, `locate`; `pin` and `swage`
  share the `locate`'s visit at their hole (the time model allows locate, pin and swage at one
  pose with no leg between them); `rail_take` ⌈R / rails held⌉ (one per magazine fill);
  `module_take` ⌈M / modules held⌉; `pins_take` one per magazine.
- The work of kind k a bay, W_k = parts × `process_s` + visits × visit floor.

## The window and the exchange

A step that touches the bay can happen only while that bay is held in the lane: in its window,
from the end of its clamp to the start of its release (R10 in `src/layout_bays.h`: only steps
that touch neither tube nor bay start before the clamp ends; the release starts when the last
step of the modules has ended, retreat included, `src/layout_plan.cc`, and the verifier checks
it, `src/layout_replay.cc`; in v25's plan all 137 touching steps of each bay lie inside its
window, the first starting at the clamp's end and the last ending at the release's start). One bay is held at a time:
the next tube cannot be in place before the last bay has left. So the span of B bays is, exactly,

span = first_in + Σ_b window_b + (B − 1) between + last_out

with first_in from the start of the measure to the end of bay 0's clamp, between from the
start of bay b's release to the end of bay b+1's clamp, last_out from the start of the last
release to the end of the last `bay_out`. For v25 these are layout figures: first_in = tube_in
40 + clamp 5; between = release 5 + the lift out of the saddles (the bay_out path's first leg,
0.12 of 3.02 m in 40 s = 1.589 s, after which the holder is empty, `HolderEmptyAt`) + tube_in
40 + clamp 5 = 51.589 s; last_out = release 5 + bay_out 40. For the rover they are the rover's
exchange, a parameter. If every window is at least w,

**cycle_s ≥ (first_in + last_out + (B − 1) between) / B + w.**   (1)

## The terms and why each is a floor

Each window term is a floor w on every window; (1) turns it into a floor on `cycle_s`.

1. **Critical path** (window, and each stage's). Inside the window the chain rail_set → module_set → locate →
   pin → swage must run one after another: no step's process can start before the process of
   a step it waits for has ended. The first starts at or after the window opens and the
   release starts after the last has ended. With process times only (a step's approach may
   overlap its predecessor, its retreat its successor), the longest path of the window's graph
   is a floor. Small: 14 s with v25's times.
2. **Work over stations, per group** (window). A group of n stations does the touching kinds
   assigned to it. Station i's touching steps lie in [s_i, e_i] inside the window, so
   window ≥ (s_i − open) + L_i + (close − e_i), L_i its load. The station with the largest load
   has L_i ≥ W / n, W the group's touching work. s_i − open is at least the *head*: the
   smallest, over the group's touching kinds, of the longest process path before a step of
   that kind, less that kind's move-in and approach (which may happen before); close − e_i is
   at least the *tail*: the smallest longest process path after a step, less its retreat.
   If the group also takes the parts it sets and its stations hold at most c of them, at most
   n c parts are in hand when its first set begins, so the takes of the other parts happen
   inside the window and are added to W. So **w ≥ head + W / n + tail.**
3. **Work over stations, per kind** (window). The same with one touching kind and the stations
   able to do it (v25: only pin arms A and C bolt straps).
   **Heads and tails by load** (run 116). Before a step's process starts, every step it
   waits for (transitively) must have ended its process, and the stations of each other
   group h share that work: the station with most of it is busy at least (its work over h's
   stations, with the takes it needs inside the window and its moves, less each station's
   first move-in and approach and its last retreat, which may lie outside). So a head is
   the largest of the longest process path and, over the other groups, that load; a tail
   the same with the steps that wait for it (no takes). The group's own steps are left out:
   they are the term's own work. With v1's figures, after the module arm's last module of
   a stage its four holes are left to two pin arms: tail 17.096 s where the path gave 7.051.
   A group that takes inside the window may start with a take: its head is then 0.
4. **Span, per group** (cycle). Every step of a group, touching or not, takes station time:
   B · W_all ≤ n · span, so **cycle_s ≥ W_all / n**. Takes can hide in the exchanges; this term
   is the floor on that.

5. **Stages** (window; run 116). A staged layout (`staging`) builds the bay in stages
   s = 1..S at different places along the lane, with a transfer of the tube between two. The
   time model (R1 of `src/layout_plan_stages.h`) sets stage s's rails and modules only at
   stage s, starts a transfer when every arm has ended every step of the stages so far,
   retreat included, at its wait pose with nothing held, and starts no step of a later stage
   before it ends. So the window is cut into S stage windows and S - 1 transfers, and the
   steps on stage s's parts (its rail sets and strap bolts, module sets and their holes, and
   the takes of its parts) lie in stage s's window. Terms 1 to 3 hold inside each stage
   window, on the stage's graph, with the stations of each group that reach the stage
   (`reach`: those within reach of one of its points; counting one that cannot reach only
   lowers the term); a stage opened by a transfer starts with nothing held, so every take
   of its parts is inside it. The stage windows do not overlap, so
   **w ≥ Σ_s w_s + (S − 1) transfer_s**, w_s the largest term of stage s.
6. **Moves** (inside terms 2, 3 and the heads and tails). Every visit is entered by a move,
   and `settle_s` is already counted; what a group's `motion` adds is the time of the move
   itself. A station's visits between two takes are visits to the bay; with T take visits
   of k kinds a station makes at least ⌈T / k⌉ runs of takes (a take fills what it holds of
   that part), so n stations make at least 2 runs − 2 n moves between a take and the bay
   and (visits to the bay) − runs − n between two visits to the bay. Each move takes at
   least `MoveS` of the least distance of its sort (below).

The bound is the largest of these; the program prints each and names the binding one. It also
prints the steady interval, between + w (B → ∞), the floor on `interval_s`.

## Moves: what is derived and what is assumed

A move runs from the end of one visit's retreat to the start of the next visit's approach,
from rest to rest (`Trajectory`, `src/path_timing.h`), each joint within its datasheet speed
ω_j and acceleration ω_j / `to_full_speed_s` (`MotionOf`, `src/layout_replay.cc`), the
track within its speed and acceleration. Derived:

- From rest to rest in T, joint j's speed is at most min(ω_j, α_j t, α_j (T − t)), so it
  turns at most ω_j g(T, τ) with g = T − τ for T ≥ 2τ, else T² / 4τ (τ = ω / α). The
  working point moves at most |q̇_j| times its distance from axis j, so in T it travels at
  most Σ_j ω_j r_j g(T, τ) + v_track g(T, v_track / a_track). `MoveS(D)` is the least T
  for which that reaches D. A move cut into several rest-to-rest pieces covers less (g is
  convex with g(0) = 0), and a slower trajectory (`speed`, torque `time_scale`) only more
  time. This is a smaller figure than the leg law at those speeds would give: the law's
  profile is one of many, and only this one is a floor for all of them.
- r_j, the farthest the working point can be from axis j: the next link's offset off the
  axis plus the full length of every later link, the flange and the tool (triangle
  inequality over `models/*.xml`); 0 for joint 6, whose axis carries the working point
  (`src/layout.h`). The tool speed `tool_speed_m_s` = Σ ω_j r_j: KR 210 19.77 m/s, KR 20
  24.42, KR 10 23.60.
- Distances: the least over pairs of distinct visits of the group in one stage, from the end
  of one retreat to the start of the next approach (exactly, where the legs' directions are
  in the world's frame or the tool's z is known: vertical legs at rails, modules and holes,
  along X at strap bolts; else |P − Q| less both legs), and between a stock point (the rail
  rack's pick point, every place on the pallet, at the glass) and a visit to the bay.
  v1: module arm 0.572 m between two visits to the bay (a rail and the module beside it),
  3.320 m between a take and the bay; pin arms 0.048 m (two holes either side of a shared
  rail); bolt arm 1.144 m (one rail pitch). So a move takes at least 0.184 s (module arm,
  bay), 0.444 s (module arm, stock), 0.048 s (pin arms), 0.238 s (bolt arm).

Assumed: the datasheet speeds of `src/arm_catalog.h` and the plan's `to_full_speed_s` are the
limits (the planner's; a real controller's Cartesian limits would be lower and give more), the
module arm's moves can take the straight line (no detour around the rover or the platforms;
a detour only adds), and the bay's points of `src/bay_hardware.h`.

The floor is small because at datasheet speeds the arms' tools can move at 20 to 24 m/s:
moves of 0.05 to 3.3 m take 0.04 to 0.5 s. v1's planned moves are slow for other reasons
(paths in joint space around obstacles: 204 s of moves on bay 0's critical path where the
checker's time model gives 140, `tools/time/account.py`), which no floor from distances sees.

## Assumptions (each term is a floor only under these)

- The time model of `src/` at a4ccdcc: leg law, `settle_s` a move, R10 and the release rule. A
  model that lets a station work without a move between visits, or touch the bay before the
  clamp ends, needs the bound redone.
- One bay in the lane at a time; the exchange between bays (between) cannot be shortened by any
  station.
- Process times and leg lengths are per kind, the same at every point. Each station does one
  step at a time; a station holds at most the parameter's rails or modules.
- Stages: R1 of `src/layout_plan_stages.h` (above); the transfer time is the layout's (the
  plan's least transfer event), like the exchanges.
- Not floored: tool changes (need which tools a station carries), waits forced by sharing a
  beam or a zone, the move from the wait pose to a stage's first visit and back before a
  transfer (needs the wait poses), and moves without a `motion` in the parameter file
  (v25, `rover_provisional.json`: `settle_s` only, as before).

## Results

| Parameters | Bound | Binding term | Exchange share | Window floor |
|---|---|---|---|---|
| `v25.json` | 207.052 s (v25 planned 375.27 s) | `group:pin_arms`: head 1.925 + 422.201 / 3 + tail 0 | 64.393 s | 142.659 s |
| `rover_provisional.json`, 3 fastening stations | 229.326 s | `group:fastening` | 86.667 s | 142.659 s |
| `rover_cell_v1.json` (run 107: the layout's figures, one rover; planned 651.09 s) | 225.315 s | `group:module_arm`: head 0 + 189.191 / 1 + tail 7.051 | 29.073 s | 196.242 s |
| `rover_cell_v1.json` with stages and moves (run 116) | **291.410 s** | `stages`: 3 × 82.36 (each `group:module_arm`: work 63.0 + moves 2.2 + tail 17.096 by the pin arms) + transfers 2 × 7.620 | 29.073 s | 262.337 s |
| `rover_cell_v2.json` with stages and moves (run 115: the portal; planned 647.58 s) | **291.243 s** | `stages`: 82.300 + 82.315 + 82.315 (each `group:module_arm`: work 62.9-63.1 + moves 2.1-2.3 + tail 17.096 by the pin arms) + transfers 15.240 | 29.073 s | 262.170 s |
| `rover_cell_v2_ma2.json` (run 125: a second module arm, rails by one KR 210 and modules by the other; not planned) | **252.029 s** (−39.214) | `stages`: 72.271 + 67.722 + 67.722 (each `group:pin_arms`: head 12.049 by the rail arm (stage 1) or 7.500 by the module arm + work 59.982 + moves 0.240) + transfers 15.240 | 29.073 s | 222.956 s |
| `rover_cell_v3.json` with stages and moves (run 118: v2's schedule changed; planned 556.67 s) | **255.439 s** | `stages`: 70.786 + 70.170 + 70.170 (each `group:pin_arms`: head 14.3-14.9 by the module arm + work 55.679 + moves 0.240) + transfers 15.240 | 29.073 s | 226.366 s |
| `rover_cell_v2_ma2_follow.json` (run 131: pin arms that follow the tube, modules 2 and 5's holes a stage later; not planned) | **237.029 s** (−15.000 from v2_ma2) | `stages`: 52.181 + 60.222 + 80.312 (each `group:pin_arms`; stages 2 and 3 without a head) + transfers 15.240 | 29.073 s | 207.955 s |
| `rover_cell_v2_ma2_pin3.json` (run 131: a third pin arm; not planned) | **211.849 s** (−40.180 from v2_ma2) | `stages`: 52.181 + 47.632 + 67.722 (each `group:pin_arms`; stage 3 by two, the layout's division) + transfers 15.240 | 29.073 s | 182.776 s |

v25 and `rover_provisional.json` have no stages and no motion; the heads and tails by load
leave their figures as they were (207.052 s and 229.326 s): v25's binding term has head 1.925
from its process path and no tail. Without stages, v1's whole-window terms rise from 225.315 to
235.312 s (the module arm's tail by load) and 244.122 s with its moves.

### v1's gap, split as run 107 split the plan

| Where | Plan (107, mean of the three bays' critical paths) | Bound before (225.3) | Bound with stages and moves (291.4) |
|---|---|---|---|
| rover: exchanges and transfers | 44.32 | 29.07 | 44.31 (29.07 + 2 × 7.62) |
| placing (the module arm: sets, takes, legs) | 224.13 | 196.24 | 189.19 |
| fastening on the critical path | 356.33 | 0 | 51.29 (stages: each stage's last module's four holes, two pin arms) |
| moves between visits | (in the two above) | 0 (settle only) | 6.62 (module arm, all three stages) |
| waiting | 26.27 | 0 | 0 |
| total | 651.09 | 225.32 | 291.41 |

The plan less the new bound is 359.68 s of the 425.78 s gap: what any schedule with v1's
stations, figures and three stages could close at most. Of the 356 s of fastening on v1's
path, the stages force 51 s; the rest is the schedule (pins after the module arm's whole
stage).

### Levers (`--levers`, v1, from 291.410 s)

| Lever | Bound | Change | How it is modelled |
|---|---|---|---|
| pin arms follow the tube (a track along the tube) | 257.217 | −34.193 | the pin arms' steps on a stage's holes may fall in a later stage's window: their tail leaves stages 1 and 2 |
| one stage fewer (stages 1 and 2 as one) | 267.766 | −23.644 | one transfer and one tail fewer; the stations reach the merged stage |
| a third pin arm | 271.320 | −20.090 | each stage's last four holes over three pin arms |
| a module gripper that holds two | 279.410 | −12.000 | one module take visit fewer in each stage; stage 1 then binds the pin arms (77.653) |

Not asked but larger: a second module arm (`--sensitivity`, stations doubled) gives 240.778 (−50.632).

### A second module arm on the portal (run 125)

`layouts/rover_cell_v2_ma2.json` stands a second KR 210 on platform a, v2's module arm mirrored
across the lane, with the pallet beyond platform a's −Y end; `check_layout` passes every row.
The form has one rail rack (stock `rails`, one pick point) that only the arm on platform b
reaches, so rails and modules split by kind, and each arm is a group of its own:
**252.029 s, −39.214 s from v2's 291.243 s**, the pin arms binding every stage (their head
waits for rails 0 and 1 by the one rail arm). Both arms in one group of two (v2's kinds, count 2,
`layout_terms.py` on the new layout) gives v2's `--sensitivity` figure, 240.778 s (−50.466 s):
that is what both arms setting rails and modules would give, which needs a rail rack the second
arm reaches (a second rail stock, a change to the form, `src/layout_check.cc` `WorkPoints`).
After either, the pin arms bind: a third pin arm or pin arms that follow the tube are next.

The rover's bound for 1 to 4 fastening stations and its sensitivity to each parameter are what
the second command above prints; the run that added this page recorded them in its report.

### The pin arms on the two-module-arm cell (run 131)

A stage of the parameter file may give `holes`, the modules whose holes (locate, pin,
swage) are worked in its window (the layout's `staging.stages[].holes`, read by
`layout_terms.py`); absent, its own modules. A module's holes lie in exactly one window, its
own stage's or a later one's, and wait there for nothing of that stage. This is the layout's
form of pin arms that follow the tube; the lever `follows` of `--levers` (never read from a
file) leaves a following group's steps out of every stage but the last, which also lets
them fall in the transfers, where the time model (R1) does no work.

| Layout (`layouts/`) | Bound | Change from v2_ma2 | Binding |
|---|---|---|---|
| `rover_cell_v2_ma2_follow`: pin_arm_a works module 2's holes at stage 2 and module 5's at stage 3 | 237.029 s | −15.000 | `stages`: the pin arms in every stage; stages 2 and 3 lose their head (7.500 s each) |
| `rover_cell_v2_ma2_pin3`: pin_arm_c, a third KR 20 between the two; stage 3 by pin_arm_c and pin_arm_b | 211.849 s | −40.180 | `stages`: the pin arms in every stage |
| the same with pin_arm_a sharing stage 3 (`layout_terms.py`'s reach, 3) | 191.759 s | −60.270 | `stages` |

The pin arms' work is fixed (359.894 s a bay over the group); following the tube moves it,
it does not shorten it, so it can only take the heads of stages 2 and 3 (the pin arms idle
while the next stage's first rails and module are set): −15.0 s. On the best layout
(`rover_cell_v2_ma2_pin3`) `--levers` gives one more pin arm −29.728, pin arms following the
tube −19.638 and one stage fewer −15.072, all still binding `stages` by the pin arms; with
four or more pin arms the rail arm binds each stage (head 0 + 30.6-36.0 + moves 1.7 + tail
10.051), at 176.852 s.

