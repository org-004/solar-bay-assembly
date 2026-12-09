# A lighter rivet arm for line K (task 332)

This screen asks which arm lighter than line K's four KUKA KR 20 R1810-2 rivet arms (v52, run 319)
can carry K's 8 kg rivet head at K's rivet places within the stop's time. It is a screen and a report:
nothing is registered or chosen, and main is untouched. **Two candidates pass every check row and
plan complete and verified at 9 and at 8: four KUKA KR 10 R1100-2 (route A, once the data sheet's
payload diagram is read in full) and four Universal Robots UR10e (route B).** No published rivet head
of 5 kg or less sets ¼ in stainless bulbing rivets (route C).

## Candidates

| | K (v52): KR 20 R1810-2 | **A: KR 10 R1100-2** | **B: UR10e** |
|---|---|---|---|
| layout (9 / 8) | `rover_cell_line_k` / `_m8` | `rover_cell_line_k_kr10` / `_m8` | `rover_cell_line_k_ur10e` / `_m8` |
| placement | 1.40 m out, base 0.45 m, yaw 180°/0° | 1.08 m out, base 0.90 m, yaw 0°/180° (319's) | 1.20 m out, base 0.90 m, yaw 0°/180° |
| load row: 8.0 kg at Lz 0.102 m, Lxy 0 | 20 kg rated | **passes**: inside the diagram's 8 kg curve [1] | passes: 12.5 kg (10 kg to 150 mm offset [3]) |
| check rows at 9 / at 8 (pass of all) | 951/951, 918/918 | **951/951, 918/918** | **951/951, 918/918** |
| least clearance / work clearance (plan) | 0.0531 / 0.0189 m | 0.0531 / 0.0187 m | 0.0531 / 0.0187 m |
| derived s a module (below) | 15.58 (planned) | 15.38 | 15.71 |
| **planned s a module, mix** | **15.58** | **15.97** (140.00 / 131.45 s a bay) | **16.17** (141.67 / 133.23 s) |
| steady stop (bay 2 stage 4) | 25.46 s | 26.25 s | 26.81 s |
| rivet arms busy a stop | 9.83-9.86 s | 10.40-10.42 s | 10.68-11.26 s |
| rivet arms' torque (inverse dynamics, plan) | 0.8600 of 0.90 | 0.8900 of 0.93 | not gated: no motor model |
| one rivet arm's mass (`mass.py`) | 566.6 kg | 224.0 kg | 163.8 kg |
| **mass in transit saved, four arms** | 0 | **1,370 kg** | **1,611 kg** |
| saved on main's rows (no mount steel) | 0 | 1,096 kg | 1,337 kg |
| whole cell (K's 16,978.5 kg on main's rows less the saving) | 16,978.5 kg | 15,882.5 kg | 15,641.7 kg |

Sources: [1] KUKA, KR 10 R1100-2 data sheet 0000-290-003 V17.1 (2019), page 1, "Payload diagram"
(hci.rwth-aachen.de copy, as `arm/arm_catalog.h`). [2] KUKA KR C4 brochure (controllers, as run 321).
[3] Universal Robots, UR10e User Manual 711-039-00 (SW 5.25.1), section 9.1 "Maximum Payload", chart
on manual page 98 (PDF page 95): 10 kg flat to 150 mm CoG offset, 8 kg at 350 mm; the 12.5 kg rating
holds to about 100 mm. [4] Universal Robots, UR10e technical specification (2026): 12.5 kg, 1,300 mm,
33.3 kg including cable, control box 12 kg, pendant 1.6 kg, joint speeds 120/120/180/180/180/180 °/s.
Plans: `docs/rover-cell-rivet-arm/plans/rover_cell_line_k_{kr10,ur10e}{,_m8}.json`, kept out of
`rover_cell/plans/` (a plan there needs a committed score and adds ~55 s each to
`//layout:scorecard_test`, which then passed its 900 s timeout). Scored from `score_layout`'s
runfiles, every gate passing (`bazel run` fixes `PLAN_DIR`):

    cd bazel-bin/layout/score_layout.runfiles/_main && PLAN_DIR=$ROOT/docs/rover-cell-rivet-arm/plans \
        UR10E_XML=../+menagerie_model+menagerie_ur10e/ur10e.xml ../../score_layout rover_cell_line_k_kr10

## A: the KR 10 R1100-2 carries the head by KUKA's diagram

The data sheet [1] draws curves for 5 (rated), 6, 7, 8, 9, 10, 10.5 and 10.9 kg (the last at the
flange). Rendered at 600 dpi and read by pixel against the axis ticks (about 3 mm):

| curve | flat at Lxy | flat to Lz | on the axis at Lz |
|---|---|---|---|
| 6 kg | 158 mm | 197 mm | 245 mm |
| 7 kg | 141 | 161 | 196 |
| **8 kg** | **128** | **126** | **155** |
| 9 kg | 108 | 104 | 133 |
| 10 kg | 101 | 84 | 111 |
| 10.5 kg | 97 | 44 | 74 |

K's head is 8.0 kg with its centre 102 mm along the flange's axis and on it (the checker's
volume-weighted centre of the tool's boxes): **inside the 8 kg curve, 53 mm short of its end on the
axis and 24 mm inside its flat part's end; it is also just inside the 9 kg curve (Lz 104 mm).**
Verdict: by the published diagram the KR 10 R1100-2 carries the rivet head. KUKA's words still
stand: "The specific load case must be verified using KUKA.Load"; the data sheet prints no load
inertia limit, so the head's inertia is not checked.

Encoded from the source, not by raising the rating: `ArmModel::payload_curves` (`arm/arm_catalog.h`)
holds the six curves above; the load row (`layout/layout_check.cc`) passes a load above the rated
5 kg only where `CurveHolding` finds a curve that holds it, and the row's limit is then that curve's
mass (row: "8.0000 kg, limit 8.0000, inside the payload diagram's 8.0 kg curve"). Every other arm
and every load at or under its rating is judged as before. `//arm:arm_catalog_test` checks the reading.

## B: UR10e placement

`make_line_k.py --model ur10e`. Each UR10e stands under its place's middle, elbow outboard and up,
and reaches both of its holes by turning its base 69° (poses by IK on Menagerie's model). The waits
are the outer hole's pose 0.25 m down its axis; in transit each folds along the platform with its
shoulder's offset outboard. Placements tried, with `check_layout` in full:

| place | rows failing | what failed |
|---|---|---|
| 1.08 m out, base 0.60 m | 13 of 951 | 3 transport (stowed upper arm 0.1245 m into the band between racks); 10 rover rows (upper arm waits 0.126 m from the rover's body: 0.0068 m with the rover 100 mm across and turned 1°) |
| 1.20 m out, base 0.60 m, stow outboard | 8 of 951 | rover rows: a hole 100 mm away from the arm out of reach with the tool upright (0.000) |
| **1.20 m out, base 0.90 m** | **0 of 951 (0 of 918 at 8)** | least rover row 0.0500 m is K's (a strap bolt); transport envelope 0.0224 m |

The UR10e has no motor model here (`ModelHasTorqueLimits`), so its moves are timed by joint speeds
only and no torque gate or physics torque applies to it.

## C: a lighter head

| head | mass | ¼ in stainless | cycle | source |
|---|---|---|---|---|
| Gesipa GAV 8000 gun | ~2.5 kg | no: stainless to 5 mm | 1.25 s theor. | GAV brochure 04/2023, p. 17 |
| Titgemeyer SAN2RH | 5.6 kg | yes: 6.4 mm incl. Magna-Bulb class | not published | "The SAN system" 10204EN1121, p. 4 |
| Gesipa GAV HF gun (K's) | ~7 kg | yes: to 8 mm all materials | 2 s theor. | GAV brochure 04/2023, p. 17 |
| Gesipa GAV NEO | not published | to 6.45 mm, material not stated | ~2 s | gesipa.com GAV NEO page |

**None published at 5 kg or less sets ¼ in stainless bulbing rivets**, before its bracket. The SAN2RH
(5.6 kg) would sit inside the KR 10's 6 kg curve only without a bracket; with ~1 kg of bracket, inside the 7 kg curve.

## Time: derived and planned

`python3 -I docs/rover-cell-rivet-arm/timing.py REPORT_K REPORT_X MODEL` (reports by
`check_layout <name> --report-out`). In K the chain through place 1 binds each stop: set at place 1,
then the tack (move from the wait, approach, 3.0 s), then the finish (move, approach, a 1.0 s wait for
place 0's finish on the shared rail, 3.0 s, retreat), then the index. Derivation: K's planned moves of
`rivet_arm_1a` scaled by the checker's move law (1.5 × the largest |Δq|/speed + 0.3 s) on each
arm's own poses with its catalogue speeds; legs and rivets unchanged; the stop changes by the change
in the two chain moves, and the mix by that × 9/17 a module.

| move | K planned | law KR 20 | law KR 10 | derived KR 10 | law UR10e | derived UR10e |
|---|---|---|---|---|---|---|
| wait → tack | 0.79 s | 0.62 | 0.36 | 0.46 | 0.38 | 0.48 |
| tack → finish | 0.93 s | 0.73 | 0.69 | 0.87 | 1.16 | 1.47 |
| chain, a stop | | | | −0.38 s | | +0.24 s |
| **derived s a module** | 15.58 | | | **15.38** | | **15.71** |

The plans differ from the derivation. In each, the rivet chain still binds the stop: the index starts
when place 1's finish has retreated (K 352.95 s, KR 10 362.38, UR10e 366.53). The KR 10 plans slower
than its speeds suggest (+0.79 s a stop against K, rivet arms busy 10.4 s against 9.8): its moves are
torque-timed (`move_time_optimal` 0.89) with 8 kg on an arm rated 5 kg. The UR10e's 120°/s base and
shoulder slow its tack-to-finish move (+1.35 s a stop). Both stay at least 1.83 s a module under the
18.0 s gate.

## Recommendation for the next line run

**Plan the KR 10 R1100-2 (A):** it saves 1,370 kg (1,096 on main's rows), passes every check row and
every scorecard gate, including the torque gate (rivet arms 0.890 of 0.93), at 15.97 s a module. What
it must still prove: **KUKA.Load for 8.0 kg at Lz 102 mm with the head's inertia** (the data sheet's
diagram is read by eye to ~3 mm; the 8 kg curve has 24 mm in hand); the head's real centre of mass with
its hose package; physics of the whole planned line (bay 0 passes, below) and its mixed runs. The **UR10e (B)** saves 241 kg more (1,611)
at 16.17 s and its payload chart covers the head outright, but it carries no motor model, so the torque
gate and physics torque cannot be shown; take it up only with UR's joint torque data added to the
catalogue, and check its stiffness at the 25 kN head's reaction.

## Physics (R6)

`bazel run //physics:run_physics -- rover_cell_line_k_kr10 --bay 0` (the KR 10 line's plan at 9 copied into
`rover_cell/plans/`, bay 0; not committed): **131 steps run, 0 infeasible; the rivet arms' worst
motor ratio 0.8920 (rivet_arm_0b, A1) against the KR 10's 0.93: a margin of 0.038**; joint tracking
≤ 0.15 mrad, tool point ≤ 0.08 mm; least clearance 0.0531 m; physics_share 0.8923 (K: 0.9016).
The module arms' 0.9689 and nut arms' 0.9042 are K's. The UR10e has no motor model: no torque margin.

## Files

- `mass.py`: the mass rows of one rivet arm by candidate and the saving (321 and 326 basis).
- `timing.py`: the derivation above.
- `ur_ik.py`: the UR10e IK probe used to find the placement and the waits.
- `../rover-cell-line-k/make_line_k.py --model kr10|ur10e`: the layouts.
