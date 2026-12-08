# A lower bound on the cycle time

`cycle_s` is the time a bay over a run of B bays: (end of the last bay's `bay_out` − start of
bay 0's `tube_in`) / B, with B = 3 (`layout/scorecard.md`). This page derives a floor on it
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
    rover_cell/layouts/rover_cell_v1.json rover_cell/plans/rover_cell_v1.json [--write]   # stages and moves from a layout
```

| File | What it is |
|---|---|
| `bound.h`, `bound.cc` | The bound: parameter file, precedence graph, terms. |
| `cycle_bound.cc` | The program: each term, the bound, the binding term, each stage and the split of the stage term; a sweep of stations; halving each parameter; the levers. |
| `bound_test.cc` | v25's figure (and that it is at most 375.27 s), a small bay, a staged bay and a bay whose module's chain binds (run 138) by hand, every file's figure, the leg and move laws, v1 at most its plan, refusals. |
| `layout_terms.py` | Reads a layout, its plan, the arm models and the catalogue and writes a parameter file's `staging`, `stations.<group>.motion` (run 116) and `stations.<group>.leg_time_optimal` (task 273). |
| `v25.json` | The retired cell's v25, every value from its layout, plan figures and scorecard, with its basis. |
| `rover_provisional.json` | The rover cell, every value `assumed: <reason>`. |
| `rover_cell_v1.json` | The rover cell's first planned layout (run 107), every value from its layout, plan and scorecard; its stages and moves from `layout_terms.py` (run 116). |
| `rover_cell_v2.json` | The rover cell on the shared envelope's portal (run 115), made as `rover_cell_v1.json`; its stages and moves from `layout_terms.py`. |
| `rover_cell_v2_ma2_follow.json`, `rover_cell_v2_ma2_pin3.json` | The two pin-arm levers on v2_ma2 (run 131, below), made as `rover_cell_v2_ma2.json`. |
| `rover_cell_v2_ma2.json` | v2 with a second module arm (run 125, `rover_cell/layouts/rover_cell_v2_ma2.json`, not planned): v2's KR 210 sets the rails (group `rail_arm`), a second KR 210 on platform a sets the modules (group `module_arm`); v2's values otherwise, its stages and moves from `layout_terms.py` with v2's plan for `transfer_s`. |
| `rover_cell_v3.json` | v2's file with v3's legs (run 118: approach and retreat legs at 0.5 m/s and 3.0 m/s^2) and plan; stages and moves from `layout_terms.py`. |
| `rover_cell_v4.json` | v2_ma2's file with v3's legs (run 130: rails by one KR 210, modules by the other, approach and retreat legs at 0.5 m/s and 3.0 m/s^2) and v4's plan; stages and moves from `layout_terms.py`. |
| `rover_cell_v4_m8.json`, `rover_cell_v4_m10.json` | v4's file for v4 with a bay of 8 and of 10 modules (run 141, `tools/r1_141/mk_bounds.py`): the bay's counts, `pins_per_magazine` (two takes a bay) and the stages from the variant layouts; everything else v4's (the variants are not planned). 216.217 s and 253.528 s, binding `stages` (the third stage's pin arms' window 43.521 and 80.832 s against v4's 62.177). |
| `line_bound.h`, `line_bound.cc`, `line_bound_test.cc` | The bound of a line of fixed stations (run 291, below): a file with `"form": "line"`; `cycle_bound` and the scorecard read either form (`BoundOfFile`). |
| `line_terms.py` | Writes a line's bound file from its layout and committed plan (`> rover_cell/bound/<name>.json`). |
| `rover_cell_line_f.json`, `rover_cell_line_f_m8.json` | Line F (v47) at 9 and 8 modules, from `line_terms.py`: 84.992 s a bay at both. |
| `v25_gap.py` | Splits v25's committed plan (or the plan named) into the bound's categories (standard library only). |

## The bay and its precedence graph

A bay (`library/parts`, `bay/sources.md`): R = 10 rails, M = 9 modules, module m resting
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
| `locate` h | H | `module_set` m(h); for every hole but the module's first, the `pin` of the hole located before it (run 138, below) | yes |
| `pin` h | H | `locate` h, a pin in the tool | yes |
| `swage` h | H | the `pin` of the module's last hole located, so every pin of the module (run 138) | yes |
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
  a leg of length L as max(1.5 L / v, sqrt(6 L / a)) (`LegDuration`, `layout/layout_replay.cc`;
  joint speed limits can only lengthen it), with v, a = `leg_speed`, `leg_accel` for an
  approach and `retreat_speed`, `retreat_accel` for a retreat, L = the kind's `approach_m`,
  `retreat_m`. Every planned move ends with `settle_s` at rest (`layout/layout_plan_data.h`), and
  every visit is entered by a move (two visits are at different poses). A visit's floor is
  approach + retreat + `settle_s`.
- **Legs timed by TOPP** (task 273): an arm whose layout sets `leg_time_optimal` (task 268) may
  time a leg time-optimally within the same caps v, a, which can be quicker than the law. Its
  group (the file's `stations.<group>.leg_time_optimal`, written by `layout_terms.py` when one
  of the group's arms sets it) has each leg floored rest to rest, bang-bang: 2 sqrt(L / a) when
  sqrt(L a) ≤ v, else L / v + v / a (`LegToppS`), up to 18 % below the law. Groups without the
  field keep the law. v44 (`rover_cell_v15_legs`): 171.657 → 168.067 s at 9, 162.277 →
  159.163 s at 8.
- **Visits a bay**: one per `rail_set`, `strap_bolt`, `module_set`, `locate`; `pin` and `swage`
  share the `locate`'s visit at their hole (the time model allows locate, pin and swage at one
  pose with no leg between them); `rail_take` ⌈R / rails held⌉ (one per magazine fill);
  `module_take` ⌈M / modules held⌉; `pins_take` one per magazine.
- The work of kind k a bay, W_k = parts × `process_s` + visits × visit floor.

## The window and the exchange

A step that touches the bay can happen only while that bay is held in the lane: in its window,
from the end of its clamp to the start of its release (R10 in `layout/layout_bays.h`: only steps
that touch neither tube nor bay start before the clamp ends; the release starts when the last
step of the modules has ended, retreat included, `layout/layout_plan.cc`, and the verifier checks
it, `layout/layout_replay.cc`; in v25's plan all 137 touching steps of each bay lie inside its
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

### The module's chain (run 138)

Up to run 131 each `locate` waited only for its module's set and each `swage` only for its own
pin. The bay's design and the planner are stricter, and the graph now holds what both hold:

- **The bay** (`bay/bay_hardware.h`, the comment above `kLocateOrder`, lines 52-64, and
  `bay/sources.md`, "Locating a module before pinning"): the nose locates one hole and
  slides the module into its slots; it leaves, a pin goes in and is left loose, and only then
  is the next hole located, in `kLocateOrder` = {0, 2, 3, 1} (line 552). The collars are
  swaged once all four pins are in, in `kSwageOrder` (line 553).
- **The planner** (`layout/layout_plan.cc`, `needs_of`, lines 1331-1345): a hole step (locate,
  pin, swage) waits for its module's set and for the module's hole step before it in the
  checker's step list, whichever arm does it; that list is locate, pin of each hole in
  `kLocateOrder`, then the swages in `kSwageOrder` (`layout/layout_check.cc`, lines 1396-1400).
  With `swage_after_pins` (`layout/layout.h`, line 256; v25 and v3 use it) a swage waits for
  the module's last pin, not the swage before it. The verifier holds the same
  (`layout/layout_replay.cc`, lines 1619-1633), and so does the critical chain
  (`layout/layout_critical.cc`, lines 195-206).

So in every schedule the planner makes and the bay allows, a module's holes run
locate → pin → locate → pin → locate → pin → locate → pin, and every swage starts after the
fourth pin. The order of the swages among themselves is held by the planner only without
`swage_after_pins`, and the bay does not ask for it: it is left out, the four swages each wait
for the last pin. Which hole comes first does not matter to the bound, since every locate
(pin) of a file has one process time. With v3's times the chain after a module's set is
4 × (3 + 2) + 3 = 23 s of process, where the graph gave 3 + 2 + 3 = 8 s before.

**Why it is a floor when a module's holes are shared between stations.** A precedence of
the graph is a fact about every schedule, not about one station: locate k+1 cannot start its
process before pin k's process has ended, whichever station does each (the planner and the
verifier check the end of the step before, of any arm). So the longest process path through
the chain is a floor however the holes are split (v3 shares a module's swages between the two
pin arms). The chain is timed by process only: a second station may approach hole k+1 while
pin k is in, and a station's retreat may overlap the next step, so no leg or move is put on
the chain (heads and tails by load still count them per group, as before). With the chain in
the graph, the critical path, every head and tail by path, and through them the group, kind
and stage terms see it: a module set late in its window leaves at least 23 s of fastening
after it, however many pin arms stand by.

Not added (out of scope, reported in run 138): the planner's rule that a stage's first
`module_take` waits for every strap bolt of the stage (`layout/layout_plan.cc`, `first_take`,
lines 1295 and 1362-1363), and under `modules_start: after_their_rails` a module's take
after its rails' bolts. The first is the planner's, not the bay's (a module rests on its
rails before their straps are bolted); the second is a layout's choice.

## The terms and why each is a floor

Each window term is a floor w on every window; (1) turns it into a floor on `cycle_s`.

1. **Critical path** (window, and each stage's). Inside the window the chain rail_set → module_set →
   (locate → pin) × 4 → swage must run one after another: no step's process can start before the process of
   a step it waits for has ended. The first starts at or after the window opens and the
   release starts after the last has ended. With process times only (a step's approach may
   overlap its predecessor, its retreat its successor), the longest path of the window's graph
   is a floor. Small: 29 s with v25's times (14 s before the module's chain, run 138).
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
   time model (R1 of `layout/layout_plan_stages.h`) sets stage s's rails and modules only at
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
from rest to rest (`Trajectory`, `arm/path_timing.h`), each joint within its datasheet speed
ω_j and acceleration ω_j / `to_full_speed_s` (`MotionOf`, `layout/layout_replay.cc`), the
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
  (`layout/layout.h`). The tool speed `tool_speed_m_s` = Σ ω_j r_j: KR 210 19.77 m/s, KR 20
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

Assumed: the datasheet speeds of `arm/arm_catalog.h` and the plan's `to_full_speed_s` are the
limits (the planner's; a real controller's Cartesian limits would be lower and give more), the
module arm's moves can take the straight line (no detour around the rover or the platforms;
a detour only adds), and the bay's points of `bay/bay_hardware.h`.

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
- Stages: R1 of `layout/layout_plan_stages.h` (above); the transfer time is the layout's (the
  plan's least transfer event), like the exchanges.
- Not floored: tool changes (need which tools a station carries), waits forced by sharing a
  beam or a zone, the move from the wait pose to a stage's first visit and back before a
  transfer (needs the wait poses), and moves without a `motion` in the parameter file
  (v25, `rover_provisional.json`: `settle_s` only, as before).

## Results

| Parameters | Bound | Binding term | Exchange share | Window floor |
|---|---|---|---|---|
| `v25.json` (planned 375.27 s) | 207.052 s, run 138: **216.080 s** | `group:module_arm`: head 0 + 129.234 / 1 + tail 22.452 by the chain (was `group:pin_arms`: head 1.925 + 422.201 / 3 + tail 0) | 64.393 s | 151.687 s |
| `rover_provisional.json`, 3 fastening stations | 229.326 s, run 138: **238.353 s** | `group:placing`: head 0 + 129.234 + tail 22.452 by the chain (was `group:fastening`) | 86.667 s | 151.687 s |
| `rover_cell_v1.json` (run 107: the layout's figures, one rover; planned 651.09 s) | 225.315 s | `group:module_arm`: head 0 + 189.191 / 1 + tail 7.051 | 29.073 s | 196.242 s |
| `rover_cell_v1.json` with stages and moves (run 116; planned 651.09 s) | 291.410 s, run 138: **306.275 s** | `stages`: 87.310 + 87.326 + 87.326 (each `group:module_arm`: work 62.9-63.1 + moves 2.1-2.3 + tail 22.051 by the chain; was 17.096 by the pin arms) + transfers 15.240 | 29.073 s | 277.201 s |
| `rover_cell_v2.json` with stages and moves (run 115: the portal; planned 647.58 s) | 291.243 s, run 138: **306.108 s** | `stages`: 87.255 + 87.270 + 87.270 (each `group:module_arm`: work 62.9-63.1 + moves 2.1-2.3 + tail 22.051 by the chain; was 17.096 by the pin arms) + transfers 15.240 | 29.073 s | 277.035 s |
| `rover_cell_v2_ma2.json` (run 125: a second module arm, rails by one KR 210 and modules by the other; not planned) | 252.029 s, run 138: **252.029 s** (unchanged) | `stages`: 72.271 + 67.722 + 67.722 (each `group:pin_arms`: head 12.049 by the rail arm (stage 1) or 7.500 by the module arm + work 59.982 + moves 0.240) + transfers 15.240; the chain raises the arms' tails, not above the pin arms' terms | 29.073 s | 222.956 s |
| `rover_cell_v3.json` with stages and moves (run 118: v2's schedule changed; planned 556.67 s) | 255.439 s, run 138: **267.242 s** | `stages`: 74.721 + 74.104 + 74.104 (each `group:module_arm`: head 0 + work 49.6-50.0 + moves 2.1-2.3 + tail 22.452 by the chain) + transfers 15.240 (was 70.786 + 70.170 + 70.170, each `group:pin_arms`) | 29.073 s | 238.169 s |
| `rover_cell_v2_ma2_follow.json` (run 131: pin arms that follow the tube, modules 2 and 5's holes a stage later; not planned) | 237.029 s, run 138: **237.029 s** (unchanged) | `stages`: 52.181 + 60.222 + 80.312 (each `group:pin_arms`; stages 2 and 3 without a head) + transfers 15.240; a stage's last module's chain lies in the next stage | 29.073 s | 207.955 s |
| `rover_cell_v2_ma2_pin3.json` (run 131: a third pin arm; not planned) | 211.849 s, run 138: **232.211 s** (−19.818 from v2_ma2; was −40.180) | `stages`: 62.812 + 57.363 (each `group:rail_arm`: head 0 + work 30.6-36.0 + moves 1.720 + tail 25.051 by the chain after its last rail) + 67.722 (`group:pin_arms`, stage 3 by two) + transfers 15.240 (was 52.181 + 47.632 + 67.722, each `group:pin_arms`) | 29.073 s | 203.138 s |
| `rover_cell_v4.json` with stages and moves (run 130: v2_ma2 with v3's schedule; planned 536.72 s) | **234.873 s** with run 138's chain (−32.369 from v3's 267.242; the chain binds no stage: the pin arms' own work does, as on v2_ma2) | `stages`: 66.207 + 62.177 + 62.177 (each `group:pin_arms`: head 10.288 by the rail arm (stage 1) or 6.258 by the module arm + work 55.679 + moves 0.240) + transfers 15.240 | 29.073 s | 205.800 s |

Run 138 put the module's chain into the graph (above); each file was re-derived with
`cycle_bound` and `bound_test` pins every figure. No bound exceeds its plan: v25 216.080 of
375.27 s, v1 306.275 of 651.09, v2 306.108 of 647.58, v3 267.242 of 556.67. Where the chain
binds, it binds as the tail of the arm that sets the last module (or rail) of a window: that
arm's work, then at least 22.0-22.5 s of the chain (23 s less the set's retreat). Where the
pin arms' own work binds (v2_ma2, its follow variant) the figure is unchanged: their group
term's tail is the last swage's, 0, as before.

Run 116: v25 and `rover_provisional.json` have no stages and no motion; the heads and tails
by load left their figures as they were (207.052 s and 229.326 s). Without stages, v1's
whole-window terms rose from 225.315 to 235.312 s (the module arm's tail by load) and
244.122 s with its moves.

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

### Levers (`--levers`, v1, from 291.410 s; run 116, before the module's chain)

| Lever | Bound | Change | How it is modelled |
|---|---|---|---|
| pin arms follow the tube (a track along the tube) | 257.217 | −34.193 | the pin arms' steps on a stage's holes may fall in a later stage's window: their tail leaves stages 1 and 2 |
| one stage fewer (stages 1 and 2 as one) | 267.766 | −23.644 | one transfer and one tail fewer; the stations reach the merged stage |
| a third pin arm | 271.320 | −20.090 | each stage's last four holes over three pin arms |
| a module gripper that holds two | 279.410 | −12.000 | one module take visit fewer in each stage; stage 1 then binds the pin arms (77.653) |

Not asked but larger: a second module arm (`--sensitivity`, stations doubled) gives 240.778 (−50.632).

### A second module arm on the portal (run 125)

`rover_cell/layouts/rover_cell_v2_ma2.json` stands a second KR 210 on platform a, v2's module arm mirrored
across the lane, with the pallet beyond platform a's −Y end; `check_layout` passes every row.
The form has one rail rack (stock `rails`, one pick point) that only the arm on platform b
reaches, so rails and modules split by kind, and each arm is a group of its own:
**252.029 s, −39.214 s from v2's 291.243 s**, the pin arms binding every stage (their head
waits for rails 0 and 1 by the one rail arm). Both arms in one group of two (v2's kinds, count 2,
`layout_terms.py` on the new layout) gives v2's `--sensitivity` figure, 240.778 s (−50.466 s):
that is what both arms setting rails and modules would give, which needs a rail rack the second
arm reaches (a second rail stock, a change to the form, `layout/layout_check.cc` `WorkPoints`).
After either, the pin arms bind: a third pin arm or pin arms that follow the tube are next.

The rover's bound for 1 to 4 fastening stations and its sensitivity to each parameter are what
the second command above prints; the run that added this page recorded them in its report.

### The pin arms on the two-module-arm cell (run 131, before the module's chain)

A stage of the parameter file may give `holes`, the modules whose holes (locate, pin,
swage) are worked in its window (the layout's `staging.stages[].holes`, read by
`layout_terms.py`); absent, its own modules. A module's holes lie in exactly one window, its
own stage's or a later one's, and wait there for nothing of that stage. This is the layout's
form of pin arms that follow the tube; the lever `follows` of `--levers` (never read from a
file) leaves a following group's steps out of every stage but the last, which also lets
them fall in the transfers, where the time model (R1) does no work.

| Layout (`rover_cell/layouts/`) | Bound | Change from v2_ma2 | Binding |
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

### v3 and the levers with the module's chain (run 138)

v3's gap, split as run 118 split its plan (`tools/time/account.py rover_cell/plans/rover_cell_v3.json
--bay b`, the critical path, mean of bays 0-2) and as `cycle_bound` splits its stage term:

| Where | Plan (556.67) | Bound before (255.439) | Bound with the chain (267.242) | Plan less the new bound |
|---|---|---|---|---|
| rover: exchanges and transfers | 44.31 | 44.31 | 44.31 | 0 |
| placing (module arm on the path: takes, sets, legs, moves) | 225.07 | 43.37 (its work before the pin arms' first hole) | 155.57 (work 149.12 + moves 6.45) | 69.50 |
| fastening on the path (pin arms: process, legs, moves) | 277.80 | 167.76 (pin arms' work 167.04 + moves 0.72) | 67.36 (3 × 22.452, each stage's last module's chain) | 210.44 |
| waiting on the path | 9.50 | 0 | 0 | 9.50 |
| total | 556.67 | 255.44 | 267.24 | 289.43 |

`--levers` and `--sensitivity` (mechanism levers only):

| Lever | v3 before | v3 with the chain | pin3 before | pin3 with the chain |
|---|---|---|---|---|
| pin arms that follow the tube | −37.036 | **−44.905** | −19.638 | **−40.000** |
| a second module arm (`stations module_arm doubled`) | −27.483 | −39.287 | — (has two) | — |
| one more pin arm | −23.869 | **0.000** | −29.728 | −10.359 |
| one stage fewer | −21.823 | −29.028 | −15.072 | −31.811 |
| a module gripper that holds two | 0 | −8.030 | 0 | 0 |

With the chain, each stage of v3 is bound by the module arm and the chain after its last
module, so a third pin arm takes nothing off v3's floor, and levers that start a stage's last
module earlier (a second module arm) or let its chain leave the stage (pin arms that follow the
tube; the bound's lever, which lets the steps fall in the transfers too) rank first.

## A line of fixed stations (run 291)

The terms above bound a lane-and-tracks cell, a bay held in one window. A line
(`layout/layout_line.h`, run 284) moves the tube past fixed stations one stop at a time and runs
its rovers back to back, so its floor is a schedule, not a window: `line_bound.h` takes the
earliest time of every event under constraints that every plan of the time model satisfies,
each `x >= y + floor`, and the floor on `cycle_s` is the last bay_out's end over the bays.

| Constraint | Floor | Where the plan has it |
|---|---|---|
| bay 0's first stop | tube_in + align (the plan's events) | `clamp` event |
| a stop's departure | every visit of the stop retreated | the transfer starts at the last retreat's end |
| the next stop | departure + index (the plan's least transfer: drive + `index_settle_s`) | transfer events |
| a visit's approach | its stop has begun, its arm is free | |
| a strap bolt | its rail's set has ended its work, + settle_s (the bolt's move) | the nutrunner's move starts at the set's work end |
| a module set | its two rails bolted | |
| an arm that takes its part | free after the set's retreat + MoveS + settle + the take's visit + MoveS + settle | rail arms (magazine), module arms (own pallet) |
| any other arm | free after its retreat + settle_s | |
| back to back | bay b+1's tube_in once bay b is at its last stop; its first index once bay b is out | `LineShift` (`layout/layout_bays.h`) |

Legs by `LegS`, or `LegToppS` for an arm with `leg_time_optimal`; process seconds are the work
rows' plus the line's (hold-down 0.3 s on a rail set and a bolt; the rivet set and the heads'
drop, 3.265 s, on a module set); moves by `MoveS` over the least distance from the arm's stock to
its set points less the legs (`line_terms.py`, the tool speed rule of `layout_terms.py`). Not
assumed: that a module is taken after the index (the plan's order), any order of the arms other
than their parts' stops. `cycle_bound <file>` prints the floors, bay 0's stops, and the binding
chain one line a stop.

**Line F (v47)**: 84.992 s a bay at 9 and at 8 (157.439 and 149.850 planned); the mix's
`s_per_module_bound` (84.992 + 84.992) / 17 = **9.999 s a module** against 18.08 planned
(+8.08 s, x1.81). The chain that sets it: the rail station's, at each of the five stops with
rails, rail set (3.667 s with its approach) + the bolt's move 0.3 + the bolt (6.583) + its
retreat (0.219) = 10.768 s, then the 3.626 s index: 14.395 s a stop; back to back, the next
tube only comes in when the leader reaches its last stop, so each bay adds tube_in and align
(8.417 s) and five such stops. The module arms' round trips (4.505 s from a set's work end to the
next approach on the least moves) and the module set (6.826 s) do not bind on the floor; the
plan's stops take 26-30 s each: its takes (both rail arms in turn from the one magazine, each
module from its pallet) start only once the tube has stopped, and the module arms wait on each
other at the module places; the floor lets a take fall in the index or the stop before. At 8 the last rail stop holds one rail, so
the chain is the same and so is the bound.
