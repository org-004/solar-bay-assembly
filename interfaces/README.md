# interfaces/

What the two programs of this repository agree on: the rover cell (`rover_cell/`)
and tube placement in the field (`field_placement/`). One home for each shared figure, so that no program keeps its own
copy.

## The rule: a change by a task that states its effect (C15)

The owner's constraint C15 (2026-12-02) replaced "a change only through the owner"
while the owner is away. A value here is set or changed by a task, under four
conditions:

- the task says what each program that reads it gains and loses:
  - **rover cell:** which of its pieces, layouts and tests read the field, and what they do now;
  - **tube placement in the field:** which placements, times or margins move, or that none do;
- the change is recorded below, under "Changes", with its date, run and reason;
- each field says its basis: decided (by the owner), derived (with the run), or ours;
  a field the form leaves open stays `null` with its reason;
- a change that would make another program's landed work fail names the repair
  and queues it, or is not made.

The owner is told; nothing waits for them. The change lands in one commit whose
message says the same. A figure is set by changing its `value` from `null` to a
number in the unit beside it; the document's `status` is `"set"` once the
programs' figures are set, and until then the reader refuses every value
(below), so that no program computes with a guess.

## Who may use it

Every program's directory, through `//interfaces` (its targets are visible to every
package). Nothing here may use a program's directory, nor the shared packages: the shared contract
depends on no program's code: `interfaces/BUILD.bazel` lists no dep on either.

## What it holds

| File | What |
|---|---|
| `interfaces/rover_envelope.json` | The rover's envelope: width, length, height, ground clearance, mass, payload, speeds, tube axis height range, rotation range, end height difference, axial travel, grip, alignment error; (run 105) inner clear width, track, the field's acceleration, the cell floor's speed and acceleration; (run 145) wheelbase, steering lock, turning radius, the cradles' side-shift range, the masts' positions along the bay, the pile-free span; (run 194) the steering rate and its units' mass and power, pitch, the roll drive's added mass and the masts' speed and acceleration (these three open), and `bays`: the 9- and 8-module bays the rover carries, each a design case, asked for by module count; (task 327) the drive for a 15 % grade laden (`drive_*`: force to hold and to start, rolling resistance, weight on the driven wheels, traction ratio, wheel torque, mass, added mass, peak and added power), the sensors' summed mass and power, and `sensors`: the grip IMU, the profilers and the snapshot camera the placement controller reads, each asked for by name; (task 355) run 352's suspension (`suspension_*`: design point, the least that passes, added mass, lock time, locked corner stiffness, power; its form in `suspension_about`), the locked field speed `speed_travel_locked` and the tyre's widest section `tyre_section_width_max`; (task 362) run 360's drive at 2.0 m/s (`drive_power_continuous`, the `drive_*` values re-derived) and the battery charged at the cell (`battery_*`: cells, energy, mass, charge power and time, energy a cycle and a shift, string voltage, contact current; its form in `battery_about`). (task 374) run 370's softer suspension (`suspension_rebound_ratio` added, the `suspension_*` values re-set), the working tyre on all ground (`tyre_vertical_stiffness`, `tyre_deflection_ratio`), run 367's design soils (`soil_*`, `accel_start_soft_ground`; their form in `soils_about`) and the published charge voltage (`battery_string_voltage_max` 56.7 V). (task 379) the Trelleborg 180/90-16 AF302 at 2.2 bar (`tyre_outside_diameter`, `tyre_rolling_radius`, `tyre_inflation_pressure`, `tyre_rated_load_driving` and `suspension_stroke_half` added; the `tyre_*`, `suspension_*`, `drive_*` and three `battery_energy*` values re-set). (task 434) run 429's four lashing eyes (`tie_down_*`: count, place, protrusion, rating, mass), `frame_added_mass` and the rover everything counted, `mass_counted`. Each field has a unit, a value and its basis; `status` is `"set"`. The form, since run 145 the rover beneath the modules (run 140's machine), is in `form`, the last change in `set`, the record it replaced in `replaces`. |
| `interfaces/rover_envelope_105_portal.json` | Run 105's straddle portal, form (b'), as run 105 set it, `status` `"superseded"` (run 145; `superseded` says by what and why). Kept, figures unchanged and readable, for the work landed on the portal: the portal cells (`rover_cell/layouts/rover_cell_v2*.json`, `rover_cell_v3.json`) read their figures here (`layout/layout_rover.h`, `RoverEnvelopePath`), and field placement's model of runs 104-127 is the portal's. Nothing new is built on it; it goes when no landed work reads it. |
| `interfaces/rover_envelope.h` | Its reader, `cell::interfaces::RoverEnvelope`: hands out a figure only when the document's status is `"set"` (or `"superseded"`, a replaced record) and the value is a number, and throws `NotSet` otherwise; a bay's by `bay_value`, a sensor's by `sensor_value` (task 327). |
| `interfaces/rover_envelope_test.cc` | The committed envelope is set, has every field with its unit, a value for each but the six left open, both bays of the mix at their holds (run 194), the drive's figures as its sizing derives them and the three sensors summed (task 327), the suspension and the 1.29 m body as run 352 derives them (task 355), the drive at 2.0 m/s and the battery as run 360 derives them (task 362), the soft suspension, the working tyre, the soils and the 2.7 V charge (task 374), the AF302 tyre, its damping and the drive for its radius (task 379), the lashing eyes and the rover everything counted under the 2,600 kg gate (task 434), each of run 145's fields with run 140's figure, figures that hold together; the portal's record is superseded and still hands out its figures; and the reader refuses what is not set. |

What it will hold, as the programs come to agree on it: the parts as all programs see
them (the tube, the module, the rails, their tolerances), the form of a row of the
field that the field placement reads, and the
interfaces between the rover and the cell. Each arrives by a task, as above.

## Build and test

`bazel test --config=opt --config=agent //interfaces/...`. Units are SI throughout:
metres, kilograms, seconds, radians, newtons.

## Changes

### 2026-12-11, task 523 (`523-take-the-sun-shrouds-off`): J and F off the rover; the drive and battery kept

**What.** The owner decided on 2026-12-11 that the field rover carries no sun structure, as the cell carries no
canopy: the joint is assumed readable (`directives/objectives.md`, Program 3); a bench test (the owner's) is what
would reopen it. Task 486's J and F (task 441's design) come off the rover, the scene and this envelope. The drive
and battery stay as 486 sized them for the rover with J and F, so they keep a margin
(`docs/rover-drive/envelope523.py`, `--check` passes):

| Field | Before | After | Basis |
|---|---|---|---|
| `shroud_joint_mass`, `shroud_far_mass`, `shroud_added_mass`, `shroud_close_time` | 38.8, 18.8, 57.6 kg, 0.45 s | **removed** | the owner's decision |
| `mass_counted` | 2,533.9 kg | **2,476.3 kg** | der: the sum without J and F; gate 2,600 kg, **margin 123.7 kg** |
| `tyre_deflection_ratio` | 0.209 | 0.205 | der: 2,888.7 kg laden over 215 kN/m |
| `snapshot_camera` | inside J's trough, after J's skirts | on the near cradle at the same pose; P1 is its 0.6 s capture alone | the PRO S's rating (80 klux, pub) against the joint's shade (3.4-20 klux) |
| `drive_*`, `battery_*` | 486's | **unchanged** (bases note the margin) | kept: the 9,520 N start gives **1.064 m/s^2** on the 2,888.7 kg laden rover (1.0 needed); a shift needs **10.46 of 13.96 kWh** usable (margin 3.50) |

**Effect on each program.**

| Program | What changes |
|---|---|
| Rover cell | Reads no changed field. **Task 486's R6 probe no longer applies**: it found rivet_arm_0a's link 4 151.4 mm into J's floor and nut_arm_0 98.1 mm into F's far wall (v67: 151.1 mm, and nut_arm_1's M12 nutrunner 148.3 mm into J's wall), and asked for J and F to be folded clear of the lane or the cell re-planned. With nothing on the rover's carriage for the sun, the chosen line's plan stands as it was planned; nothing is queued for the cell's manager. |
| Field placement | The scene carries no J or F: their bodies, their C16 rows (`c16_shroud_j`, `c16_shroud_f`), P1's wait for J's skirts and `--shrouds` are gone; P1 is the PRO S's 0.6 s capture. The fault record is back to 17 limit rows (`fault_count` still refuses a mismatch; 486's 19-row cache lines are still read, without those two rows). `placement_sweep --mix` 12.075 -> **MIXFIG s** a bay; the mass gate's margin 66.1 -> 123.7 kg. **The count (500 bays a type, 414's seeds, judged as 513 judges): COUNTFIG.** Sweeps and the count: `docs/field-placement-without-shrouds/README.md`. |
| Site | -57.6 kg a rover; reads no changed field. `tools/video/transport.py --check` passes (the rig's trailer 20,368.6 of 25,900 lb). |

### 2026-12-11, task 486 (`486-make-the-placement-scene-s`): the shrouds J and F and the Mech-Eye PRO S on the rover, the drive and battery re-sized, the AF302's width in service

**What.** The field program's adopted sun fix (task 441's shrouds, task 439's F1, turn 497) goes on the rover, and
the field scene's rover becomes the envelope's (C13). Fields added and changed (bases in `rover_envelope.json`;
the drive's derivation is `docs/rover-drive/envelope486.py`, `--check` passes):

| Field | Before | After | Basis |
|---|---|---|---|
| `shroud_joint_mass`, `shroud_far_mass`, `shroud_added_mass` | - | **38.8, 18.8, 57.6 kg** | ours (441 R4) |
| `shroud_close_time` | - | **0.45 s** | ours (441 R3): the skirts and tray close before P1's snapshot |
| `snapshot_camera` | Zivid 2+ M60, 1.0 kg, 0.30 s | **Mech-Eye PRO S**, 1.6 kg, `capture_time` 0.6 s, `light_rating` 80,000 lx | pub (Mech-Mind data sheet via 441) |
| `sensors_mass` | 3.642 kg | 4.242 kg | the sum over `sensors` |
| `drive_force_start` | 9,227 N | **9,520 N** | der (486, 362's method): the 2,946.3 kg laden rover up 15 % at 1.0 m/s^2; the old force gives 0.900 m/s^2 |
| `drive_mass`, `drive_power_peak`, `drive_power_continuous` | 193.5 kg, 21,710 W, 14,991 W | 197.6 kg, 22,401 W, 15,469 W | der (486); motor 11.0 / 15.9 N m of 18.5 / 27.75 |
| `battery_added_mass`, `battery_cells_parallel` | 237.4 kg, 16 | 251.5 kg, 17 | der (486): a shift needs 11.66 of 13.96 kWh usable |
| `tyre_section_width_max` | 0.180 m | **0.192 m** | pub: the AF302 at its maximum in service (379's W_SERVICE); its outer wall stands 1.0 mm a side beyond the 1.29 m body |
| `mass_counted` | 2,457.5 kg | **2,533.9 kg** | der: the sum, now with the shrouds; gate 2,600 kg, **margin 66.1 kg** |

Fourteen other drive and battery figures follow from the same sizing (`envelope486_output.txt` lists them all).

**Why.** Spec 486: J and F were adopted but no scene carried them; the scene's rover was 1.40 m wide on a 300 kN/m
tyre while the envelope's is 1.29 m on the AF302 (215 kN/m); the drive was sized before 434's eyes and the shrouds.

**Effect on each program.**

| Program | What changes |
|---|---|
| Rover cell | Reads no changed field in a layout, plan or score. **J and F come within 50 mm of the chosen line's tools, and pass through them**: with the two shrouds added to the rover's boxes as the field scene places them, the chosen version's plan (v67, `rover_cell_line_q_strap --margins`) has rivet_arm_0a's link 4 151.1 mm into J's floor (step 277, 246.1 s), rivet_arm_0b's 148.4 mm and nut_arm_1's M12 nutrunner 148.3 mm into J's far wall, the rivet tools 64.0 mm into F's boom; 113 of the 684 tightest rows are against J or F, on 7 arms (v62 and v65, chosen while this task ran, the same: 151.2 and 151.4 mm). The cell, as planned, cannot work on a rover that carries its shrouds: it needs the shrouds clear of the lane (folded or swung away while the cell works, not designed) or a re-plan; queued for the rover cell's manager. |
| Field placement | The scene carries J and F as bodies on the carriage (`field_placement/shrouds.h`), checks C16 for them against piles, the placed bay and the drive in `WithinLimits` (`c16_shroud_j`, `c16_shroud_f`), waits for the skirts (0.45 s) and the PRO S's 0.6 s capture in P1, reads the body's 1.29 m and runs on 215 kN/m. `placement_sweep --mix` 11.633 -> **12.075 s** a bay. The shrouds lower the carried rover's along mode at 300 kN/m from 2.917 to 2.712 Hz; the shapers' tables are still the unshrouded rover's (out of scope). **The count (500 bays a type, 414's seeds): 113 -> 982 faults per 1,000** on the same bays: J or F within 50 mm (15 still) of a pile, saddle B, the placed bay or the drive in 98 % of bays, though each clears by 5.7-7.7 mm at zero errors; judged without the shrouds' rows the same placements fault 18 per 1,000. The shrouds as task 441 drew them need re-drawing for the rover's errors before the count measures the joint. Sweeps and the count: `docs/field-placement-shrouds-on-rover/README.md`. |
| Site | +76.4 kg a rover; reads no changed field. The transport check (`tools/video/transport.py --check`) passes at the new mass. |

### 2026-12-10, task 464 (`464-make-neck-leading-the`): the 8-module bay gripped at hold_3/hold_7 from its plain end (hold_2/hold_6 from its neck)

**What.** The `bays` entry of 8 modules: `grips` [2, 6] -> **[3, 7]** (counted from the plain end, as
before; hold_2/hold_6 counted from the neck), `masts_midpoint_y` -0.572 -> **+0.572 m**, so its cradles
move from -2.860 / +1.716 to **-1.716 / +2.860 m** about the bay's centre and its CoG sits 0.572 m off the
masts' midpoint toward the plain-end cradle. `pile_top_max` stays **1.66 m**, re-derived for the new grips
(`docs/field-placement-neck-default/pile_top_max.py`): neck first, the cradles stand 1.876 / 6.452 m from the
end inserted, as run 174's did plain end first, so its cap holds (run 285's stage model gives both 1.84 m).
Its `what`, `findings` and the two fields' bases say so; `set` names this task.

**Why.** The owner's first rule (2026-12-09: the rover sets every bay it can) and the row built out from
the drive, each bay's neck toward it (416, decided turn 468). Task 418 found that the 8 at hold_2/hold_6
from its plain end cannot enter a row neck first (its body meets pile B heading toward; the placed
modules heading away); gripped at the same holds counted from its neck it places 100 of 100.

**Effect on each program.**

| Program | What changes |
|---|---|
| Rover cell | `rover_cell/bay_count/make_m8.py` keeps the 9-module bay's grips (stretches 3 and 7) in the twin: the rover stands where it does for the 9. The chosen version's twin `rover_cell_line_q_m8` (v60, chosen on main during this task) is made anew and **re-planned** (line P's old plan, re-gripped, passed the rivet arms' tools 23.5 mm from the hold_3 cradle): cycle **135.300 -> 135.897 s** a bay, 16.912 -> 16.987 s a module at 8, **16.337 -> 16.372 s a module over the mix**; fault count 51 over 153 modules, unchanged; its bound, card, physics and fault records rewritten, v60's `m8` sha256s updated under `rehashed`. The twins of the other versions registered (v34-v58, and the candidates' twins) keep hold_2/hold_6 with their plans and cards as registered (`make_m8.py --legacy`); `layout/envelope_bays_test.cc` and `m8_test.py` hold the chosen version's twin to the envelope. A new chosen version's twin grips hold_3/hold_7. |
| Field placement | The scene's default is neck first heading toward the placed bay, the 8 at these grips (`field_placement/bay_figures.h`): `placement_sweep --mix` 11.498 -> **11.633 s** a bay; `--joint plain` keeps the convention before this task with the 8 at hold_2/hold_6 (11.498 s, a second grip the cell does not make). Sweeps and the reference row: `docs/field-placement-neck-default/README.md`. |
| Site | Reads no changed field. |

### 2026-12-10, task 434 (`434-carry-the-rover-fleet-on`): four lashing eyes, the frame's masses and the rover everything counted

**What.** The rover gains the tie-down points run 429 (docs/rover-fleet-loading/README.md on branch
`org/429-find-how-a-fleet-of-rovers`, 043a6ef, R1) found it needs to be chained down by people on a trailer, and the
envelope now holds the rover's mass everything counted. Nine fields are added; `mass` stays 1,500 kg.

| Field | Value | Basis |
|---|---|---|
| `tie_down_count` | 4 | 49 CFR 393.110(b) asks at least 3 (pub); 393.130(c)'s one near each corner adopted (ours) |
| `tie_down_x`, `tie_down_y`, `tie_down_z` | +-0.645, +-1.80, 0.35 m | on the body's side face, inboard of each wheel (tyre's inner edge 1.936 m), 0.15 m up the side (run 429, ours) |
| `tie_down_protrusion` | 0 m | each eye's base in a 0.03 m pocket: folded, nothing stands beyond the 1.29 m body (ours) |
| `tie_down_working_load_limit` | 80,000 N | pub: RUD LRBS lashing-load ring, 8,000 daN LC (17,985 lb), against the chain's 6,600 lb WLL (49 CFR 393.108) |
| `tie_down_added_mass` | **12.5 kg** | 4 x (ring 0.77 kg, pub RUD + 200 x 150 x 10 mm doubler 2.355 kg, ours) |
| `frame_added_mass` | 310.0 kg | run 328's mast tops 60, cradle carriages 130, wheels 100 (ours) and reeving 20 (der, run 179): counted in the rover by runs 327-379 but held by no field |
| `mass_counted` | **2,457.5 kg** | der: `mass` + every addition (steering max, drive, sensors, suspension, battery, frame, eyes); the test holds it equal to the sum and at most 2,600 kg |

The rover, everything counted: **2,445.0 -> 2,457.5 kg empty** (task 379 printed 2,445.1 with its drive unrounded),
**2,855.4 -> 2,867.8 kg laden**; gate 2,600 kg without the bay, margin 142.5 kg. Before this task
`tools/video/transport.py` summed only the envelope's additions (2,135.0 kg) and missed the frame's 310 kg;
it now reads `mass_counted`.

**Why.** The fleet travels as run 429's way W2, adopted by the manager (C15): two rovers in single file on each of 5
pickup-drawn full-tilt goosenecks, each rover chained at four corners by a person standing on the ground. Today's
body has nothing to chain to. `tools/video/transport.py --check` and `docs/transport/transport_test` now fail a rig
whose eye a person cannot reach (more than 0.70 m in or 1.60 m up, run 429's rule, ours), or whose eye is rated under
the chain.

**Gains and losses.**

| Program | Gains | Loses | Moves |
|---|---|---|---|
| Rover cell (Program 1) | Nothing. | Nothing in the lane: the eyes fold inside the body's width and sit 0.35 m up its sides, below its 0.70 m top, so they clear the cell's arms and C16 wherever the body does; a later drawn chassis must keep the pockets. | No layout, plan, check or score reads a new field. |
| Field placement (Program 3) | The rover can be chained down by people for the move between sites. | +12.5 kg a rover: run 379's drive was sized to start the laden rover up 15 % at exactly 1.0 m/s^2 (9,227 N at 2,855.4 kg); at 2,867.8 kg the same force starts it at 0.986 m/s^2 (40 N short of 1.0). The gate keeps 142.5 kg. | Nothing on `main`: the scene reads none of these fields; the drive is not re-sized here. |
| Site (Program 5) | **5 trucks to move a fleet of 10** that a crew can load without a crane or ramp: 2 people, about 33 minutes a rig (ours), 7 vehicles with the platforms' 2 rollbacks. | 5 pickups and trailers where the README said 2 flatbeds (whose two-abreast load left 0.8 mm and could not be tied down). | `site/` reads no changed field; its trucks and move costs are Program 5's. |

### 2026-12-09, task 379 (`379-check-that-a-real-16-inch`): a real 16 in implement tyre, the damping that keeps 2 m/s on it and the drive for its radius

**What.** The rover's tyre is now one a maker rates for the job: the **Trelleborg 180/90-16 AF302 at 2.2 bar**
(pub: Trelleborg Agricultural Technical Manual pp. 180-181, via run 377), in place of the 6.50-10 at soil inflation,
which no maker rates at that pressure. Task 379's ride model (`docs/rover-field-speed/pothole379.py` and
`README379.md` on branch `org/379-check-that-a-real-16-inch`: run 370's model from git, unchanged, run with this
wheel's radius, section and unsprung mass) and `docs/rover-drive/envelope379.py` (`--check`; output in
`envelope379_output.txt`) print and check every figure. Five fields are added; `mass` stays 1,500 kg.

| Field | Before | After | Basis |
|---|---|---|---|
| `tyre_vertical_stiffness` | 150,000 N/m | **215,000 N/m** (235,000 checked) | der (377: 146-215 kN/m at 2.2 bar) |
| `tyre_deflection_ratio` | 0.28 | 0.203 | der: 32.6 mm laden of the 160.8 mm section height |
| `tyre_outside_diameter`, `_rolling_radius` (new) | - | 0.728 m, 0.349 m | pub / der (377); was 0.28 m (ours) |
| `tyre_inflation_pressure`, `_rated_load_driving` (new) | - | 2.2 bar (Pa), **765 kg** | pub: driving rating at 10 km/h, against 732 kg on the downhill wheel on 15 % |
| `suspension_damping_ratio` | 0.2 | **0.25** | der (379 R2): the lightest change that holds, 0 kg (the block's orifices); 0.2 overruns by 0.2 / 1.4 mm at 215 / 235 kN/m |
| `suspension_travel`, `suspension_stroke_half` (new) | 0.0971 m of 0.100 | **0.0994 m** of 0.100 | der: 85.2 dynamic + 14.2 lean at 235 kN/m (98.2 at 215) |
| `suspension_least_travel` | 0.093 m | 0.0978 m | der: 1.25 Hz, 0.3 at 235 kN/m |
| `suspension_locked_stiffness_min` / `_max` | 148,000 / 148,000 N/m | 210,000 / 229,000 N/m | der: oil column 9.0 MN/m in series with 215 / 235 kN/m |
| `drive_*` | start 9,140 N, 640 N m, 167.2 kg, 21,507 / 14,851 W | **9,227 N, 805 N m, 193.5 kg, 21,710 / 14,991 W** | der: run 360's drive re-converged at r 0.349 m (gear 25.5 -> 32.1 kg a wheel), 2,855.4 kg laden |
| `battery_energy_cycle`, `_shift`, `_shift_need` | 2.142, 56.629, 12.194 kWh | 2.162, 57.155, 12.750 kWh | der: the same 21s16p battery holds (margin 0.39 kWh) |

The rover, everything counted: **2,418.7 -> 2,445.1 kg empty, 2,829.0 -> 2,855.4 kg laden** (+26.3 kg, the heavier
wheel gear; the start up 15 % now holds exactly). On the design profile (365) at 2.0 m/s, both bays: least wheel load
0.78 / 0.68 kN, peak tyre load 1,201 / 1,218 kg against 1,288 kg (ISO 7867-2's 0 km/h bound, by analogy), tube
129.3 / 130.7 of 174 MPa (215 / 235 kN/m). Section 175 mm new (inside the 1.29 m body by 7.5 mm a side), 192 mm at
its maximum in service (1.0 mm a side beyond it). The 728 mm wheel stands 64 mm beyond each end of the 5.20 m body
and its top 0.795 m up at full compression (arches over the 0.70 m body); steering_lock and turning_radius unchanged
(swept 1.661 m at full lock, was 1.585).

**Why.** The fleet of 10 holds only at 2 m/s, and run 377 found no tyre <= 180 mm that a maker rates as a driving
wheel at 150 kN/m. The AF302 is rated, and with 0.25 damping it keeps 2.0 m/s for 0 kg instead of the fallback's
300 mm stroke (+12.4 kg a rover).

**Gains and losses.**

| Program | Gains | Loses | Moves |
|---|---|---|---|
| Rover cell (Program 1) | A tyre a maker rates for the laden rover. | +26.3 kg a rover (2,445.1 kg empty; the envelope's summed added masses 2,135.0 kg, `transport.json` re-made). | Nothing: no layout, plan or score reads a changed field; `mass` is unchanged. |
| Field placement (Program 3) | 2.0 m/s holds on a rated tyre. | Travel margin 0.6 mm at the stiff check (1.8 at the design). | Nothing on `main`: the scene's tyre is its own (`kTyreStiffness` 300 kN/m); it should take **215 kN/m** (locked corner 210 kN/m), a later task. On it (`--tyre-k 215`): **13.631 s** (9: 13.751, 8: 13.511; 6.826 without the entry), both types placed; 13.641 s at 150. |
| Site (Program 5) | The fleet of 10 at 2.0 m/s holds. | 24,451 kg empty for 10 (+263 kg). | Still 2 drive-on trucks (payload and footprint; tyre to tyre 22 mm between rovers in file). `site/` reads no changed field. |

### 2026-12-09, task 374 (`374-put-the-soft-tyre`): the soft-tyre suspension that keeps 2 m/s over potholes, the design soils and the published charge voltage

**What.** Thirteen values change and seven fields are added, from three runs field placement decided on
(C15, journal 2026-12-08 and 2026-12-09): run 370 (docs/rover-field-speed/README370.md on branch
`org/370-rover-pothole-speed`, `658d05e`; its tables are the basis, no ride is simulated here), run 367
(docs/rover-drive/soil367.md on `org/367-find-whether-the-laden`, `c2203e0`) and run 365 (`org/365-aisle-roughness`,
`7e751fd`). A new top-level text, `soils_about`, gives the ground and the tyre; `suspension_about`, `battery_about`
and `set` say the same. `mass` stays 1,500 kg. Every figure is printed and checked by
`docs/rover-drive/envelope374.py` (`--check`; output in `envelope374_output.txt`), which also checks task 362's
`drive_*` and `battery_*` fields through `envelope362.py` (its cell full charge is now 2.7 V).

| Field | Before | After | Basis |
|---|---|---|---|
| `suspension_frequency`, `_damping_ratio` | 2.0 Hz, 0.3 | **1.25 Hz, 0.2** | der (370, verdict `abc0.33`): holds 2.0 m/s on 365's class D upper + 100 mm one-track pothole, both bays, rigid wheel; wheel min 0.75 kN, tube 109.0 / 174 MPa |
| `suspension_rebound_ratio` (new) | - | **0.333** (1 : 3) | der (370): rebound-soft, mean coefficient kept; a check valve and second orifice a corner |
| `suspension_travel` | 0.032 m | **0.0971 m** | der (370 r1 + r3): 82.2 mm dynamic + 14.9 mm lean on the 5 % cross slope, of the 100 mm half-stroke |
| `suspension_least_*` | 2.5 Hz, 0.4, 25 mm | 1.25 Hz, 0.3, 93 mm | der (370 r1 re-read): stiffest point of its grid that holds with the lean; 1.5 Hz lifts a wheel |
| `suspension_added_mass` | 109.1 kg | 109.5 kg | ours (370): +4 x 0.1 kg valving; the spring stays in the 0.75 l accumulator |
| `suspension_locked_stiffness_min` / `_max` | 148,000 / 474,000 N/m | 148,000 / 148,000 N/m | der (352's oil column 9.0 MN/m in series with the one working tyre, 150 kN/m) |
| `tyre_vertical_stiffness`, `tyre_deflection_ratio` (new) | - | 150,000 N/m, 0.28, on all ground | pub (run 128's soil point); decided (370, 367) |
| `soil_cone_index_min` / `_max` (new) | - | 0.5 / 1.5 MPa (in Pa) | der / pub (367): design soils; below 0.5 MPa no work (a weather rule) |
| `soil_cone_index_gentle_start`, `accel_start_soft_ground` (new) | - | 0.7 MPa, 0.3 m/s² | der (367): below 0.7 MPa the laden rover starts at ≤ 0.3 m/s² (1.21x traction at 0.5 MPa) |
| `battery_string_voltage_max` | 58.8 V | **56.7 V** | der: 21 x 2.7 V, Toshiba SCiB's published maximum (pub, 365; 360's 2.8 V was ours); contacts' margin to 60 V 1.2 -> 3.3 V |

Energy, contact current and battery mass do not rest on the full-charge voltage and do not move (SCiB's capacity
and usable range are published at its own 2.7 V; the currents use 2.4 / 2.2 V a cell, ours). The rover,
everything counted: **2,418.3 -> 2,418.7 kg empty, 2,828.6 -> 2,829.0 kg laden** (+0.4 kg). The drive sized at
2,828.6 kg is not re-sized: the start up 15 % needs +1.3 N (0.014 %) at the new mass; re-converged it would be
9,142 N and 21,510 W (printed by `envelope374.py`, not applied).

**Why.** On run 365's published ground (ISO 8608 class D + one 100 mm one-track pothole) the envelope's 2.0 Hz
suspension on rated tyres lifts a wheel from 1.0 m/s, and the fleet of 10 holds only at 2 m/s. Run 370 found the
soil tyre on all ground with a 1.25 Hz, 1 : 3 strut holds 2.0 m/s for +0.4 kg without per-corner levelling. Run
367 set the soils the aisles are built on; run 365 found the cell's published charge limit below 360's.

**Gains and losses.**

| Program | Gains | Loses | Moves |
|---|---|---|---|
| Rover cell (Program 1) | The floor contacts carry at most 56.7 V (margin 3.3 V to their 60 V listing, was 1.2). | +0.4 kg a rover. The tyre runs at 150 kN/m on the cell's floor too. | Nothing: no layout, plan, score or check reads a changed field. |
| Field placement (Program 3) | 2.0 m/s between places holds on published ground with 100 mm potholes. | The scene's default tyre (300 kN/m, `kTyreStiffness`) is now off the envelope's 150; changing it is a later task (`field_placement/` not edited here). | Nothing on `main`: `placement_sweep --mix` 12.329 s a bay at the default tyre. On the working tyre (`--tyre-k 150`): **13.641 s** (9: 13.627, 8: 13.656; 6.211 without the entry), both types placed. |
| Site (Program 5) | The fleet of 10 at 2 m/s holds on published ground with 100 mm potholes (it held on 50 mm steps only). | Work stops on ground below 0.5 MPa (a weather rule the site model does not yet count). | Nothing: `site/` reads `speed_travel`, `accel_travel`, `turning_radius`, `length`, `width`, none changed. The fleet of 10 is 24,187 kg empty (+4 kg), still 2 drive-on trucks (`docs/transport/transport.json` re-made). |

### 2026-12-09, task 362 (`362-put-the-2-m-s-drive-and-the`): the drive at 2 m/s and the battery charged at the cell

**What.** Ten drive values change, and fifteen fields are added (`drive_power_continuous` after
`drive_added_power_peak`, fourteen `battery_*` after `suspension_level_power_peak`), all from run 360
(docs/rover-drive/drive360.md on branch `org/360-drive-power`, `7e5233b`); field placement decided to
keep 2.0 m/s with this drive and run 360's option B, charging at the cell on every visit (C15). A new
top-level text, `battery_about`, gives the battery's form; `set` says the same. `mass` stays 1,500 kg.
The drive's new 167.2 kg is the whole drive: it replaces 327's 120 kg and the +25 kg "motors for 2 m/s"
runs 328 and 352 added (ours); the battery's 237.4 kg replaces the 152 kg run 352 counted (328: 100).
Each figure is printed and checked by `docs/rover-drive/envelope362.py` (`--check`; output in
`envelope362_output.txt`), which runs 360's and 352's scripts from their commits.

| Field | Before | After | Basis |
|---|---|---|---|
| `drive_power_peak` | 9,276 W (at 1.0 m/s) | **21,507 W** | der (360): start up 15 % laden at 1 m/s² to 2.0 m/s, 9,140 N x 2.0 / 0.85 |
| `drive_power_continuous` | - | **14,851 W** | der (360): climb 15 % laden at 2.0 m/s, 6,312 N; 3.32 kW a wheel against the PMS 120's S1 5.8 kW (pub) |
| `drive_added_power_peak` | 6,335 W | 15,624 W | der: less run 140's 2,500 N at 2.0 m/s (5,882 W; 327 took both at 1.0) |
| `drive_mass`, `drive_added_mass_max` | 120 kg | **167.2 kg** | der/pub/ours (360): 4 x (gear 25.5 + Heinzmann PMS 120 12.3 + inverter 4.0) |
| `drive_added_mass_min` | 82 kg | 121.5 kg | ours (327's rule): 167.2 x (1 - 2,500 / 9,140) |
| `drive_force_hold`, `_start` | 3,551, 7,884 N | 4,116, 9,140 N | der (327's method at 360's laden 2,828.6 kg; 327: 2,440 kg) |
| `drive_driven_wheel_load` | 23,672 N | 27,442 N | der: as above |
| `drive_traction_ratio_start` | 0.333 | 0.333 | der: every term scales with mass; Brixius firm 0.652 (1.96x; was 2.0x), medium 1.25x (was 1.4x), soft cannot start (as before) |
| `drive_wheel_torque_peak` | 552 N m | 640 N m | der (360): the wheel gear is sized at it |
| `battery_added_mass` | - | **237.4 kg** | pub/ours (360): 336 Toshiba SCiB 20 Ah LTO cells (14 modules' worth, 14 kg / 24 cells) x 1.15 pack + 2 contact collectors x 6 kg |
| `battery_cells_series` / `_parallel` | - | 21 / 16 | der (this task, R2): see the contacts' voltage below |
| `battery_energy_nominal` / `_usable` | - | 15.456 / 13.138 kWh | pub (SCiB: 85 % usable) |
| `battery_charge_power`, `_charge_time` | - | 46.4 kW, 137.4 s | der (360): 3 C, in the 147.4 s visit less 10 s (ours) |
| `battery_energy_cycle`, `_shift` | - | 2.142, 56.6 kWh | der (360): at the 2 m/s reach on the design grade mix (ours), 10 h shift (ours) |
| `battery_shift_need` | - | 12.194 kWh | der (360): 27 cycles' shortfall + a cycle, of 13.138 usable (margin 0.94 kWh) |
| `battery_string_voltage_max` / `_nominal` | - | **58.8** / 48.3 V | der: 21 x 2.8 V (360's, ours) / 21 x 2.3 V (pub) |
| `battery_contact_current_max` / `_rated` | - | 1,004 / 1,200 A | der (46.4 kW at 21 x 2.2 V, ours) / pub (Enduro+, 2 x 600 A) |

Energies are in J in the file (SI, as `about` says); kWh here.

**The contacts' voltage (R2).** Run 360's string, 24 cells (two 12-cell modules), charges at 67.2 V,
over the Enduro+ contacts' UL 583 listing at 60 V DC. A 21-cell string of the same 336 cells (21 x 16)
charges at 58.8 V (margin 1.2 V), keeps the energy, the 3 C charge, the shift balance (12.19 of 13.14 kWh)
and the mass (237.4 kg), takes 920 A on average and 1,004 A at the lowest charge (2 x 600 A sets, margin
196 A), and sits in the 48 V class of the drive's motors (44 V at the shift's lowest charge, where a
40.4:1 gear instead of 44:1 keeps 2.0 m/s, motor 16.7 of 27.75 N m peak). It is chosen. A 12-cell string
(one module) needs 1,756 A and is below the motors' class. 21 is not a multiple of the module's 12: the
pack is built of cells (ours), at the module's mass a cell; the 2.8 V a cell is 360's (ours).

**The heavier rover against what was sized lighter (R3).** Run 352's suspension script re-run at the
rover's 2,418.3 kg (was 2,258.7) with 360's drive at the wheel (unsprung 67.8 kg a corner, was 60.0; the
inverter on the body, ours); the spring is sized on the sprung load, so the frequencies hold:

| Check | Before | After | Limit | Margin after |
|---|---|---|---|---|
| Suspension design point (2.0 Hz, 0.3): tube stress, 50 mm steps to 2.0 m/s | 152.6 MPa | 152.9 MPa | 174 MPa | +21.1 |
| Least point (2.5 Hz, 0.4): tube stress | 172.4 MPa | 172.0 MPa | 174 MPa | +2.0 |
| Travel, design / least | 31.5 / 24.9 mm | 31.3 / 24.5 mm | fields 32 / 25 mm | 0.7 / 0.5 mm |
| Spring a corner, design / least | 95.9 / 149.8 kN/m | 101.0 / 157.8 kN/m | | |
| Static pressure (40 mm plunger), gas volume at it | 47.4 bar, 0.109 l | 49.9 bar, 0.109 l | 210 bar (SBO210) | |
| 352's least re-chosen over its grid | 2.5 Hz, 0.4, 25 mm | 2.5 Hz, 0.4, 25 mm | | |
| 327's start on 15 %: force / traction | 7,884 N / 0.333 | 9,140 N / 0.333 | drive 9,140 N / firm 0.652 | 0 N / 1.96x |

No part fails: the suspension's fields and its 109.1 kg stay as they are (a heavier body on the same
frequency rides the steps as before); the drive is sized at the heavier mass by construction.

**Why.** At 2.0 m/s, 327's 9,276 W holds 2.0 m/s laden only to 5 % (1.30 m/s up 15 %), and then 10 rovers
no longer serve the 2 m/s reach of 1,192 m (11 needed, run 360); and the envelope carried no battery.
Task 359 reads `drive_power_peak` as the entry's power limit, so it must be right first.

**Gains and losses.**

| Program | Gains | Loses | Moves |
|---|---|---|---|
| Rover cell (Program 1) | A rover that keeps 2.0 m/s on the field's grades without a battery swap or a shift-long pack. | **The cell must now provide**, at each rover stop: floor contacts under the rover (Enduro+ class, 2 x 600 A, ≤ 60 V), about 46 kW for 137.4 s of each 147.4 s visit, two ~50 kW chargers (two rovers overlap at the cell) and that power on site, which nothing counts yet (no layout, mass in transit or power figure). The rover is +284.6 kg on the envelope's sum (+47.2 drive, +237.4 battery); 2,418.3 kg everything counted (+107.6 on 352's 2,310.7). | Nothing: the cell's layouts carry their own rover figures and read no changed field; no layout, plan, score or check report changes. |
| Field placement (Program 3) | The entry's power limit for task 359 is now the 2.0 m/s figure (21,507 W) with its basis; the fleet of 10 serves the 2 m/s reach on the design grades. | Nothing landed: no placement code reads a `drive_*` or `battery_*` field (the scene's drive is `kDriveForce` 2,500 N). | Nothing: `placement_sweep --mix` prints the same before and after (12.329 s a bay, 6.053 s without the entry); the ten standard sweeps read the same scene inputs, so none moves. |
| Site (Program 5) | The 2.0 m/s the site model assumes is now backed by the drive on the design grades. | Nothing. | Nothing: `site/site_inputs.py` reads `speed_travel`, `accel_travel`, `turning_radius`, `length`, `width`, none changed; `site/site_run.py` prints the same before and after (3,819 modules a day, 2.368 MW a day). The 24,183 kg fleet of 10 (360) still goes on 2 drive-on trucks. |

Generated records remade (R5): `tools/video/transport.py` now counts `battery_added_mass` with the
other additions, so `docs/transport/transport.json` (`tools/video/transport.sh`) and README.md's
transport section (`tools/evolution/pages.py write`): the rover there is 1,823.7 -> 2,108.3 kg (the
envelope's sum; it leaves out the scene's masts, carriages and wheels and the reeving, 310 kg), 9 a truck
by payload instead of 11, still **2 trucks** for 10 (6 a truck by width), the system 3. The pictures do
not change. `docs/rover-drive/drive327.py` now reports the drive fields as differing (it sizes at 327's
2,440 kg); `envelope362.py` is the check.

The repair queued: none fails. Open: the 1.2 V voltage margin and the 2.8 V a cell rest on 360's charge
voltage (ours) and want the cell maker's and the contact maker's check; the 21-cell pack is ours.

### 2026-12-09, task 355 (`355-put-the-rover-s-suspension`): the suspension for 2 m/s and the 1.29 m body

**What.** Two values change and fourteen fields are added after `sensors_power`, all from run 352
(docs/rover-field-speed/ on branch `org/352-find-whether-the-laden`, `bae361f`); field
placement decided to adopt the suspension and the body (C15). `mass` stays 1,500 kg; the
suspension's mass is its own field, as the steering's and the drive's are. A new top-level text,
`suspension_about`, gives the suspension's form with its parts; `form` and `set` say the same.

| Field | Before | After | Basis |
|---|---|---|---|
| `speed_travel` | 1.0 m/s | **2.0 m/s** | der (352): laden, either bay, 50 mm steps (ours), 300 kN/m tyres (pub, 128), suspension unlocked at its design point; tube 153 of 174 MPa binds next. 099's 1.0 rested on a 100 kN/m tyre (ours) |
| `width` | 1.40 m | **1.29 m** | der (352, R3): track 1.10 m kept; only a 55 mm strip a side outboard of the tyres goes; 2 drive-on trucks for 10 instead of 4 (328) |
| `speed_travel_locked` | - | 0.25 m/s | der (352): unsprung, 50 mm steps, 300 kN/m; a wheel lifts next. 1.75 m/s at 150 kN/m, < 0.25 at 500 |
| `tyre_section_width_max` | - | 0.180 m | der (352): 5 mm a side inside the 1.29 m body; Camso 6.50-10 10PR 179 mm (pub) fits, BKT 193 mm (pub) does not; kingpin bearing ≤ 190 mm across (ours) |
| `suspension_frequency`, `_damping_ratio`, `_travel` | - | 2.0 Hz, 0.3, 0.032 m | der (352): the design point; every 1.0-2.5 Hz with 0.15-0.4 passes |
| `suspension_least_frequency`, `_least_damping_ratio`, `_least_travel` | - | 2.5 Hz, 0.4, 0.025 m | der (352): the least that passes, tube 172 of 174 MPa |
| `suspension_added_mass` | - | 109.1 kg | pub + ours (352's bill): HYDAC SBO210-0.75, HydraForce SV08-20, ARGO-HYTOS blocks, HANSA-FLEX 0.8 kW pack (pub); plunger, guide, oil, hoses (ours) |
| `suspension_lock_time` | - | 0.046 s | pub (HydraForce SV08-20 class, N.C. poppet); shut before the clock starts: 0 s in `placed_s` |
| `suspension_locked_stiffness_min` / `_max` | - | 148 / 474 kN/m | der (352): oil column 9.0 MN/m in series with tyre 150 / 500 kN/m (290 at 300) |
| `suspension_power_driving` | - | 80 W | ours (352): lock-valve coils held open while driving; fail-safe locked |
| `suspension_level_power_peak` | - | 800 W | pub (352): the level-control pack, about 5 s a bay (ours) |

Text only: `drive_power_peak`'s "what" now says it is at 1.0 m/s, the speed task 327 sized it at;
at 2.0 m/s the same start would take 7,884 x 2.0 / 0.85 = 18,552 W, not re-derived here (open).
`rover_envelope_test.cc` checks that relation at the sizing speed (a constant), and the new and
changed fields in `HandsOutTheSuspensionAndTheNarrowBody`.

**Why.** Run 352 found 099's 1.0 m/s does not hold on the published tyres (0.25 m/s unsprung) and
that the passive suspension gives 2.0 m/s, the speed the owner's reference fleet of 10 needs; and
that a 1.29 m body holds what the 1.40 m one held, moving 10 rovers drive-on on 2 trucks, not 4.

**Gains and losses.**

| Program | Gains | Loses | Moves |
|---|---|---|---|
| Rover cell (Program 1) | The rover is narrower: the lane's least width, width + 2 x (0.10 + 0.0125 + 0.015), falls from 1.655 to 1.545 m (-0.110 m; the chosen v52's heading-checked lane, 1.816 m at its low end, could fall the same). Not taken here. | +109.1 kg a rover (+1,091 kg over the fleet of 10), +80 W while driving, +0.8 kW for seconds a bay at the level control. | Nothing: the cell's layouts carry their own rover figures (`rover/figures/width_m` 1.40, from the envelope of 145) and read no changed field; no layout, plan, score or check report changes. |
| Field placement (Program 3) | 2.0 m/s between places in the field, on the record with its basis; the entry's speed and the scene's body are now named as placement questions. | Nothing landed. The entry is driven locked; its speed stays 1.0 m/s, now a named constant (`kEntryDriveSpeed`), and the scene's body stays 1.40 m wide (`kSceneBodyWidth`), both in `field_placement/rover_machine.cc`: read live, the 1.29 m body's lower roll and yaw inertia gives 12.373 s over the mix (bay of 8 12.074 -> 12.162 s). | Nothing: `placement_sweep --mix` prints the same output before and after (12.329 s a bay, 6.053 s without the entry; least C16 74.0 mm, piles, bay of 8). The ten standard sweeps read the same scene inputs, so none moves; least C16 58.8 mm before and after (main's record). |
| Site (Program 5) | Reference case (fleet 10, uptime 0.85): **3,570 -> 3,819 modules a day** (+7.0 %), 2.213 -> 2.368 MW a day, the site 54.5 -> 50.9 days, 1 GW 451.8 -> 422.3 days, working systems for 1 GW in 90 days 6 -> 5; the cell never moves (11 moves -> 0). | Rovers drive 26.8 -> 41.7 % of their time (longest laden drive 441 -> 1,348 m) and the fleet limits it (was the cell's moves). The width alone moves nothing (3,570). | `site/site_run.py` reads both fields; `//site:site_test` and `//kpi:site_test` pass. `site/README.md`'s inputs row and a note updated; its printout and `half_built.svg` stay at 1.0 m/s for the site program to remake. |

Generated records remade because `width` moved them (R5): `docs/transport/transport.json`,
`fleet.png`, `system.png` (`tools/video/transport.sh`) and README.md's transport section
(`tools/evolution/pages.py write`): the fleet of 10 goes on **2 trucks, not 4**, the system on 3,
not 5; the rover there is 1,823.7 kg, since `tools/video/transport.py` now counts
`suspension_added_mass` with the other additions; the tightest margin is the flatbed's width,
0.8 mm (2.5900 of 2.5908 m). Its "today" way in `docs/transport/vehicles.json` takes rovers as
many abreast as the deck holds, 10 mm apart, as run 328's proposed way did.

The repair queued: none fails. Open for others: field placement may move the entry's speed
(`placement_sweep --mix` with the entry at 2.0 m/s gives 11.872 s, at 0.25 m/s 23.112 s; one draw,
task 355's report) and the scene's body width; the drive's power at 2.0 m/s; the cell may narrow
its lane; `docs/rover-drive/drive327.py`, which reads `speed_travel`, now sizes its power at 2.0 m/s.

### 2026-12-09, task 327 (`327-put-the-rover-s-drive-for`): the drive for a 15 % grade laden and the placement sensors

**What.** Thirteen fields added after `mast_accel`, and `sensors` (read by
`RoverEnvelope::sensors()`, `sensor(name)`, `sensor_value(name, "mass" | "power")`). Sizing
(`docs/rover-drive/drive327.py`, output beside it): the laden rover 2,440 kg = the scene's
2,200.3 kg (1,500 + mast tops 60 + carriages 130 + wheels 100 + the 9-module bay 410.3) + steering
91 + reeved masts 20 + this drive 120 + sensors 3.6, rounded up; 15 % = 8.53°.

| Field | Value | Basis |
|---|---|---|
| `drive_force_hold` | 3,551 N | der: 2,440 x 9.81 x sin 8.53° (the scene's `DriveGradeForce` 3,013 N, 3,202 with the carriages) |
| `drive_force_start` | 7,884 N | der: hold + rolling 1,894 + 2,440 kg x `accel_travel` 1.0 m/s² (3.15 x run 140's 2,500 N) |
| `drive_rolling_resistance` | 0.08 | pub: Wong, car-size tyres on medium-hard soil; Brixius 0.078 at cone index 1.5 MPa |
| `drive_driven_wheel_load` | 23,672 N | der: all four wheels driven, 2,440 x 9.81 x cos 8.53° |
| `drive_traction_ratio_start` | 0.333 | der: 7,884 / 23,672 (hold 0.150); Brixius at 20 % slip gives 0.67 firm, 0.52 medium (needs 0.375), 0.32 soft (needs 0.48: fails) |
| `drive_wheel_torque_peak` | 552 N m | der: 7,884 x 0.28 m / 4; 34 rpm at 1.0 m/s |
| `drive_mass` | 120 kg | ours from makers' data: a planetary wheel drive with a motor at each wheel (Bonfiglioli 600WE class, stall to 900 N m; mass by Neugart NGV110's ~16 kg at 416 N m, scaled, + 8 kg motor) |
| `drive_added_mass_min` / `_max` | 82 / 120 kg | ours: run 140 named no drive; a 2.5 kN one scaled by force, or none, inside its 1,500 kg |
| `drive_power_peak` | 9,276 W | der: 7,884 N x 1.0 m/s / 0.85 (climbing steadily 6,405 W) |
| `drive_added_power_peak` | 6,335 W | der: less run 140's 2,500 N x 1.0 m/s / 0.85 = 2,941 W |
| `sensors_mass` / `sensors_power` | 3.642 kg / 71.29 W | pub: the sums over `sensors` (mounts not designed, not counted) |

| Sensor | Part | Count | Where | Read in | Mass, power a unit |
|---|---|---|---|---|---|
| `grip_imu` | ADIS16495 class IMU | 1 | a cradle's jaw | the entry's sway damping (236) and the hand-over's ≤ 2 mm bound | 0.042 kg, 0.29 W |
| `profilers` | Gocator 2350 at the joint (or LJ-X8400), Gocator 2380 at the far saddle | 2 | each end of the carried bay | P3-P8, 200 Hz | 1.3 kg, 13 W |
| `snapshot_camera` | Zivid 2+ M60 | 1 | on the rover, facing the joint | P1, one 0.30 s snapshot | 1.0 kg, 45 W |

No existing field changes name or value; `set` records this change (as each change's has).

**Why.** Field placement's figure (12.370 s a bay over the mix) rests on hardware the envelope did
not carry: a drive that holds and climbs the design case's 15 % grade laden (the scene holds it
beyond its 2,500 N cap, task 254) and the sensors the controller reads (runs 210, 219, 236). The
rover cell's measure is total mass in transit since 2026-12-08, so what they add to the rover now
matters to it too.

**Gains and losses.**

| Program | Gains | Loses | Moves |
|---|---|---|---|
| Rover cell (Program 1) | The rover it builds on is stated whole: +85.6-123.6 kg (drive 82-120 + sensors 3.6) and +6.41 kW peak (drive 6.34 + sensors 0.07) over run 140's 1,500 kg, for its mass study. | The rover is heavier than the 1,500 kg its mass figure counts: up to 123.6 kg a rover, 1,236 kg over the reference fleet of 10, when the mass study takes it in. | Nothing reads the new fields: no layout, plan, score or check report changes. `mass` stays 1,500 kg. |
| Field placement (Program 3) | Its drive and sensors are on the shared record with their bases; the grade's force is a stated requirement (7,884 N to start, traction 0.333), not a scene allowance. | Nothing landed: on soft ground (cone index 0.3 MPa) the published traction model says the rover cannot climb 15 % laden at all; the firm-ground figure is ours. | Nothing: no placement code reads the new fields. `placement_sweep --mix` 12.370 s before and after (task 327's report); the ten standard sweeps read the same scene inputs, so none moves. |

The repair queued: none (nothing fails). Field placement may test whether a stronger drive is a time
lever (task 327's R5 measured it on flat ground, not landed); the rover cell may count the drive and
sensors in `mass` when its mass study re-reads the envelope.

### 2026-12-06, task 217 (`217-the-fast-masts-as-the`): the masts' speed and acceleration set

**What.** `mast_speed` 0.40 m/s and `mast_accel` 2 m/s² (were `null` since 194): run 179's
SERAPID LinkLift LL30 reeved 2:1 in the 4-stage guide (makers' data and derived, ~+10 kg a mast,
~3.3 kW both; `mass` keeps its 1,500 kg, which is ours), simulated by run 184. No other field
changes. `RoverEnvelope::value("mast_speed")` now returns the number; `rover_envelope_test` checks it.

**Why.** Field placement makes these masts its default (`field_placement/rover_machine.h`
`kMastSpeed`, `kMastAccel`, checked equal to the envelope by `field_placement_test`): with P7's
turn braking at 1.0 m/s² and aiming 3 mm below the sensed seat, every limit held over ten
100-draw sweeps (both bays, 150-500 kN/m; task 217's report).

**Gains and losses.**

| Program | Gains | Loses | Moves |
|---|---|---|---|
| Rover cell (Program 1) | Nothing. | Nothing. | Nothing reads `mast_speed` or `mast_accel`: its layouts carry their own `lift_speed_m_s` (0.1 m/s, ours) and its paths have no lift (`layout/layout_rover.cc`). No layout, plan, score or check report changes. The cell hands the bay over at the masts' hold pose; the speed of the masts does not enter it. |
| Field placement (Program 3) | The measure: 12.156 -> 11.473 s a bay placed over the mix (9 modules 12.567 -> 11.792 s, 8 modules 11.746 -> 11.155 s, with the entry; 300 kN/m, `placement_sweep --mix`). P7 and P9 shorter at every stiffness. | The masts' margin: the heavy cradle's force in P7.1 binds above 1.0 m/s² braking. | `placement_sweep --mix`, `field_placement/records/mix_sweep.txt` and the KPIs `placed_s`/`placed_ok`; run 158's masts stay behind `--slow-masts`. |

The repair queued: none (nothing fails).

### 2026-12-05, run 194 (`194-the-8-module-bay-at-hold-2`): the 8-module bay at hold_2/hold_6 beside the 9-module bay, and the entry's figures

**What.** `interfaces/rover_envelope.json` gains `bays`, the bays the rover carries, asked for by
module count (`RoverEnvelope::bay(modules)`, `bay_value(modules, name)`, `cradle_y_near/far(modules)`):
the **9-module bay** (10.616 m, 410.3 kg, CoG 5.308 m from the plain end) gripped at
`hold_3`/`hold_7`, cradles -2.288 / +2.288 m from its centre, and the **8-module bay** (9.472 m,
365.3 kg, CoG 4.736 m) gripped at `hold_2`/`hold_6`, cradles -2.860 / +1.716 m, its centre 0.572 m
off the masts' midpoint. Both are design cases of the mix, basis "the owner, 2026-12-04", each with
the programs' findings, length, mass, CoG, `masts_midpoint_y` (0 / -0.572 m) and its pile-top range
(1.21-1.47 m at 9, run 169 option B; 1.21-1.66 m at 8, run 174). The masts' spacing (4.576 m) is
the rover's and stays only in `mast_y_min`/`mast_y_max`; a bay says where along it they grip. The
127.0 x 4.78 tube (Atlas HSS, run 176) is named as an open choice, not made; every figure is on
124 x 3.0. Nine fields added: `steering_rate` 1.5708 rad/s (90 °/s, runs 161/162; 180 °/s
buildable, rejected), `steering_added_mass_min/max` 72 / 91 kg and `steering_power_peak` 3,500 W
(162; not counted in `mass`, which is unchanged), `pitch_min/max` ±0.0733 rad (±4.2°, 169 option B),
and left `null` with the reason: `roll_added_mass` (not known), `mast_speed` and `mast_accel` (0.20
m/s and 1 m/s² today, 0.40 m/s and 2 m/s² proposed by 179; 184 has landed only as work in progress,
`fb8e724`, no limits shown held). **Widened** (169 option B): `rotation_min/max` ±0.1745 -> ±0.2531
rad (±10° -> ±14.5°) and `end_height_difference` 0.556 -> 0.780 m (pitch ±3° -> ±4.2° over
10.616 m). No other value changes; every field keeps its name.

**Why.** Since 2026-12-04 the owner's measure for the cell and the field is over a mix of bays of 8
and of 9 modules, one rover carrying both, and the envelope described only the 9-module bay.
Replacing its values with the 8-module bay's (run 176's branch) would break every landed rover-cell
layout (C13); so the bay is added beside it. The entry's figures are what field placement already
assumes (its 12.567 s and 11.746 s a bay include 161/162's 5.60 s entry at 90 °/s) and run 169's
option B is the field's design case (pile tops 1.21-1.47 m).

**Gains and losses.**

| Program | Gains | Loses | Moves |
|---|---|---|---|
| Rover cell | Its 8-module layouts are on the shared record: `rover_cell_v8_m8` (196) and `rover_cell_v8_ta_m8` (192) grip `hold_2`/`hold_6`, as the 8-module entry says, and `bay::Holds(8)` puts them at its -2.860 / +1.716 m (`//layout:envelope_bays_test`, every rover-beneath layout). cycle_s (196, 192): v8 480.63 s at 9 (53.40 s a module), v8_m8 446.32 s at 8 (55.79), mix 54.53; v8_ta 456.17 s (50.69), v8_ta_m8 419.77 s (52.47). | Nothing. Its layouts carry `rotation_max_deg` 10.0 copied from 145's field: narrower than ±14.5°, which only reads it. | No layout, plan, score or check report. |
| Field placement | The 8-module bay's grips and cradles come from the envelope (`field_placement/bay_figures.h` `EightModuleBay()`, `rover_machine.h` `EnvelopeBayGrip`), checked against the holds; pitch, roll and pile tops per bay, the steering rate behind the entry. 12.567 -> 11.746 s a bay with the entry (178 -> 181), 1.396 -> 1.468 s a module; pile-top cap 1.47 -> 1.66 m at 8 modules. | The roll limit (`rotation_max`, read as `RoverMachine::roll_max`) is ±14.5°, not ±10°: `placement_sweep` prints the wider limit and its margins, `placement_test` checks against it; no stroke reaches 10°. `end_height_difference` is read into `RoverMachine`, which nothing uses. The masts' speed is its own constant (0.20 m/s) until the envelope sets it. | No placement: `placement_sweep --baseline` at 9 and 8 modules prints the same seconds before and after (run 194's report). |

The repair queued: none (nothing fails). Rover-cell may copy ±14.5° into its layouts' `rotation_max_deg`
when it next re-reads the envelope; field placement may read `mast_speed` once a task sets it.

### 2026-12-03, run 145 (`145-the-rover-beneath-the`): the rover beneath the modules replaces the portal

**What.** `interfaces/rover_envelope.json` holds the owner's rover beneath the modules as run
140 sized it, `status` "set": a body 5.20 x 1.40 m, 0.85 m high at rest (body 0.70 m, cradles
lowered), ground clearance 0.20 m, 1,500 kg, payload 450 kg, track 1.10 m; two masts at
`hold_3`/`hold_7` whose cradles clamp the tube from below (≥ 4.4 kN each) and hold its axis
0.912-2.262 m above the ground, roll ±10°, the ends ±0.556 m apart in height; 0.40 m along the
axis by driving; speeds unchanged (run 099). Eight fields added for what the portal had no field
for: `wheelbase` 4.60, `steering_lock` 0.6109 rad (35°), `turning_radius` 3.29,
`cradle_side_shift_min`/`_max` ±0.245, `mast_y_min`/`_max` ±2.288 (from the bay's centre), and
`pile_free_span` 7.20 m. Left `null`: `speed_working`, `alignment_error`, and
`inner_clear_width` (no portal). `grip_force` is now set. Run 105's portal is kept, unchanged,
as `interfaces/rover_envelope_105_portal.json`, `status` "superseded"; the reader hands out a
superseded record's figures. Every figure and its basis (decided, derived with the run, ours)
is in the JSON; the sketch and the comparison with the portal in `interfaces/rover_envelope.md`.

**Why.** The owner replaced run 105's straddle portal as the shared rover's form
(the owner's objectives, "Beneath the modules and between the piles" and "The machine and
its way in and out"). Run 140 sized the machine; run 144 found that no variant of it enters
every bay of a uniformly piled row (at most (S − L − 0.85)/S of bays) and that only a shorter
body (`hold_4`/`hold_6`) enters more, at half the carried bay's first mode and a re-laid cell,
so 140's machine is the envelope and the 7.20 m pile-free span a stated requirement on the
field's pile plan (one pile per bay, 0.5 m before each joint, as the field placement model has
it: 10.616 m, +3.42 m). Keeping the portal as the envelope would leave both programs computing
on a form the owner replaced; replacing it outright would fail the portal cells (C13).

**Rover cell.** Gains: a rover that stands under the bay, nothing beside or over it, so the
lane needs only ≥ 1.68 m (width 1.40 + 2 x (0.10 + 0.0125 + 0.015) = 1.655 m) instead of
≥ 3.8 m; the pins stay reachable from below (run 140, R6: 36/36 lockbolts and 10/10 strap bolts,
the nearest pin 0.398 m from a cradle's end, a cradle up to 0.91 m long blocks none; the body
top 1.19 m under the rails at axis 1.85 m), and the axis range 0.912-2.262 m still holds the
cell's 1.85 m; the masts' positions, the cradles' side-shift and the grip force as fields.
Loses: the portal cells `rover_cell_v2`, `rover_cell_v2_ma2`, `rover_cell_v2_ma2_follow`,
`rover_cell_v2_ma2_pin3`, `rover_cell_v3` and `rover_cell_v4` (run 130) are on the superseded form: they read the portal's
figures from `interfaces/rover_envelope_105_portal.json` (`layout/layout_rover.cc`,
`RoverEnvelopePath`; `BUILD.bazel`, `LAYOUT_FILES` and the check reports) and check exactly as
before (run 145 printed every layout's check and `cycle_s` before and after: identical).
`rover_cell_first` and `rover_cell_v1` carry run 088's provisional body in the layout and read no
envelope: unchanged (with run 140's rover `rover_cell_first` would pass 999 of 1,000 rows, the
lane failing). Run 130's `rover_cell_v4` landed on the portal and work queued on it (141, 142) still checks
against the portal's record. `rover_cell/tube_reach_test.cc` checks the new range (1.85 m held; 0.91 and
2.27 m not). The repair, queued for rover-cell: re-lay the cell around the rover beneath the
modules (lane 1.5 to ≥ 1.68 m, the pin arms working from below either side of the body, the
layout form's rover read from this envelope), then drop the portal record.

**Layout generator.** Retired by the owner on 2026-12-04; its code left `main` in run 201
(it stays in git history). Its paragraph here, and the one under run 105 below, went with it.

**Tube placement in the field.** Gains: the machine it is to be rebuilt on (task 146): track
1.10 m, wheelbase 4.60 m, steering and turning radius for the parallel-park entry, the masts at
`hold_3`/`hold_7` with the cradles' side-shift for across, yaw and the stopping error, the
0.40 m drive home for the insertion, and `pile_free_span` 7.20 m as a requirement on the row's
pile plan. Loses: the portal model of runs 104-127 (`field_placement/placement_model.h`: track
3.15 m, 2,500 kg, wheels 11.2 m apart, straddling the pile line) is superseded; its numbers
(3.535 s at zero errors, 4.359 s fastened, the 2.60 s floor) stay as history, measured on a
form that is no longer the rover. Its code reads no envelope file; it builds and its tests pass
unchanged, its comments now naming the portal's record.

### 2026-12-03, run 105 (`105-the-rover-s-envelope-set`): the envelope set, form (b')

**What.** `status` "not set" to "set". The form is a straddle portal whose frame is at
least 11.2 m long between crossbeams that stand beyond the bay's ends (run 105's form
(b')): 3.50 m wide, 11.60 m long, 2.90 m high, 2.45 m free under the crossbeams, track
3.15 m, inner clear width 2.97 m, 2,500 kg, payload 450 kg, the tube's axis 1.40-2.10 m.
Five fields added (`inner_clear_width`, `track`, `accel_travel`, `speed_cell`,
`accel_cell`), each with the program that reads it. Left `null`, with the reason in
the field: `speed_working`, `grip_force`, `alignment_error`. Every figure and its basis is
in `interfaces/rover_envelope.json`; the comparison and the sketch in
`interfaces/rover_envelope.md`.

**Why.** The rover is shared and no program could compute with it. Run 105 compared
three forms against the rover cell as landed (`rover_cell/layouts/rover_cell_first.json`, run 093):
none fits its 1.5 m lane. The portal with crossbeams over the bay (run 100's
recommendation) blocks the module arm over modules 3 and 7; a side-transfer rover of track
2.0 m keeps the cell's lane narrower (2.6 m) but its wheels push the pin arms out of
reach and it costs the field 1.15 s a bay and most of its tip margin. Form (b') leaves
nothing over the bay; with the lane at 3.8 m and the arms placed as
`interfaces/rover_envelope.md` says, every reach, clearance and approach row of
`check_layout` passes on a variant of `rover_cell_first`.

**Rover cell.** Gains: the figures it needs to draw a layout (width, track, inner clear
width, the axis range that holds its 1.85 m, the floor's 3.0 m/s and 2.0 m/s²; 093 used
0.5 m/s and 0.5 m/s², provisional); nothing over the bay while it is built; no body under
the tube, so the pin arms' reach is no longer limited by a body's height. Loses:
`rover_cell/layouts/rover_cell_first.json` no longer describes the shared rover (its figures are run
088's, marked provisional, and nothing reads the envelope from it, so it still passes).
The repair, queued for rover-cell: a layout for the portal, with the lane 1.5 to 3.8 m;
the pin arms and the strap-bolt arm on the lane floor inside the portal, the pin arms 1.20 m
from the tube's axis (was 1.35 m), their pin nests inside too; the module arm, its pallet
and rail rack 0.40 m further out; the arms stowed below the cradles while the portal
moves; and the layout form extended so that an arm may stand on the lane floor (today
every arm stands on a platform). `rover_cell/tube_reach_test.cc` now checks the committed
envelope's answer (1.85 m is held) instead of its refusal.

**Tube placement in the field.** Gains: the figures it designs its attachments within,
and the portal run 100 recommended and run 104 simulated (track 3.15 m, 2.60 s floor,
+36 to +37° tip margin on a 15 % cross slope), with `speed_travel` 1.0 m/s and
`accel_travel` 1.0 m/s² for `field_placement/row_travel.h`. Loses: the frame is 11.6 m long
instead of about 5 m (more room to turn at a row's end, more mass); run 104's model has a
4.5 m wheelbase, conservative in pitch for this frame, and its tests do not read the
envelope, so none fails. The cradles are C-arms from one side (+X) only.

