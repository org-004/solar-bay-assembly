# The kick of a tack rivet's mandrel break at the module (task 515)

Task 443 set the kick a mandrel's break gives the tacked module at 0 to 5.0 N s (`tack_break_impulse`,
an upper bound from the mandrel's strain energy) over 0.5 to 2.0 ms (`tack_break_time`), both ours.
Line Q_dock (v62) counts 6 faults in 153 modules at look-miss 0, all in the tacked stage; two of them
(`tack_hole_moved`, cause "the hole from the entry to the break") were read as the kick's. This task
searched the published record for the kick, derived what it could, and counted v62 again.

**Result.**

1. **The published record does not narrow the impulse.** No maker, standard, patent or paper found gives
   a figure for the kick at the work, the break's duration or a tool's recoil. The only quantitative
   handle, the tools' declared hand-arm vibration (≤ 2.5 m/s², K 1.5), bounds the impulse at 2.0 to
   6.9 N s depending on two assumptions of ours, so 443's 0 to 5.0 N s stands (basis ours).
2. **The duration is tied to the impulse (derived).** The kick's peak is the break load itself (the
   mandrel's pull goes in microseconds; the nose's push stays until the tool relaxes): 8.8 to 16 kN.
   A triangle with that peak lasts 2 J / F_b: 0 to 1.14 ms, not 0.5 to 2.0 ms independent of J.
3. **The kick causes none of v62's 6 faults.** The two `tack_hole_moved` faults move the same with
   the kick at 0 and at 5.0 N s (replays of their dumped stages). One (bay 5, `_m8`, module 5) is the
   gust's (calm: 0.34 mm against the float's 4.0); the other (bay 8, module 1) is the float's own
   capture push on a module held by two tacks with no retained clamp (11.8 mm with no wind, no
   neighbours and no kick; 0 without the capture forces). The cause label names the window (from the
   tip's entry to the mandrel's break), not the break. The premise that 2 of the 6 are the kick's is
   wrong: the third of the figure is real, and is the gust's and the capture push's.
4. **The kick adds faults only where its peak beats the strap's 11 kN preload.** At R2's upper end
   (5.0 N s, 16 kN, every break) v62 counts 11 in 153 (71.9 per 1,000): 5 more corner lifts, 2 by the
   kick alone, 3 with a gust. Over R2's range with the duration tied to the impulse (a branch-only
   variant) it counts 6 in 153 (39.2 per 1,000), the reference's 6. Drawn apart as the rows are today (`--capture`/`--scale`), R2's
   range counts 27 in 153, an artefact: short durations meet large impulses in peaks to ~100 kN,
   six times the break load.
5. **510's M12 strap removes it.** Its ~35 kN preload is above any break load (16 kN): in this model
   the rail cannot lift at any impulse.

`kick.py` beside this file prints R2's figures (`python3 -I docs/rover-cell-tack-break/kick.py`);
`counts/` holds the counts' text (`count_faults`' own output) and the replays' break terms.

## R1: the published record

Searched 2026-12-11. P = the source gives a figure used here; "none" = it gives no figure for the kick,
the break's duration or the tool's recoil.

| # | Source (page) | What it gives |
|---|---|---|
| 1 | GESIPA G-Bulb 6.4 product page / data sheet 1433928 (gesipa.com; Hoffmann 1433928 repeats it) | Mandrel break load max 16 kN (P); mandrel 4.25 mm. Kick, time: none |
| 2 | SFS listing 1433941, G-Bulb A2/A2 6.4 x 23 (sfs.ch) | Tensile 8,800 N, shear 11,000 N (P). Kick: none |
| 3 | Howmet Huck Auto-Bulb brochure 2023 (howmet.com .../Auto-Bulb_Brochure.pdf) p. 3, p. 7 | p. 3: the pin breaks "close to flush" at the head after the pin locks; p. 7: BV4500-118 battery, 5 lb. Break load, kick: none |
| 4 | Böllhoff/Huck battery tool sheet (media.boellhoff.com huck-battery-tool-en.pdf) p. 1; Huck HG-BV4500 2022 sheet (cdn.shopify.com) | BV4500-118: up to 20 kN, stroke 30 mm, 2.5 kg with 5 Ah (P). Vibration, recoil: none |
| 5 | Makita BV4500-118 instruction manual (manualslib.fr 98416) p. 2 | 20 kN, 30 mm, 2.2-2.5 kg. Its noise and vibration page could not be read (bot wall): none obtained |
| 6 | Makita DRV250 instruction manual (farnell.com datasheets 3317161) p. 2; CEF and Sitebox data sheets | The same 18 V, 20 kN, 30 mm platform: vibration a_h ≤ 2.5 m/s², K 1.5 m/s², EN 62841-1, work mode "installing blind rivet" (P); 2.1-2.4 kg |
| 7 | Avdel Genesis nG2 manual (manualmachine.com copy, secondary) | Vibration < 2.5 m/s², noise < 75 dB(A) (P, as listed by the search index; not opened) |
| 8 | POP ProSet XT1 76001 product page (stanleyengineeredfastening.com); XT1/XT2 manual 07900-09400 §1.8 | Vibration < 2.5 m/s² (product page via search index); the manual PDF could not be fetched: none obtained |
| 9 | Atlas Copco R1005 / R1006 pop riveting tool pages (atlascopco.com) | Vibration < 2.5 m/s² to ISO 20643, 79 dB(A) (P) |
| 10 | GESIPA PowerBird Pro / Bird Pro declaration of conformity (manualslib.de 877394 p. 23, manualslib.fr 359882 p. 9) | EN 62841-1 named; value not retrieved: none obtained |
| 11 | EP 0 330 349 A2 (Avdel, 1989) | Cause of the shock: the piston, freed at the stem's break, hits the cylinder's bottom; small break-stem rivets break at 2.2-5.3 kN; a damping valve decelerates the piston. Shock figure: none |
| 12 | US RE33,958 (Avdel, 1992; of US 4,924,691) | The same mechanism and remedy. Figure: none |
| 13 | US 3,457,763 (1969) | Resilient shock-absorbing rings in a blind rivet tool. Figure: none |
| 14 | CA 1,209,383 | Exhaust muffling (noise only). Figure: none |
| 15 | US 7,313,851 B2 (443's source) | The set's reaction on the anvil, inside the tool. Figure: none |
| 16 | US 7,331,205 B2 (rivet monitoring), US 7,055,393 (pressure transducer), US 5,666,710 / 5,661,887 (set verification), US 7,024,746 / 7,536,764 | Break load measured from the tool's pressure or a strain gauge; break load limits; break detected on the force-time record. Kick at the work, time: none |
| 17 | TWI member showcase, Huck BobTail | A lockbolt with no pin break "removes installation shock" (qualitative). Figure: none |
| 18 | FEA modelling of setting and testing aluminium blind rivets, J. Mater. Process. Technol. (2004, S0924013604005710); Numerical simulation of riveting using blind rivet, Aviation 10 (2006), 10.1080/16487788.2006.9635928; blind rivet nut simulation (academia.edu 180995960) | Quasi-static force-stroke curves to the break. Dynamics at the break: none |
| 19 | "The effects of rivet guns on hand-arm vibration" (Int. J. Ind. Ergon., researchgate 222159586); LSU thesis on aircraft riveting tools (honsatools.com) | Percussive rivet hammers (up to 1.82 g); not pull-type: none for this tool |
| 20 | ISO 28927 series (part 10 percussive riveting hammers; part 13 fastener driving tools, ANSI preview) | No part covers pull-type blind riveting tools; they declare under EN 62841-1 or ISO 20643: none |
| 21 | DIBt ETA-13/0255 (G-Bulb, Bulb-Tite) | Static and quasi-static strengths only: none |
| 22 | SCHUNK AGE-F-XY-063-1 data (443's source) | Compensates X and Y only (±4 mm, 12-25 N); along the rivet it is rigid (D from P) |

No maker of the five named (Howmet/Huck, GESIPA, Stanley/Avdel/POP, Böllhoff, Makita for Huck) publishes
a recoil or reaction figure, a break duration or a shock emission value; no paper found measures the
tool's or the work's acceleration at the break.

## R2: the mechanics and the ranges

`kick.py` prints every figure below.

**Where the energy goes.** At 16 kN the 4.25 mm mandrel stores 1.80 J over 40 mm (D). The part below
the break (the pintail in the jaws, ~1.26 J) stays in the tool: it throws the jaws and pintail back
and rings in the tool. The part left in the sleeve (~0.54 J over ~12 mm) and the stack's own squeeze
relax inside the joint and carry no net momentum. The tool's frame and drive store an unknown share
(443 took it equal to the mandrel's). The module takes kinetic energy J²/2m only above the strap's
preload: a rail held down at 11 kN takes almost none; at the upper end 0.49 N s of the 5.0 is above
it (D).

**The momentum.** Before the break the module carries the nose's push up and the mandrel's pull down,
equal. The pull goes in microseconds; the push decays only as the tool's frame relaxes. So:

- the kick's **peak is the break load** F_b, 8.8 kN (the sleeve's tensile, under which the bulb forms;
  D from P) to 16 kN (P);
- its **impulse is the tool's recoil momentum**, J = F_b / ω with ω the tool's axial mode against the
  work; 5.0 N s needs a mode of 509 Hz at 16 kN, 1.0 N s one of 2.5 kHz. No maker publishes it.
- **The float and the twin head do not decouple the module.** The AGE-F-XY floats across only and is
  rigid along the rivet; the KR 10's own mode (tens of Hz) is slower than the break (< 2 ms), so it
  neither carries nor absorbs the kick. Mass rigid behind the nose lowers ω and can only raise J (D).

**The vibration bound.** A hand-held tool kicked to Δv = J/m and stopped by the hand over τ, one
break each cycle T, weighted Wh (ISO 5349-1), reads at most 2.5 + 1.5 m/s² if the declared value holds.
That bounds J at 2.0 N s (τ 50 ms, T 2 s) to 6.9 N s (τ 5 ms, T 10 s): below 5.0 only on τ and T of
ours that the declarations do not state. **It does not narrow 443's range on the published record.**

| Row | Range | Middle | Basis |
|---|---|---|---|
| `tack_break_impulse` | 0 to 5.0 N s | 2.5 | ours (upper end derived, 443); the record cannot narrow it |
| `tack_break_time` | 0 to 1.14 ms (2 J / F_b over J 0-5.0, F_b 8.8-16 kN) | 0.57 | derived (peak published, impulse ours); 443's 0.5-2.0 ms was ours |
| upper end | 5.0 N s over 0.625 ms (peak 16 kN) | | derived |

443's independent draws reach a 20 kN peak (5.0 N s over 0.5 ms), above the 16 kN break; most of its
pairs have a peak far below F_b, under the 11 kN preload, where the model's rail never lifts.

## R3: the counts

Each command is `bazel run --config=opt //physics:count_faults -- rover_cell_line_q_dock --slots 7.1x13.5
--look-miss 0 --modules 153` followed by the settings below (run at `--threads 4`, which the record does
not depend on), one at a time, on `main` at `a084b8f9` (the branch's base; its first three counts with
`main`'s `count_faults` unchanged). The tied range ran on this branch at `dfb9d1ec`, `main` plus the
variant in `physics/fault_tack.cc` (unset, it changes nothing). 95 % intervals are exact (Clopper-Pearson).

| Setting | Added to the command | Faults in 153 | Per 1,000 (95 %) | By kind | By cause (largest term) |
|---|---|---|---|---|---|
| Reference (today's middles) | none | 6 | 39.2 (14.5-83.4) | corner lift 4, hole moved 2 | gust 4; "entry to break" window 2 |
| R2's range, drawn apart (as R3 asks) | `--capture tack_break_time=0.57 --scale tack_break_time=0.76` | 27 | 176.5 (119.6-246.3) | corner lift 17, pulled 8, hole moved 2 | without wind, tip's push 11; without wind, captures/breaks/neighbours 8; gust 6; window 2 |
| R2's range, time = 2 J / F_b (physical) | environment `SBA_515_BREAK_PEAK_KN=8.8,16` (branch `dfb9d1ec`) | 6 | 39.2 (14.5-83.4) | corner lift 4, hole moved 2 | gust 4; window 2 |
| R2's upper end (5.0 N s, 0.625 ms, 16 kN) | `--capture tack_break_impulse=5.0 --fix tack_break_impulse=0 --capture tack_break_time=0.625 --fix tack_break_time=0` | 11 | 71.9 (36.4-125.0) | corner lift 9, hole moved 2 | gust 9; window 2 |

The drawn-apart range is not R2's physics: the rows draw the time apart from the impulse, so a 5 N s
kick meets a 0.1 ms floor in a 100 kN peak (the break is at most 16 kN); its 21 extra faults come from
those pairs. Tied through the break load, the same range adds none.

**The tacked-stage faults' break terms** (`counts/break_terms_ref_upper.txt`): each fault's figure
replayed (`tack_stage_replay`, its stage dumped by `SBA_TACK_DUMP`) with its breaks as counted and with
none.

| Count | Fault (bay, layout, module) | With breaks | No breaks | Break term |
|---|---|---|---|---|
| reference | corner lift 4, Q_dock, 1 / 4, Q_dock, 4 / 5, `_m8`, 5 / 8, Q_dock, 1 | 1.561 / 1.826 / 7.343 / 1.567 mm | the same | 0 |
| reference | hole moved 5, `_m8`, 5 / 8, Q_dock, 1 | 6.345 / 11.137 mm (fault holes 5.19, 11.14) | the same | 0 |
| upper end | the reference's 6 | the same | the same | 0 (±0.001) |
| upper end | corner lift 0, Q_dock, 2 / 6, Q_dock, 6 / 8, Q_dock, 2 / 11, `_m8`, 2 / 15, `_m8`, 2 | 1.675 / 23.432 / 6.430 / 1.500 / 3.585 mm | 0 | all of it; calm, the kick alone lifts 0.698 and 0.805 mm (0, 2 and 15, 2) past the 0.67 gate |

The tied range's 6 faults are the reference's, at the same figures (11.1371 mm against 11.1367).

## R4: proposed rows (text only, not applied)

`disturbances.csv`:

```
tack_break_impulse,"Tacked stage: the upward impulse into the rail at a rivet as its mandrel breaks: the tool's recoil momentum, J = F_b / omega (each finish rivet of the module, and the neighbours' on the rail it shares), about its capture (0-5.0 N s)",operation,N s,uniform,2.5,tack:break,ours,"Task 515 (docs/rover-cell-tack-break/): no maker, standard, patent or paper publishes the kick at the work or a tool's recoil; the tools' declared vibration (Makita DRV250 a_h <= 2.5 m/s2, K 1.5, EN 62841-1) bounds it at 2.0-6.9 N s on a hand's stop and a test's cycle of ours; 443's upper bound sqrt(2 m U) = 5.0 N s stands"
tack_break_time,"Tacked stage: how long the break's kick lasts (a triangle; its peak 2 x impulse / time, the break load F_b), about its capture (0-1.14 ms)",operation,ms,uniform,0.57,tack:break,derived,"Task 515: the kick's peak is the break load (the mandrel's pull goes in microseconds, the nose's push stays): GESIPA G-Bulb 6.4 max 16 kN (gesipa.com 1433928), at least the sleeve's 8.8 kN tensile (SFS 1433941); 2 J / F_b over J 0-5.0 N s. Drawn apart from the impulse; tying the two (draw F_b, time = 2 J / F_b) is a model change"
```

`captures.csv`:

```
tack_break_impulse,2.5,N s,ours,The middle of 0-5.0 N s (row tack_break_impulse; task 515: the record does not narrow it)
tack_break_time,0.57,ms,derived,The middle of 0-1.14 ms: 2 J / F_b (row tack_break_time; task 515)
```

The causes: `fault_tack.cc` labels a `tack_hole_moved` past the float's travel "the hole from the entry
to the break" whatever moved it. A later task could split its term into wind, capture push, neighbours
and breaks, as the corner lift does (with and without wind).

## The tacked stage's tightest margins

`kick.py` prints them from the counts. The hole's movement against the rivet's capture at the break
(the float's travel, 4.0 mm, from the tip's entry to the break) is the tightest: 11.1367 mm in the
reference (bay 8, Q_dock, module 1, hole 7; room -7.14, the fault above), unchanged at every kick.
Before the entry, the hole at the tip: 0.6636 of 1.4 mm (room 0.736; bay 9, `_m8`, module 5, hole 22);
along the joint 2.0513 of 3.65 mm (room 1.599); the pull 137.3 of 1,000 N in the reference, 468.8 at the
upper end.

## R5: design changes that remove the kick at the module

| Change | Effect on the kick at the module | Cost a module | Basis |
|---|---|---|---|
| Strap preload above the peak: 510's M12 strap at 84 N m, ~35 kN (T / 0.2 d) | The rail never lifts under a 16 kN peak: the kick goes to the tube through the strap, at any impulse | none beyond 510's | derived (nut factor 0.2 handbook, ours) |
| Recoil-damped tool (EP 0 330 349, RE33,958) | Damps the piston inside the tool after the break; the nose's push at the instant of the break is still F_b, and a slower relaxing drive can raise J. Does not remove it | n/a | derived |
| Break-load control | F_b is the mandrel's notch, not the tool's; a tool force below it does not set the rivet. Not available | n/a | derived from P |
| A nose or foot holding the sleeve or rail | Reacts the nose's push into the same rail beside the rivet: the same kick | n/a | derived |
| Finish rivets set before the module arm lets go (no tacked stage) | Removes the stage, the kick with it, and the 4 wind and 1 capture faults | the arm held through two finish sets, ~3.0 s each (rivet start-to-start E, ours): +3 to 6 s against 16.48 s and the 18.0 s gate; 0 kg | ours |

## R6: the bench test that would measure it

- Fixture: a rail on a tube stub with its strap at its preload (today's M8 17.6 N m, then 510's M12
  84 N m), one module's flange and clip on two tacks; the BV4500-118 with its nose 99-3305 on the
  AGE-F-XY float on a stiff stand (or on the KR 10).
- Sensors: a piezo load washer under the strap or between rail and tube (≥ 50 kHz bandwidth); a shock
  accelerometer on the rail at the rivet and one on the tool (≥ 10 kHz); a 20,000 frame/s camera on
  the clip's edge.
- Sets: 30 ABP-4U8 at the minimum grip and 30 at the maximum (60).
- It decides: J at the rail (∫F dt), the peak and its duration, and whether the rail lifts; with J's
  95th percentile it replaces 443's bound. It matters only where the strap's preload is below the
  break load (today's M8 strap).
