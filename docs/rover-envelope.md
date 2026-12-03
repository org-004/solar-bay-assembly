# The rover's form: three compared against the rover cell (run 105)

Run 105 (2026-12-03) set `interfaces/rover_envelope.json`. This page is the comparison it
rests on and a sketch of the chosen form. The figures of the envelope have one home, the
JSON file; the figures here are the comparison's.

## What the cell as landed offers (run 093, `layouts/rover_cell_first.json`)

Two 20 ft platforms (2.438 m wide, deck 0.370 m) set down 1.5 m apart (1.475-1.525 m), a
rover 1.20 m wide with a body 0.70 m high under the tube, the tube's axis at 1.85 m. Across
from the tube's axis (x): the pin arms (KR 20) at -1.35 m, base 0.65 m high, working from
below over the rover's body; the strap-bolt arm at +1.00 m; the module arm (KR 210) at
+1.95 m, its pallet at +4.10 m. `rover, lane` passes with 0.025 m against 0.015 m.

## The three forms

Basis: **093** the landed layout; **100** run 100's output.txt in docs/centred-bay on its branch
org/100-how-a-bay-carried-centred (not on main); **chk** `check_layout` on a variant of
`rover_cell_first` (run 105, below); **ours** arithmetic here.

| | (b) portal, crossbeams over the bay | (b') portal >= 11.2 m, crossbeams beyond the bay's ends | (a) side transfer, track 2.0 m |
|---|---|---|---|
| Width needed in the lane | 3.5 m portal: lane >= 3.8 m (ours, 093's 0.15 m a side) | as (b) | about 2.3 m (track 2.0 + tyres 0.3, ours): lane >= 2.6 m |
| Lane as landed (1.5 m) | no: `rover, lane` -1.125 m (chk) | no: as (b) (chk) | no: -0.525 m (chk) |
| Arms in a widened lane | no: over modules 3 and 7 (the holds) the crossbeam's underside, 2.45 m (100), is 0.15 m above the module gripper's flange (module top about 2.0 m + gripper 0.30 m), less than the KR 210's 0.215 m from flange to wrist (ours); the checker cannot model a crossbeam | yes, with the cell changed: every reach, clearance and approach row passes, least 0.0187 m (landed: 0.0176 m) with the lane 3.8 m, no body under the tube, pin arms at -1.20 m, module arm, pallet and rail rack 0.40 m out (chk, v9); nothing of the portal is over the bay | no: pin arms outside the wheels (-1.47 m) lose reach and approach, 459 rows fail with a 1.2 m body (chk, v6); a 2.3 m body under the tube fails 168 pin-arm rows (chk, v3) |
| How the bay leaves | along the lane, out of the -Y end, inside the portal | as (b) | along the lane, carried above the rover (as 093) |
| Field floor | 2.60 s (100) | 2.60 s (100: the carriage's moves do not depend on the frame's length; ours that they carry) | 3.75 s (100) |
| Tip margin, 15 % cross slope, dynamic | +36.2° at 1,800 kg (100) | +37.2° at 2,500 kg (100); along the row above 100's 60.8° (wheelbase longer) | +6.0° at 1,000 kg, pile top 1.8 m (100) |

Variants (chk; scratch copies of `rover_cell_first`, not committed): v1 and v2 the landed
lane with a 2.3 m and a 3.5 m rover; v3 lane 2.6 m, 2.3 m body; v6 lane 2.6 m, 1.2 m body,
pin arms and bolt arm at -/+1.47 m; v9 lane 3.8 m, body 0.10 m high (the portal's free
interior), pin arms -1.20 m, module arm 2.35 m, pallet and rail rack +0.40 m. v9's failing
rows are only the form's rule that every arm and item stands on a platform (7 transport,
6 port rows, and the gap and rover rows that count them).

## The choice: (b')

(b') is the only form under which the cell's arms reach all their work with nothing of the
rover over the bay or under the tube, and it keeps run 100's field figures: the 2.60 s
floor and a tip margin above 36°, against 3.75 s and 6° for the side-transfer rover. No
form fits the cell as landed. (a) costs the cell least in floor (a lane of 2.6 m instead of
3.8 m), but its wheels stand where the pin arms do and the pin arms lose reach outside them;
it needs a new pin-arm design, and it costs the field 1.15 s a bay for as long as bays are
placed. (b) would need its crossbeams raised to about 3.1 m (the module arm's wrist and
forearm over modules 3 and 7, ours, not checked), which run 100 did not size. (b') costs
the field a longer frame (11.6 m against about 5 m: more room to turn at a row's end,
more mass), which run 100 found does not move the tip margin.

## What the cell must change (the repair queued for rover-cell)

1. The lane 1.5 m to at least 3.8 m.
2. The pin arms and the strap-bolt arm stand on the lane floor inside the portal (inner
   clear width 2.97 m less 0.10 m position error a side): the pin arms 1.20 m from the
   axis (was 1.35 m), the bolt arm where it is (1.00 m); their pin nests inside too.
3. The module arm, its pallet and its rail rack 0.40 m further out (module arm 2.35 m).
4. The cradles are C-arms from the +X side only (ours), so that the -X side is free for
   the pin arms; the arms stow below the C-arms (about 1.6 m) while the portal moves.
5. The layout form lets an arm stand on the lane floor (`src/layout_rover.h`).

Done in run 115 (`layouts/rover_cell_v2.json`, `rover.form` `"portal"`, field `lane_floor`), with
what the list did not foresee once the portal's legs, side members and C-arms were modelled:
the pin arms stand 1.11 m from the axis, not 1.20 m (their 0.50 m carriages and link 1 must clear
the legs, which pass them at the 0.10 m position error); the pallet and the rail rack stand beyond
platform b's -Y and +Y ends (platform b's +X side moves 1.15 m out with the lane, so a pallet only
0.40 m further out would stand on it); the arms wait folded under the C-arms and inside the legs;
the plan has no early steps (an early pin-magazine take met the portal driving back).

## Sketch

In the cell, looking along the lane (-Y), at a hold (hold_3 or hold_7):

```
   platform a (deck 0.37)          lane >= 3.8 m              platform b (deck 0.37)
 ______________________ |                                   | ______________________
                        |  |<-------- 3.50 portal -------->|  |
                        |  ||  inner clear 2.97          ||  |
                        |  ||   ____modules 2.382_____    ||  |   [KR 210 module arm, x +2.35]
                        |  ||  |__________o___________|<==C-arm from +X (to the tube)
   pin nests inside --> |  ||   tube axis 1.40-2.10 (1.85)||  |
       [KR 20 pin arm x -1.20]          [bolt arm x +1.00]||  |
 _______________________|__||_____________________________||__|_______________________
                           wheel                       wheel      (track 3.15)
```

From above, in the cell (the frame's crossbeams only beyond the bay's ends):

```
   -Y (bay out)                                                          +Y (tube in)
     ===|=============================================================|===   crossbeam
        |   [ m0 ][ m1 ][ m2 ][ m3 ][ m4 ][ m5 ][ m6 ][ m7 ][ m8 ]   |      2.45 m free
        |                      ^hold_3                   ^hold_7     |
     ===|=============================================================|===
        |<------------- >= 11.2 m between crossbeams --------------->|
```

Over a pile line, looking along the row: the same frame straddles the line, legs 1.575 m
each side of it; the front crossbeam passes over the placed bay (top at most about 2.1 m)
while the carried bay's neck goes into its end; the C-arms withdraw outward after release
and the portal drives on over the placed bay.

```
          ___________________________________   crossbeam (2.45 m free)
         ||                                 ||
         ||   ______placed bay modules____   ||
         ||  |_____________o______________|  ||   axis 1.40-2.10 m
         ||                |                 ||
         ||               pile               ||
      ___||________________|_________________||___ ground
        wheel           (line)             wheel
```
