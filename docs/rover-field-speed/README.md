# The laden rover's field speed, the suspension for 2 m/s and a 1.29 m body (task 352)

Run 099's laden-speed derivation redone for today's rover, with the published tyres, both bays (8 and 9
modules) and a suspension; the suspension's form, lock-out and mass; the body's cross-section at 1.29 m
and the trucks for 10. A paper study: nothing in `interfaces/`, `field_placement/` or on `main` changes.
Every figure is **pub** (published; URLs at the end and in `SOURCES` of the script), **der** (derived
here, or by the run named) or **ours** (assumed here).

```
python3 -I docs/rover-field-speed/speed352.py           # prints every table below (about 3 min on 8 cores)
python3 -I docs/rover-field-speed/speed352.py --check   # and checks this README holds them; exits 0 if so
```

It reads `interfaces/rover_envelope.json` and imports run 328's `docs/rover-fleet-transport/fleet328.py`
(mass, carriers, trucks). Output of the last run: `speed352_output.txt`.

## Answer

- **Today's rover, unsprung, on its published tyres (300 kN/m a wheel, run 128): 0.25 m/s on 50 mm
  steps**, 4 m/s on 25 mm, under 0.25 on 100 mm; what binds is a **wheel lifting** (tyre load), with the
  8- and 9-module bays alike. On soft tyres/soil (150 kN/m) 1.75 m/s; on hard ground (500) under 0.25.
  Run 099's 1.0 m/s rested on a 100 kN/m tyre (ours, before 128 published 150-500): with that tyre
  today's heavier rover would do 4 m/s. **The envelope's `speed_travel` 1.0 m/s does not hold on the
  published tyres: a correction**, to be carried by a C13 task.
- **2.0 m/s on 50 mm steps laden needs a suspension, and almost any passes:** every spring from 1.0 to
  2.5 Hz with ζ 0.15-0.4 gives it for both bays. **The least: 2.5 Hz, ζ 0.4, 25 mm of travel** (largest
  compression or extension over both bays, both step forms, every speed to 2 m/s); it does 5 / 2.0 /
  0.75 m/s on 25 / 50 / 100 mm. At 3 Hz the tube binds below 2 m/s. Above the suspension's limits, what
  binds is the **tube's bending stress at the grips** (0.6 Fy), not lift-off, tip, or the load at the grips
  (at most 4.33 of 5.0 kN a mast). The least is at its edge (tube 172 of 174 MPa at 2 m/s): **2.0 Hz,
  ζ 0.3 (32 mm, 153 MPa) is the design point with margin**; 099's 1.5 Hz, ζ 0.3 (run 328's) does 5 m/s
  on 50 mm and 1.5 on 100 mm, 41 mm of travel.
- **The suspension (R2): a hydropneumatic strut a corner** (plunger in a sliding-pillar guide on the
  kingpin axis, diaphragm accumulator as the spring, orifice block as the damper, as HYDAC and HydraForce
  publish for axle suspensions), **locked for placing by a normally-closed poppet valve** between strut
  and accumulator: **46 ms to lock (pub), 0 s counted in `placed_s`** (shut in the last 0.1 s of the stop,
  before the clock starts); locked, each wheel stands on oil column + tyre, **148 / 290 / 474 kN/m** at
  tyre 150 / 300 / 500 (1.6-5.3 % softer than the tyre alone, inside the scene's sweep within 2 kN/m at
  its soft end). **109 kg a rover** (328 assumed 150), 80 W of valve coils while driving, level control
  0.8 kW for seconds a bay. **Fleet of 10 at 2 m/s: 23,107 kg** (suspension, 328's motors and R5's
  battery at 328's duty; 328: 22,996).
- **The 1.29 m body holds what the 1.40 m one does (R3), given tyres no wider than 180 mm:** with the
  track kept at 1.10 m, narrowing the body removes only a 55 mm strip a side outboard of the tyres.
  Drive, steering actuator, strut, accumulator, side-shift and battery all sit inboard of the tyre's
  outer wall or above the body, the same at either width. **Tyres bind:** Camso's 6.50-10 (179 mm, pub)
  leaves 5.5 mm a side; BKT's (193 mm, pub) is 1.5 mm too wide, and would need a 1.293 m body and 4
  trucks. The kingpin bearing on the tyre's centre plane must be ≤ 190 mm across. **Trucks for 10 at
  1.29 m: 2 drive-on** (F3, 6 a 53 ft flatbed, two abreast; 4 at 1.40).
- **R4:** a 2° breakover margin on the 9.46° yard ramp needs **0.231 m** of clearance (+31 mm): the
  lowest cradle rises to 0.881 m (placing needs 0.906: margin 56 → 25 mm), tip 1.62 → 1.56. Or the level
  control raises the body 31 mm for the ramp only, at no cost.
- **R5:** at 328's duty a shift takes 11.1 kWh (13.9 usable at 80 %): **3 published 5.12 kWh packs,
  152 kg** (+52 on 328's 100). A fleet run at its 2 m/s reach drives 88 % of the shift: 45 kWh, **11
  packs, 556 kg**, unless it charges in the cell.

## R1: field speed by step height, and what binds

Field speed = the highest swept speed (0.25 … 5 m/s) with every lower speed within every limit, both
bays. "binds next" names the limit that fails at the next swept speed, and for which bay. Figures to the
right are the worst over both bays at the field speed (or at 0.25 m/s when it is below): the largest
load at a grip (static 2.0 kN), the tube's stress (0.6 Fy = 174 MPa), the largest load on a module
lockbolt (810 N), the least and largest wheel load (static 6.2 kN), the least load on one side's two
wheels (tip), the least acceleration at a rail (below 0 g the cradles' clamp and the bolts hold the
bay; reported, not a limit, as in 099) and the suspension's travel.

<!-- table:speed -->
| rover | step mm | field speed m/s | binds next (bay) | grip max kN | tube MPa | bolt N | wheel min kN | wheel max kN | side min kN | rails g min | travel mm |
|---|---|---|---|---|---|---|---|---|---|---|---|
| unsprung, tyres 150 kN/m | 25 | **5** | none to 5 m/s | 4.01 | 135 | 366 | 3.01 | 13.7 | 9.0 | -2.20 | - |
| unsprung, tyres 150 kN/m | 50 | **1.75** | at 2: tube (9/8) | 4.28 | 171 | 360 | 1.38 | 12.6 | 6.9 | -3.39 | - |
| unsprung, tyres 150 kN/m | 100 | **0.25** | at 0.5: lift-off (9/8) | 2.96 | 95 | 180 | 1.34 | 10.8 | 8.7 | +0.32 | - |
| unsprung, tyres 300 kN/m | 25 | **4** | at 5: tube (9) | 4.65 | 168 | 456 | 1.17 | 14.4 | 6.3 | -5.13 | - |
| unsprung, tyres 300 kN/m | 50 | **0.25** | at 0.5: lift-off (9/8) | 2.77 | 88 | 167 | 1.22 | 10.6 | 9.6 | -0.07 | - |
| unsprung, tyres 300 kN/m | 100 | < 0.25 | at 0.25: lift-off (9/8) | 3.28 | 113 | 226 | -3.03 | 14.6 | 8.7 | -0.80 | - |
| unsprung, tyres 500 kN/m | 25 | **0.5** | at 0.75: lift-off (9/8) | 3.15 | 107 | 226 | 0.30 | 11.9 | 6.2 | -1.53 | - |
| unsprung, tyres 500 kN/m | 50 | < 0.25 | at 0.25: lift-off (9/8) | 2.96 | 98 | 195 | -1.93 | 13.7 | 8.8 | -0.84 | - |
| unsprung, tyres 500 kN/m | 100 | < 0.25 | at 0.25: lift-off (9/8) | 3.60 | 130 | 274 | -8.57 | 20.3 | 7.0 | -2.10 | - |
| unsprung, tyres 100 kN/m zeta 0.05 (099's tyre, ours) | 25 | **5** | none to 5 m/s | 3.41 | 126 | 262 | 3.56 | 9.4 | 8.7 | -0.70 | - |
| unsprung, tyres 100 kN/m zeta 0.05 (099's tyre, ours) | 50 | **4** | at 5: tube (9) | 4.08 | 163 | 344 | 2.07 | 11.4 | 7.9 | -2.28 | - |
| unsprung, tyres 100 kN/m zeta 0.05 (099's tyre, ours) | 100 | **0.5** | at 0.75: lift-off (9/8) | 3.48 | 116 | 220 | 0.10 | 11.4 | 5.1 | -0.62 | - |
| suspension 2.5 Hz, zeta 0.4 (least for 2 m/s) | 25 | **5** | none to 5 m/s | 3.72 | 136 | 334 | 3.29 | 14.1 | 9.6 | -2.13 | 13 |
| suspension 2.5 Hz, zeta 0.4 (least for 2 m/s) | 50 | **2** | at 2.5: tube (9/8) | 4.33 | 172 | 377 | 2.92 | 12.8 | 9.2 | -3.62 | 25 |
| suspension 2.5 Hz, zeta 0.4 (least for 2 m/s) | 100 | **0.75** | at 1: tube (9/8) | 4.17 | 159 | 330 | 0.83 | 12.4 | 6.2 | -1.25 | 33 |
| suspension 1.5 Hz, zeta 0.3 (099's case, 328) | 25 | **5** | none to 5 m/s | 3.16 | 107 | 248 | 3.28 | 13.8 | 9.6 | -0.86 | 21 |
| suspension 1.5 Hz, zeta 0.3 (099's case, 328) | 50 | **5** | none to 5 m/s | 4.09 | 159 | 388 | 1.56 | 17.4 | 7.9 | -2.61 | 41 |
| suspension 1.5 Hz, zeta 0.3 (099's case, 328) | 100 | **1.5** | at 1.75: tube (9/8) | 4.26 | 173 | 366 | 3.34 | 12.5 | 9.1 | -1.65 | 64 |
<!-- /table:speed -->

Limits: bay load at the grips ≤ 5.0 kN down a mast (LL30 10 kN reeved 2:1, run 179) and ≥ −4.4 kN up
(the clamp, `grip_force`); tube ≤ 0.6 Fy; lockbolt ≤ 810 N (099); a wheel's load ≥ 0 (lift-off) and ≤ 2 x
its 1,500 kg rating (pub, ours factor); one side's two wheels ≥ 0 (tip).

### The least suspension for 2.0 m/s on 50 mm steps

Each cell: field speed on 50 mm steps (swept to 2.0 m/s); the travel used; the tube's largest stress.
Spring rate on the sprung load a corner with the 9-module bay (607 kg); tyres 300 kN/m in series;
unsprung 60 kg a corner.

<!-- table:grid -->
| f Hz \ zeta | 0.15 | 0.2 | 0.3 | 0.4 | 0.5 |
|---|---|---|---|---|---|
| 1 | 2; 58 mm; 95 MPa | 2; 51 mm; 100 MPa | 2; 44 mm; 110 MPa | 2; 42 mm; 119 MPa | 2; 40 mm; 126 MPa |
| 1.25 | 2; 44 mm; 107 MPa | 2; 43 mm; 113 MPa | 2; 41 mm; 123 MPa | 2; 38 mm; 131 MPa | 2; 36 mm; 138 MPa |
| 1.5 | 2; 41 mm; 120 MPa | 2; 40 mm; 124 MPa | 2; 37 mm; 134 MPa | 2; 35 mm; 142 MPa | 2; 33 mm; 148 MPa |
| 1.75 | 2; 38 mm; 131 MPa | 2; 37 mm; 135 MPa | 2; 34 mm; 144 MPa | 2; 32 mm; 151 MPa | 2; 30 mm; 157 MPa |
| 2 | 2; 35 mm; 142 MPa | 2; 34 mm; 145 MPa | 2; 32 mm; 153 MPa | 2; 30 mm; 159 MPa | 2; 28 mm; 165 MPa |
| 2.5 | 2; 30 mm; 161 MPa | 2; 29 mm; 163 MPa | 2; 27 mm; 168 MPa | 2; 25 mm; 172 MPa | 1.75 (tube (9/8)); 23 mm; 177 MPa |
| 3 | 1.75 (tube (8)); 25 mm; 176 MPa | 1.75 (tube (8)); 24 mm; 176 MPa | 1.75 (tube (9/8)); 22 mm; 179 MPa | 1.5 (tube (8)); 21 mm; 183 MPa | 1.5 (tube (8)); 20 mm; 186 MPa |
<!-- /table:grid -->

### Inputs

<!-- table:inputs -->
| input | value | basis |
|---|---|---|
| rover mass, unsprung case | 2,124.6 kg | der (328: everything counted) |
| rover mass, sprung case | 2,258.7 kg | der (328's + R2's suspension 109.1 + motors 25 ours) |
| unsprung mass a corner (sprung case) | 60 kg | ours (wheel 25 + wheel drive 30 + slider 5) |
| track / wheelbase | 1.10 / 4.60 m | der (140, envelope) |
| body for inertia | 5.20 x 1.40 x 0.70 m, CoG 0.50 m | der (140) / ours (099) |
| bay of 9: mass, grips, CoG off the masts' midpoint | 410.3 kg, 3.020/7.596 m, +0.000 m | der (envelope, parts.md) |
| bay of 8 | 365.3 kg, 1.876/6.452 m, +0.572 m | der (envelope, 174/176) |
| bay's first bending mode, grips rigid (9 / 8) | 6.40 / 6.40 Hz | der (099: 6.40 Hz for 9) |
| static grip loads (9 / 8) | 2013, 2013 / 1571, 2013 N | der |
| tube axis while driving | 1.10 m | ours (099, 088) |
| tyre vertical k a wheel, zeta | 300 kN/m, 0.10 (150, 0.14 / 500, 0.05) | pub (128) |
| tyre 6.50-10: diameter, rating | 590 mm, 1,500 kg steer / 1,950 load at 25 km/h | pub (CAMSO) |
| tyre transient peak allowed | 2 x rated = 29.4 kN | ours |
| mast capacity (bay load at a grip) | 5.0 kN down, clamp 4.4 kN up | der (179: LL30 10 kN reeved 2:1; 140 grip_force) |
| tube stress allowed, lockbolt allowed | 174 MPa, 810 N | ours / pub (099) |
| step profile | rigid wheel of 0.295 m over a square step; one side = half heave/pitch + roll | ours (099) |
| roll centre, roll inertia | at the ground; bay's mass at its height counted | ours (099 omitted the bay's height) |
| damping of the bay | 2 % at its first mode | ours (099) |
<!-- /table:inputs -->

The model is 099's, extended: the bay a 2D beam (Hermite elements ≤ 0.2 m, rails and modules as point
masses) clamped at its grips to a rigid body; that body on two axles of tyre springs and dampers, or of
tyre + unsprung mass + spring and damper; a step met by both wheels of an axle (heave and pitch) and by
one side (half the heave and pitch, plus roll with the bay's torsion), front then rear; Newmark average
acceleration at 1 ms. Changes from 099: the 8-module bay at hold_2/hold_6 with its offset centre of
mass; unsprung corners; the tyre's damper in its force; per-wheel and per-side loads from the heave,
pitch and roll histories together, not their separate peaks; the grips' reactions from the beam; the
bay's mass at its height in the roll inertia and gravity's overturning moment (099 had neither).

Not modelled: tyre envelopment of the step (a rigid wheel over a square step, as 099: conservative),
the masts' lateral compliance (640 kN/m, run 235) and the bay swaying on them, steering and braking while
crossing, damper blow-off (a real damper's relief valve lowers the peaks at the stiffer, more damped
cells), and the 50 mm step itself, which is ours (site roughness is not published; measuring it remains
the largest unknown). The sprung case's mass leaves out R5's battery (+52 kg, 2 %).

## R2: the suspension, its lock-out and its mass

<!-- table:susp_bill -->
| kg | basis | item |
|---|---|---|
| 6.00 | ours | plunger cylinder 40 mm, stroke 200 mm, steel |
| 10.00 | ours | sliding-pillar guide on the kingpin axis (carries side and drive loads; 5 kg of it unsprung) |
| 2.80 | pub | diaphragm accumulator HYDAC SBO210-0.75 (HYDAC_ACC) |
| 0.10 | pub | lock valve HydraForce SV08-20, 2-way poppet, N.C. (HF_SV08) |
| 1.67 | pub | valve block with damping orifices (ARGO, smallest) |
| 0.30 | ours | stroke sensor |
| 1.50 | ours | hoses and fittings |
| **22.37** |  | **a corner** (x 4) |
| 12.90 | pub | level-control power pack 24 V 0.8 kW, 5 l tank (HANSA) |
| 4.50 | ours | oil 5 l |
| 1.67 | pub | level-control valve block (ARGO) |
| 0.50 | ours | controller |
| **109.1** |  | **suspension, whole rover** (328 assumed 150, ours) |
<!-- /table:susp_bill -->

<!-- table:susp_notes -->
- spring a corner: 149.8 kN/m on 607 kg sprung (9-module bay), damper 7.63 kN s/m; static pressure 47 bar on the 40 mm plunger, gas 0.07 l at it (n 1.4); gas sag n g / w^2 = 56 mm against travel 25 mm
- travel needed: 25 mm (largest compression or extension, 50 mm steps to 2 m/s, both bays); stroke 200 mm leaves room for 100 mm steps and level control
- locked (valve shut): oil column 9.0 MN/m in series with the tyre: 148 / 290 / 474 kN/m a wheel at tyre 150 / 300 / 500 (the scene's 150-500 range, 1.6-5.3 % softer than the tyre alone)
- time to lock: 46 ms (valve, pub); commanded in the last 0.1 s of the stop in the aisle, so it is shut when the clock of placed_s starts: 0 s counted. Unlock after release: outside the clock
- power: 80 W of coils while driving (ours, valves held open; fail-safe locked), level control 0.8 kW for ~5 s a bay (ours, 1.1 Wh); no active damping
- fleet mass: + 109.1 kg a rover for the suspension, + 25 motors (328): 2,258.7 kg a rover, 22,587 kg for 10 before R5's battery (328: 2,299.6 / 22,996)
<!-- /table:susp_notes -->

- Form: a passive hydropneumatic strut is the published form that locks (HYDAC, HydraForce, Horstman's
  Hydrostrut "to full hydraulic lock-out"); it also gives level control (the bay's 410 kg changes the
  corner's load by 17 %) and R4's ramp lift. A coil spring and damper would need a separate lock (a
  clamp on the strut) and gives neither. No active suspension is needed: the passive one meets 2 m/s.
- Locking: the valve is normally closed, held open (80 W) only while driving, so a power loss locks the
  rover. Locked, the rover stands on its tyres as the placement scene already models it, with the
  corners 1.6-5.3 % softer; the scene's soft end (150 kN/m) becomes 148. The settle after the stop is
  the scene's (P1 settle on tyres) once the body is locked; the sprung modes (2.5 Hz here) are gone
  before the clock starts only if the stop's own deceleration has damped out, which the scene should
  check (open).
- No second counts in `placed_s`: the clock starts with the rover stopped in the aisle; the lock is
  commanded as the drive's deceleration ends (46 ms) and the entry is driven locked, as today.

## R3: the body at 1.29 m

<!-- table:layout -->
| item | from the centre line m | fits 1.40 (0.700) | fits 1.29 (0.645) | basis | note |
|---|---|---|---|---|---|
| tyre straight, 328 (6.5 in size code) 165 mm | 0.468-0.633 | yes | yes | der (328) | +12.5 mm a side at 1.29 |
| tyre straight, Camso 10PR 179 mm | 0.461-0.640 | yes | yes | pub | +5.5 mm a side at 1.29 |
| tyre straight, BKT Power Trax HD 193 mm | 0.454-0.647 | yes | no (+1.5 mm) | pub | -1.5 mm a side at 1.29 |
| tyre steered +-35 deg (Camso) | 0.307-0.793 | no (+92.5 mm) | no (+147.5 mm) | der | outside both bodies: the corners are open to the wheel today (140: 1.60 m swept) |
| wheel drive in the rim, motor inboard (327 class) | 0.240-0.550 | yes | yes | ours | inboard of the tyre's centre plane; swept +-35 deg it reaches 0.24 m from the centre line |
| kingpin bearing on the tyre's centre plane, <= 190 mm across | 0.455-0.645 | yes | yes | ours | a 300 mm slewing ring (0.700) would fit only 1.40 |
| steering actuator (162: SHA40A / Helac L10 + gear stage) | 0.250-0.450 | yes | yes | der (162) / ours | set inboard of the wheel, driving the kingpin through its gear stage |
| suspension strut (R2), on the kingpin axis above the tyre | 0.505-0.595 | yes | yes | ours | 40 mm plunger in a ~90 mm guide |
| accumulator, valve block, sensor (R2) a corner | 0.300-0.460 | yes | yes | pub/ours | SBO 0.75 l is ~0.12 m across; beside the strut, inboard |
| side-shift +-0.245 m with the cradle (at the mast head, >= 0.85 m up) | 0.000-0.395 | yes | yes | der (140) / ours | above the body; cradle half-width 0.15 ours |
| battery (R5) between the wheel stations | 0.000-0.625 | yes | yes | pub/ours | 3.4 m x 1.25 m inside the 1.29 m walls; packs 0.67 x 0.47 x 0.17 m (W48) |
| mast guide between the two wheels' drives (at hub height) | 0.000-0.240 | yes | yes | der / open | <= 0.48 m across at the wheel's Y; set by the track, not the body width; the guide is our design (158) |
| side wall between the wheel stations, 20 mm | 0.625-0.645 | yes | yes | ours |  |
<!-- /table:layout -->

- At a wheel station the 1.40 m body's last 55 mm a side lies beside the tyre's outer wall; the steered
  tyre already sweeps 0.79 m from the centre line, outside either body, so the corners are open to the
  wheel at both widths (140's 1.60 m swept). Between the stations the 55 mm strips are interior volume,
  2 x 3.4 m x 0.055 m x ~0.5 m ≈ 0.19 m³, none of it assigned by run 140.
- What the narrower body does not change: the track (1.10 m) and so tip (1.62), the inboard space at
  the wheel stations (the masts stand there, between the wheel drives: ≤ 0.48 m across at hub height),
  and the cradles' side-shift, which works above the body.
- Tyres: an industrial 6.50-10's section is 165-193 mm across makers (pub); the 1.29 m body needs one
  ≤ 180 mm (Camso 10PR 179 mm, 1,500 kg steer rating, pub). Loaded bulge beyond the published section
  width is not published here: open.

<!-- table:trucks -->
| rover | kg | 10 rovers kg | F3 drive-on, 53 ft flatbed | F5 stacked, 53 ft flatbed |
|---|---|---|---|---|
| today, 1.40 m | 2,125 | 21,246 | 3 a load, 4 trucks (length/width) | 6 a load, 2 trucks (height) |
| 2 m/s, 1.40 m | 2,311 | 23,107 | 3 a load, 4 trucks (length/width) | 6 a load, 2 trucks (height) |
| 2 m/s, 1.29 m (Camso 179 mm tyres) | 2,311 | 23,107 | 6 a load, 2 trucks (length/width) | 8 a load, 2 trucks (mass) |
| 2 m/s, least width with BKT 193 mm tyres (1.293 m) | 2,311 | 23,107 | 3 a load, 4 trucks (length/width) | 6 a load, 2 trucks (height) |
<!-- /table:trucks -->

## R4: clearance for a 2° breakover margin

<!-- table:breakover -->
| item | figure | basis |
|---|---|---|
| breakover today | 9.94 deg at 0.200 m: margin 0.48 deg on the 9.46 deg ramp | der (328) |
| clearance for a 2 deg margin | 0.231 m (+31 mm): 11.46 deg | der |
| mast: cradle lowest | 0.85 -> 0.881 m; placing needs 0.906: margin 56 -> 25 mm | der (140) |
| mast: cradle highest | 2.20 -> 2.231 m (stroke 1.35 m unchanged) | der |
| stowed height | 0.85 -> 0.881 m: F5 two tiers still fit (2 tiers) | der (328) |
| centre of mass, laden, axis at 1.10 / 1.80 m | +26 / +26 mm (0.716 -> 0.742 m) | der |
| tip (140's 1.62 split, scaled by CoG height at 1.80) | 1.56 (criterion 1.33) | der |
| or by the suspension's level control | raise the body 31 mm for the ramp only, lock, drive on: no cost to the mast or tip; needs that much stroke above ride height (200 mm stroke has it) | ours |
<!-- /table:breakover -->

## R5: the battery for a shift at 2 m/s

<!-- table:battery -->
| duty, 10 h shift | driving | drive kWh | masts, steering, sensors, controls, valves kWh | total kWh | at 80 % usable kWh | pack (Rolls S48-100LFP, pub) | kg vs 328's 100 |
|---|---|---|---|---|---|---|---|
| 328's duty (site model: 26.8 % of a shift driving at 1 m/s; same distances at 2 m/s) | 13.4% | 6.1 | 5.0 | 11.1 | 13.9 | 3 x 5.12 kWh = 15.4 kWh, 152 kg | +52 |
| 10 rovers at their 2 m/s reach (1,192 m of path from the cell, line J) | 87.8% | 39.9 | 5.0 | 45.0 | 56.2 | 11 x 5.12 kWh = 56.3 kWh, 556 kg | +456 |
<!-- /table:battery -->

- 328's energy model: rolling resistance 0.08 (Wong, pub) on the laden and unladen rover in turn,
  drive at 85 %, a 10 h shift (ours), 328's hotel load 421 W (sensors pub, controls and masts/steering
  ours) + R2's 80 W of coils. Energy a km does not change with speed; the driving share does.
- At 328's duty (the site model's 26.8 % of a shift driving at 1 m/s, the same paths at 2 m/s): 3 packs.
  A fleet of 10 used at the reach 2 m/s gives it (1,192 m from the cell, line J) drives 88 % of the time:
  11 packs (0.6 m³ in the body's 2 m³ between the wheel stations) or charging in the cell (about 1.5 kWh a
  bay in 147 s there: ~37 kW, out of scope).

## Summary

<!-- table:summary -->
- field speed today (unsprung, 300 kN/m, 50 mm): 0.25 m/s
- least suspension for 2 m/s on 50 mm: 2.5 Hz, zeta 0.4, travel 25 mm; its field speed 25/50/100 mm: 5 / 2 / 0.75 m/s
- rover at 2 m/s: 2,310.7 kg (suspension 109.1, motors 25, battery at 328's duty); 10 rovers 23,107 kg
- trucks for 10 at 1.29 m, drive-on (F3): 2
<!-- /table:summary -->

## Sources

- **CAMSO**: https://camso.co/content/files/2003_MH_DataSheet_IND_A4_EN_V3.pdf (6.50-10 10PR: 590 mm, section 179 mm, 1,950 kg load wheel / 1,500 kg steer wheel at 25 km/h)
- **BKT**: https://www.bkt-tires.com/us/us/power-trax-hd-fl~cd~6.50-10~2871~us.pdf (Power Trax HD 6.50-10: 595 mm, section 193 mm)
- **HYDAC_ACC**: https://catalog.hydac.com/item/diaphragm-accumulators/type-sbo-diaphragm-accumulators/3110528 (SBO210-0.75: 2.8 kg)
- **HYDAC_SUSP**: https://hydac.com/en/hydropneumatic-suspension-systems-increasing-your-machines-driving-performance
- **HF_SV08**: https://www.hydraforce.com/products/valves/solenoid-onoff-controls/sv08-20 (0.10 kg); response 40 / 46 ms: https://www.hydraforce.com/products/cartridge-valves/solenoid-valves/svcv08-20/
- **HF_SUSP**: https://www.hydraforce.com/globalassets/8.-brochures/bul_suspension_09-2015.pdf (lock-out and level-control circuits)
- **ARGO**: https://www.argo-hytos.com/fileadmin/user_upload/Datasheet_MHPS_MSC_ha4082_EN.pdf (suspension valve blocks 1.67-6.52 kg)
- **HANSA**: https://shop.hansa-flex.com/en_GB/p/HKK24V0-8-18025 (24 V 0.8 kW power pack, 12.9 kg)
- **HORST**: https://horstmangroup.com/_Resources/Persistent/e/5/5/b/e55b06b5eed43f1003f527db5b64de60b845995d/2024_Hydrostrut.pdf
- **ROLLS**: https://www.solar-electric.com/lib/wind-sun/rolls-S48-100LFP_ESS_data_sheet.pdf (51.2 V 100 Ah LFP, 5.12 kWh, 50.5 kg)
- **W48**: https://cdn.shopify.com/s/files/1/0672/0815/1353/files/W48100B-IP65_DATASHEET.pdf (46 kg, 673 x 473 x 172 mm)
- Run 128 (tyre k and ζ, pub), 099 (the model), 140 (the rover), 162 (steering), 179 (masts), 327 (drive), 328 (mass, trucks): library `rover.md`, `rover-speed.md`.
