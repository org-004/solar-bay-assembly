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
bazel test --config=opt //rover_cell/bound:bound_test
python3 -I rover_cell/bound/v25_gap.py      # where v25's plan spends what the bound does not
```

| File | What it is |
|---|---|
| `bound.h`, `bound.cc` | The bound: parameter file, precedence graph, terms. |
| `cycle_bound.cc` | The program: each term, the bound, the binding term; a sweep of stations; halving each parameter. |
| `bound_test.cc` | v25's figure (and that it is at most 375.27 s), a small bay by hand, the leg law, refusals. |
| `v25.json` | The retired cell's v25, every value from its layout, plan figures and scorecard, with its basis. |
| `rover_provisional.json` | The rover cell, every value `assumed: <reason>`. |
| `rover_cell_v1.json` | The rover cell's first planned layout (run 107), every value from its layout, plan and scorecard. |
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

1. **Critical path** (window). Inside the window the chain rail_set → module_set → locate →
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
4. **Span, per group** (cycle). Every step of a group, touching or not, takes station time:
   B · W_all ≤ n · span, so **cycle_s ≥ W_all / n**. Takes can hide in the exchanges; this term
   is the floor on that.

The bound is the largest of these; the program prints each and names the binding one. It also
prints the steady interval, between + w (B → ∞), the floor on `interval_s`.

## Assumptions (each term is a floor only under these)

- The time model of `src/` at a4ccdcc: leg law, `settle_s` a move, R10 and the release rule. A
  model that lets a station work without a move between visits, or touch the bay before the
  clamp ends, needs the bound redone.
- One bay in the lane at a time; the exchange between bays (between) cannot be shortened by any
  station.
- Process times and leg lengths are per kind, the same at every point. Each station does one
  step at a time; a station holds at most the parameter's rails or modules.
- Not floored (would need the layout): the move from the pallet or rack to the bay and between
  holes beyond `settle_s` (needs the distances and the stations' speeds), tool changes (need
  which tools a station carries), waits forced by sharing a beam or a zone.

## Results

| Parameters | Bound | Binding term | Exchange share | Window floor |
|---|---|---|---|---|
| `v25.json` | 207.052 s (v25 planned 375.27 s) | `group:pin_arms`: head 1.925 + 422.201 / 3 + tail 0 | 64.393 s | 142.659 s |
| `rover_provisional.json`, 3 fastening stations | 229.326 s | `group:fastening` | 86.667 s | 142.659 s |
| `rover_cell_v1.json` (run 107: the layout's figures, one rover; planned 651.09 s) | 225.315 s | `group:module_arm`: head 0 + 189.191 / 1 + tail 7.051 | 29.073 s | 196.242 s |

The rover's bound for 1 to 4 fastening stations and its sensitivity to each parameter are what
the second command above prints; the run that added this page recorded them in its report.
