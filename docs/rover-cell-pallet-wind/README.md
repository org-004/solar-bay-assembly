# Wind and takes on the modules left standing on an opened pallet (task 487)

A study on branch `org/487-find-whether-wind-or-the`, from `main` at 3b8dff28 (task 484 had not
landed: grip figures here are 419's SAB cups and are not judged). It puts every module of an opened
pallet into physics as a free body, empties each pallet by line Q's own takes under each take's gust,
and counts what falls or moves past the next take's reach. Landed by task 490: the model and its rows are in the count by default on `main`,
and line Q docked (`docs/rover-cell-line-q-dock/README.md`) carries the 15 deg dock as layout data.

## The answer

- **Q's pallets as committed fail, and badly.** The layout gives the opened stack nothing but its deck
  (`pallets[].how`: "standing on their long edge"). A 30 mm frame stands on its own edge only below
  a 1.5 deg lean (half its thickness over half its height). Under the count's wind the windward push
  and, worse, the leeward suction peel the end modules off the stack. Over the count's 153 takes:
  **322 pallet faults, 2,104.6 per 1,000 modules** (240 fallen, 82 moved past the take's reach).
  That is ten times every other cause in the count together.
- **Where it starts:** no fault at gusts up to 2 m/s at 10 m. At 3 m/s the last two modules fall
  (26 per 1,000). From 4 m/s on, stacks of every size fail (529 per 1,000), rising to 8,065 at 12 m/s.
  Physics agrees with statics by hand: a lone upright module tips when 1.3 q A at half its height
  passes m g t/2, a 2.6 m/s gust at 10 m; the front module of a full stack under the leeward suction
  alone at 4.2 m/s (static; the steady gust applied at once tips it from 3-4 m/s).
- **The take itself does not disturb the stack.** In still air, 153 takes leave every module within
  0.79 deg of where it stood as opened (that is the opened stack righting itself from its drawn
  lean; with no lean the next module turns 0.0000 deg). The 45 deg retreat parts the module from the
  next at once. In wind the take matters only by exposing a new face: 152 of the 322 faults are found
  right after a retreat.
- **What holds it: lean the dock back against a backstop.** A dock whose deck leans back 15 deg
  (LONGi's support "at 75 deg") with a plate behind the stack: **0 pallet faults** under the count's
  gusts and at every fixed gust 0 to 12 m/s. At 12.5 deg also 0 under the count's gusts. At 10 deg,
  3 (19.6 per 1,000), failing at 12 m/s. A plate alone with the stack upright: 74 (483.7). A screen
  alone: 234 (1,529). Turning the pallets: 1,791 / 1,758 (no gain: wind directions are uniform).
- **Land: the 15 deg backstop dock (option a).** Bench test below.

## How the pallet is modelled (R1)

`physics/pallet_stack.{h,cc}`; the count's side `physics/fault_pallet.cc`.

| Item | Value | Basis |
|---|---|---|
| Modules | 36 boxes 2,382 x 1,134 x 30 mm, 32.4 kg, free bodies, standing on the long edge, glass toward the arm, 30.5 mm apart | published (library, parts.md); layout's `pitch` |
| Stack's lean as opened | `module_lean`'s draw (normal 1 deg) for the whole stack, one draw a pallet | ours (the row's); the modules touch, so they lean together |
| Deck tilt | `pallet_tilt`'s draws about x and y (uniform 0.5 deg) as gravity's turn | ours (the row's) |
| Packaging once opened | straps and carton off (the take cannot reach a strapped module); the bottom tray stays: 50 mm curbs at the back and both ends, open at the front | published (makers cut the straps before taking: Jinko, LONGi, Aiko, 411 rows P2-P3); curb height ours |
| Support | none (Q's layout has none) | Q's layout |
| Frame on frame friction | 0.3 (`pallet_frame_friction`) | published: Al on Al 1.05-1.35 dry, 0.3 lubricated ([Engineering ToolBox](https://www.engineeringtoolbox.com/friction-coefficients-d_778.html)) |
| Frame on tray | 0.4 (`pallet_tray_friction`) | published: wood on clean metal 0.2-0.6 (same) |
| Wind | each take's `wind_gust` and `wind_direction` draws (the run's own), x 0.757 to the stack's height (`pallet_wind_height_factor`), steady for 6 s before the take (`pallet_stand_s`, ours) and through it | the count's rows; EN 1991-1-4 eq. 4.8 at 1.5 m (437, W1f) |
| Pressure | windward face +0.8, leeward face -0.5 (suction, pulling that module off), times the sine of the wind's angle to the face; the stack's ends the same on each module's edge | published: EN 1991-1-4 Table 7.1 zones D/E, h/d 1 |
| Under the canopy | no reduction: C1's skirts hang to 2.75 m, the stack's top is 1.886 m | `docs/rover-cell-canopy/` |
| Take | from Q's plan: 2 s work, then the retreat 0.4 m toward the cell and up at 45 deg in 0.843 s (smoothstep), the module held on that path | `approaches`, plan segment step 20 |
| Contacts | elliptic cones, impratio 10, solref 0.005 s, step 1 ms | ours; see sensitivity |

The count empties each pallet place by the count's own takes in order (bay after bay, takes in the
plan's order, a full pallet every 36): 5 pallets over 153 modules, both pallets, both bay types.

## The fault (R2)

Two kinds in `rover_cell/faults/fault_kinds.csv`, measured after every stand and every retreat
against where each module stood as opened:

- `pallet_fallen` (spoilt): off the deck or turned past 30 deg.
- `pallet_moved` (line stops): turned past `pallet_take_turn` 3 deg or moved past
  `pallet_take_slide` 50 mm in the deck's plane. Basis: the take's look and approach are sized for
  the corrected rows at three sigma (`module_lean` 1 deg, `pallet_place` 50 mm).

Each module found so is a fault; the stack is then set right, upright (the line stops), and the
emptying goes on. A module can fault again after restacking.

## Faults against gust and modules left (R3)

Every take at one fixed gust (directions drawn), Q as committed, 153 takes, per 1,000:

| gust at 10 m, m/s | 0 | 2 | 3 | 4 | 6 | 8 | 10 | 12 | drawn |
|---|---|---|---|---|---|---|---|---|---|
| fallen + moved | 0 | 0 | 4 | 81 | 246 | 349 | 621 | 1,234 | 322 |
| per 1,000 | 0 | 0 | 26.1 | 529.4 | 1,607.8 | 2,281.0 | 4,058.8 | 8,065.4 | 2,104.6 |

By modules left on the pallet at the take (faults; takes in brackets):

| gust | 36-28 (45) | 27-19 (36) | 18-10 (36) | 9-5 (20) | 4-3 (8) | 2-1 (8) |
|---|---|---|---|---|---|---|
| 3 m/s | 0 | 0 | 0 | 0 | 0 | 4 |
| 4 m/s | 24 | 17 | 16 | 7 | 5 | 12 |
| 8 m/s | 79 | 58 | 66 | 89 | 45 | 12 |
| drawn | 52 | 68 | 83 | 76 | 31 | 12 |

The stack starts to fail at its thin end (2 left) at 3 m/s and at every size from 4 m/s.

### The count on Q with the pallets in

`count_faults rover_cell_line_q --slots 7.1x13.5` (seed 1, 18 bays, 153 modules, 1,596 s at 3
threads), faults by kind and cause:

| Kind | Faults | Per 1,000 | Outcome | Cause |
|---|---|---|---|---|
| pallet_fallen | 240 | 1,568.6 | spoilt | wind_gust 170 and the take 152 over both kinds |
| pallet_moved | 82 | 535.9 | line stops | (as above) |
| grip_slip | 51 | 333.3 | line stops | glass_wet (419's SAB cups; 484 takes them to 0) |
| **all** | **373** | **2,437.9** | | |

Pallet faults by the take's gust at 10 m (takes / faults): 0-2 m/s 13 / 0; 2-4 25 / 0; 4-6 40 / 58;
6-8 30 / 70; 8-10 31 / 84; 10-12 14 / 110. By modules left: 36-28 45 / 52; 27-19 36 / 68; 18-10
36 / 83; 9-5 20 / 76; 4-3 8 / 31; 2-1 8 / 12. The pallets-only run gives the same 322.

With the hold to land, `--pallet-hold backstop:15` (1,590 s): **51 faults in 153, all `grip_slip`
(333.3 per 1,000), 0 pallet faults**; the pallets' least room is 2.19 deg of 3 (a module of a full
pallet turned 0.81 deg: the opened stack settling from its drawn lean onto the plate).

## Ways of holding the stack (R4)

Pallet faults from the count's draws (seed 1, 153 takes; the same draws as the count). Other faults
are the count's, the same for every hold: the holds touch only the stack, which no arm run sees.

| Option | Pallet faults per 1,000 | Other faults per 1,000 | s a module | kg a platform | Least clearance | Stows | Sources |
|---|---|---|---|---|---|---|---|
| Q as committed | 2,104.6 | 333.3 | 0 | 0 | as Q | as Q | this study |
| **(a) dock leaned back 15 deg, plate behind** | **0** (0 at every gust 0-12) | 333.3 | not planned; est. <= 0.1 | +125 (ours) | 0.030 m tool to plate at the last take (work 0.015) | plate folds onto the tilting top, the dock stowed on deck as today | LONGi support at 75 deg (411 P3); EN 1991-1-4 |
| (a) 12.5 deg | 0 | 333.3 | as above | +125 | as above | as above | |
| (a) 10 deg | 19.6 (fails at 12 m/s: 300.7) | 333.3 | as above | +125 | as above | as above | |
| (a) plate only, upright | 483.7 | 333.3 | 0 | +60 (ours) | 0.030 m | folds down | |
| (b) screen at the pallet (back and ends, x 0.3) | 1,529.4 | 333.3 | 0 | +50 (ours) | > 0.3 m | folds onto the dock | EN 1991-1-4 Fig. 7.20 (shelter 0.3) |
| (b) + (a) 15 deg | 0 | 333.3 | as (a) | +175 | as (a) | as both | |
| (c) pallets turned 90 deg | 1,790.8 | 333.3 | not planned | 0 | not checked | as Q | |
| (c) pallets turned 180 deg | 1,758.2 | 333.3 | not planned | 0 | not checked | as Q | |

- (b) Skirts lowered to the pallets are not possible: a full stack reaches x = +-4.99 m, past the
  side hems' line at +-4.80 m. A screen shelters only winds from behind and the ends; from the front
  the leeward suction still pulls the last module off backwards.
- (c) The count draws the wind's direction uniform (`wind_direction`, ours), so facing only reshuffles
  draws; the arm can take only the front module, so the order of takes has no lever.
- (a)'s kilograms (ours): a hinged tilting top on Q's two stands (RHS 80x40x3, ~9 m, 49 kg; jack 15 kg)
  and a back plate (RHS 60x40x3 frame and slats, ~60 kg). Platform a 7,104.9 -> 7,229.9 kg, b 6,287.5
  -> 6,412.5 kg (gate 10,700). The plate carries the stack's lean, 36 x 32.4 kg x g x sin 15 deg =
  2.96 kN, plus 0.18 kN of a 12 m/s gust: LONGi asks a support of >= 660 kg (6.5 kN).
- (a)'s seconds are not planned: the take poses tilt 15 deg about the pallet's x and each slot moves
  0.147 m back. The later task re-plans the takes and runs Q's physics (C16, torque) at the tilt.

**Land (a), 15 deg.** At 15 deg the front module under the leeward suction holds to a 13.7 m/s gust
by statics and 12-14 m/s in physics, above the 12 m/s stop; 10 deg does not. A bench test to trust it:
a real opened 36-module pallet on the tilting dock at 15 deg, emptied one module at a time from the
front by a suction lifter along the planned retreat, with a fan or a measured natural wind of at least
12 m/s at the stack (0.757 x the 10 m gust, i.e. 9.1 m/s at 1.3 m) from behind and from the front:
every module stays within 3 deg and 50 mm until taken, the last one included; and the force on the
plate stays under its rating.

## Working-wind limit for Q as committed (R5, comparison only)

Q's pallets need nothing only below a 2 m/s gust at 10 m (0 faults at 2, 26 per 1,000 at 3). At the
reference site that is above 93.9 % of hours: 6,277 of 7,300 working hours a year more than the
12 m/s stop already takes (`hours.py`, the count's Weibull). Not a way to work.

## Sensitivity of the model (probe, one pallet, 6 takes, wind from behind)

Faults at gusts 3 / 4 / 5 / 6 m/s with no hold, and at 10 / 12 / 14 m/s on the 15 deg backstop:

| Model | none 3/4/5/6 | backstop 15: 10/12/14 |
|---|---|---|
| as counted | 0/6/7/7 | 0/0/7 |
| step 0.5 ms | 0/6/7/7 | 0/0/7 |
| contacts solref 0.02 (MuJoCo's default) | 0/7/7/7 | 0/0/7 |
| frame friction 1.05 | 0/6/7/7 | 0/0/7 |
| tray friction 0.2 | 0/6/7/7 | 0/0/7 |
| leeward cp 0.3 (EN's h/d 0.25) | 0/0/0/7 | 0/0/0 |

The step load (a steady gust applied at once) is conservative against a gust's rise: by statics the
front module of a stack tips at 4.2 m/s and the 15 deg backstop's at 13.7 m/s.

## Commands

    bazel test --config=opt //physics:pallet_stack_test     # AC1: the front of ten tips at 8 m/s from behind, stands at 0; on a 15 deg backstop stands
    bazel run --config=opt //physics:count_faults -- rover_cell_line_q --slots 7.1x13.5 --threads 3      # the count with the pallets (AC2, R3)
    bazel run --config=opt //physics:count_faults -- rover_cell_line_q --slots 7.1x13.5 --threads 3 --pallet-hold backstop:15
    bazel run --config=opt //physics:count_faults -- rover_cell_line_q --slots 7.1x13.5 --pallet-only --threads 6 \
        --pallet-sweep 'none;backstop:0;backstop:10;backstop:15;screen:0.3;backstop:15,screen:0.3@-1,0,2,3,4,6,8,10,12'
    bazel run --config=opt //physics:count_faults -- rover_cell_line_q --slots 7.1x13.5 --pallet-only --threads 6 \
        --pallet-sweep 'turn:90;turn:180;backstop:12.5;backstop:15,turn:90@-1'
    bazel run --config=opt //physics:pallet_probe -- --gust 4 --azimuth -90 --takes 6 --stand 6 [--backstop 15] [--dt 0.0005] [--solref 0.02] [--frame-mu 1.05] [--tray-mu 0.2] [--cpl 0.3]
    python3 -I docs/rover-cell-pallet-wind/hours.py

`--no-pallet` gives the count without the pallets (as before 487); `--pallet-hold HOLD` counts with a
hold. A pallet-only sweep takes ~50 s a row at 6 threads after ~160 s of loading.

## Assumptions and limits

- The stack's own lean is `module_lean`'s spread for the whole stack; a stack drawn past 1.5 deg falls
  as opened. After a fault the stack is set right upright.
- The gust is held steady for 6 s of the 20-35 s between two takes of a pallet, and applied at once.
- Pressure only on the exposed faces; a gap opening inside the stack takes no wind. The arm's tool on
  the glass during the 2 s work does not hold the front module.
- A screen's shelter factor 0.3 is EN 1991-1-4's for walls behind walls, used outside its scope.
- (a)'s and (b)'s kilograms are ours; (a)'s seconds and C16 at the tilted take are not planned.
