# Rover cell: tube hole scatter in the fault count, and each rail held level at its place (task 428)

Task 424 found that a torque tube's rail holes stray (EN 1090-2 as the proxy: ±1 mm a hole for
class 2, ±2 for class 1; no tracker figure is published) and that round the tube this matters:
a rail that follows its hole turns c / 62 rad and moves its module's pins 2 c across. Task 427
set the fault rule: a module's two rails more than 0.5° apart in roll. This task puts the
holes' scatter into the fault count (`physics/fault_count.h`) and makes the rail station hold
each rail level and at its nominal place inside its tab's play while its strap is tightened
(`physics/rail_hold.h`).

## How to run it

Each figure below is one count of line Q (v60, chosen since task 475) at seed 1, 153 modules
(nine bays of 9 and nine of 8), 17-28 minutes at `--threads 4` (`layout/scorecard.md`, "Faults
per 1,000 modules"):

    bazel run --config=opt //physics:count_faults -- rover_cell_line_q --slots 7.1x13.5 --threads 4 [variant]

| Variant flags | Holes | Rail station |
|---|---|---|
| (none) | class 2 | level (the default; the KPI's record, written with `--write`) |
| `--rail-hold follow` | class 2 | follows its hole (before this task) |
| `--scale tube_hole_round=2 --scale tube_hole_along=2` | class 1 | level |
| `--rail-hold follow --scale tube_hole_round=2 --scale tube_hole_along=2` | class 1 | follows |
| `--tab 10` with either of the above | | level, the 10 mm tab |

The text prints the faults by kind, a section "tube hole scatter (task 428)" with each hole
kind's faults and how many a hole row is the largest term of, the margins and the causes.
`bazel test --config=opt //physics:physics_run_test //physics:rail_hold_test` checks the hold:
a rail released turned otherwise than the rule holds it fails (AC3).

## What changed

- **The table** (`rover_cell/faults/disturbances.csv`): `tube_hole_round` (the hole's arc off
  the tube's top line) and `tube_hole_along`, each hole on its own (Nextracker gang-drills its
  tubes), normal with EN 1090-2 class 2's ±1 mm as 3 σ (σ 0.333; class 1: the scale 2,
  σ 0.667), basis published (the proxy) with the 3 σ reading ours, as task 424 has them. They
  replace 410's `tube_hole_across` (0.3 mm drilling, ours) and its 1.0 mm along (ours). The
  holder's 0.2° roll of the tube stays as its own row, `tube_roll_held` (0.22 mm at the holes,
  common to a bay). All three enter physics now.
- **The rail station** (`physics/rail_hold.h`): `level` holds the rail level and at its nominal
  place while the strap is tightened, as long as its tab stays inside the hole's play less
  `rail_hold_keep` (0.34 mm, look L1's room in run 398's budget, kept for the rail look's own
  error); a hole beyond that turns the rail round the tube (or moves it along) by the excess
  only. `follow` sets the tab at the hole's centre. The play is computed from the tab's width:
  ±0.928 across and ±2.606 along for 12 mm, ±1.928 and ±3.899 for 10 mm.
- **Physics** (`physics/physics_run.h`, `rail_round`, `rail_along_m`, `strap_holds_rail`): the
  rail is turned in its grip from the grip on so that at its release it lies where the station
  holds it; the tool is measured turned with it (as the wrist would turn it; the arm's change of
  posture is left out, as for every look's correction). On a `rails_held` line the strap holds
  the rail where the gripper lets it go: without it, a free rail rocks 0.1-0.3° on the tube's
  ring of boxes (no tab in a hole and no strap are modelled), which alone used 0.29° of the
  0.5° rule on line P's bay of 8 as planned. `run_physics` and its records are unchanged.
- **The faults** (`rover_cell/faults/fault_kinds.csv`, `captures.csv`): `pins_across` (the
  module fitted across to its two rails' tops as its set look sees them; each side's pins
  within task 438's ±1.95 of their rail's slots, `bay/rivet.h`), `rail_roll` (a module's two rails' turns round the tube
  more than 0.5° apart: 427's rule, CS manual v3.3 §6.4, one capture row), and
  `rail_tab_unseated` read against the hole (its play by the tab's width). Along, the existing
  `joint_closed` now has the hole's shift in its terms.

## Results (R3)

Line Q, seed 1, 153 modules each. Task 464 re-made Q's bay of 8 (its grips, re-planned) while
these ran: the two class 2 counts were run again on it and gave the same record but for the
plan's hash; the class 1 and 10 mm counts are on the bay of 8 before 464.

| Holes | Rail station | Tab | Faults in 153 modules | per 1,000 | Hole-scatter faults: pins across / along / roll / tab | per 1,000 | Other faults |
|---|---|---|---|---|---|---|---|
| class 2 (±1) | follow | 12 mm | 74 | 483.7 | 0 / 0 / 23 / 0 | 150.3 | grip_slip 51 |
| class 2 (±1) | level | 12 mm | 51 | 333.3 | 0 / 0 / 0 / 0 | 0.0 | grip_slip 51 |
| class 1 (±2) | follow | 12 mm | 113 | 738.6 | 5 / 0 / 57 / 0 | 405.2 | grip_slip 51 |
| class 1 (±2) | level | 12 mm | 65 | 424.8 | 0 / 0 / 14 / 0 | 91.5 | grip_slip 51 |
| class 1 (±2) | level | 10 mm | 51 | 333.3 | 0 / 0 / 0 / 0 | 0.0 | grip_slip 51 |

All faults not of a hole kind are 419's `grip_slip` on wet glass (51 on Q, as task 430 counted
it); a module that slipped is not checked further, so the hole kinds are checked on the other
102 modules. No count shows a collision, a clearance under C16 or a motor at its limit: the least
clearance in physics is 52.240 mm against 50 (module_arm_a setting module 5 of the bay of 8),
52.214 with class 1 holes followed (rail_arm_0 setting rail 6).

- **Before (follow)**: class 2 holes give 23 `rail_roll` faults (150.3 a 1,000 modules; 225 a
  1,000 of the modules checked, as 427's 250.6), class 1 57 and 5 `pins_across`.
- **After (level)**: class 2 holes give none (fewer than 3 in 153; 427 has 0.02 a 1,000 with no
  look error kept, and keeping 0.34 mm costs roll room, so a few a 1,000 are not ruled out). The
  tightest margins are the tab across, 0.060 mm of 0.928 (bay 1 of 8, rail 1), and the rails'
  relative roll, 0.182° of 0.5°. Class 1 holes still give 14 `rail_roll` (91.5 a 1,000).
- **The 10 mm tab** (R4) takes class 1 holes to 0: its ±1.928 across leaves the station room to
  hold every rail level (largest relative roll 0.066°; tab across 1.671 of 1.928).

Line P (v58), counted the same way before task 438's fix to the pallet's hold and with the
across capture at 2.20 mm (this task's first counts; the branch's history holds the code):

| Holes | Rail station | Tab | Faults in 153 modules | per 1,000 | Hole-scatter faults: pins across / along / roll / tab | per 1,000 | Other faults |
|---|---|---|---|---|---|---|---|
| class 2 (±1) | follow | 12 mm | 74 | 483.7 | 0 / 0 / 25 / 0 | 163.4 | grip_slip 49 |
| class 2 (±1) | level | 12 mm | 49 | 320.3 | 0 / 0 / 0 / 0 | 0.0 | grip_slip 49 |
| class 1 (±2) | follow | 12 mm | 109 | 712.4 | 1 / 0 / 59 / 0 | 392.2 | grip_slip 49 |
| class 1 (±2) | level | 12 mm | 64 | 418.3 | 0 / 0 / 15 / 0 | 98.0 | grip_slip 49 |
| class 2 (±1) | level | 10 mm | 49 | 320.3 | 0 / 0 / 0 / 0 | 0.0 | grip_slip 49 |
| class 1 (±2) | level | 10 mm | 49 | 320.3 | 0 / 0 / 0 / 0 | 0.0 | grip_slip 49 |

Gates (no layout, plan or mass changed here): line Q 16.372 s a module over the mix after task
464 (< 18.0; `kpi/rover_cell.py`), platforms 7,104.9 / 6,287.5 kg (≤ 10,700 each), as v60
registered them.

## R4: the 10 mm tab (rail tab 10 x 2 x 6)

- **Faults**: above. With class 2 holes the 12 mm tab already gives none; with class 1 holes the
  10 mm tab removes the 15 roll faults the 12 mm tab leaves.
- **The rail's hold before the strap**: on lines P and Q each rail arm holds its rail until its strap's
  bolt is run (`rails_held`), so the tab does not hold the rail before the strap. Were a rail let
  go before its strap (as on the module-arm lines of 260-263), the tab is its only stop: the
  10 mm tab lets it turn 1.79° round the tube (0.86° with 12 mm) and slide 3.90 mm along (2.61),
  so 263's unclamped rails, dragged by a located module to the tab's stop (about 0.9° with
  12 mm), would reach about 1.8°, past 263's 1.7° a setter that sees the rails passes.
- **The strap's hold** (265, `bay/strap_clamp.h`): the clamp is the bolt's 11.0 kN preload
  carried round the tube to the rail's two pins (4.2 kN each after the capstan's loss at μ
  0.61); the tab takes no part in it. It turns the rails 0.025-0.101° back towards upright and
  moves each at most 0.125 mm, spending 0.13 mm of the hole across. With the 10 mm tab the hole
  has 1.0 mm more of play across and 1.3 mm more along, so that spend is a smaller share; the
  strap's tensions, the pins' 409 N of shear and the tube's 150 N m holder are unchanged. What
  the narrower tab gives up is the stop in roll if the strap's friction slips (at 1.79° instead
  of 0.86°): no figure for the strap's slip moment is in the tree.

## Assumptions and what is left out

- Each hole's errors are independent and normal with the tolerance at 3 σ (424). A gross
  misdrill is left to the rail look, as 424 has it.
- The holder's roll (`tube_roll_held`) is common to a bay and the station holds each rail level in
  the world, so it spends the tab's play like a hole's own error.
- The station keeps 0.34 mm of the tab's play (look L1's room) for the rail look's own error:
  with 0 it would give fewer roll faults and more tabs off their holes (`rail_hold_keep`, one
  capture row).
- A module is fitted across to its two rails' tops (the set look sees the rails); along, the
  joint is read as before (blind to the rails' shift, which is 0 under level).
- The strap is not modelled beyond holding the rail where it is let go: 265's turn back of up to
  0.1° is left out.
- 427's 0.5° is read as the relative roll of a module's two rails; read by the short edges it
  would be 0.23° (427 R4, open with Canadian Solar).
