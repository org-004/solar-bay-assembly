**Withdrawn 2026-12-11 (owner).** The owner decided that the field rover carries no sun shrouds, as the cell
carries no canopy: the joint is assumed readable, and only a bench test (the owner's) reopens it
(`directives/objectives.md`, Program 3). Task 523 took J and F off the rover, the scene and the envelope
(`docs/field-placement-without-shrouds/`). This note stays as the record of what was tried; its code is in git
(`cdf40043`) and its sweeps under `field_placement/records/rover486/`.

# The envelope's rover in the field scene: the shrouds J and F, the PRO S, the 1.29 m body, 215 kN/m (task 486)

Task 486 makes the field placement scene's rover the envelope's (C13) and puts on it the program's adopted
sun fix: task 441's shrouds J (at the joint) and F (at the far saddle) and the Mech-Eye PRO S for P1's
snapshot. What changed in `interfaces/` and its effect on each program: `interfaces/README.md`, Changes,
task 486.

## R1: the body and the tyre

`kSceneBodyWidth` (1.40 m) is gone: the scene reads the envelope's `width`, 1.29 m
(`field_placement/rover_machine.cc`). The design tyre `kTyreStiffness` is 215 kN/m, the envelope's AF302 with
the 728 mm wheel (`placement_model.h`; `placement_sweep`'s default `--tyre-k`). The envelope's
`tyre_section_width_max` is the AF302's 0.192 m in service (379's maker data), not the 6.50-10's 0.180 m: on
the 1.10 m track its outer wall stands 1.0 mm a side beyond the 1.29 m body.

`placement_sweep --mix` (zero errors, the entry driven, a bay over the mix), each change alone and both:

| scene | 9 | 8 | **mix** |
|---|---|---|---|
| `main` before (1.40 m, 300 kN/m, the Zivid's 0.30 s) | | | **11.633 s** |
| the body alone (1.29 m, 300 kN/m) | 11.931 | 11.820 | **11.875 s** |
| the tyre alone (1.40 m, 215 kN/m) | 12.136 | 11.656 | **11.896 s** |
| both (1.29 m, 215 kN/m; no shrouds, the Zivid) | | | **11.910 s** |
| both, the PRO S's 0.6 s capture, no shrouds | | | 11.887 s |
| **landed: both, J and F on the carriage, the skirts' 0.45 s and the PRO S** | 12.365 | 11.785 | **12.075 s** |

The figures without the shrouds come from the same binary with `--shrouds off` (and `--p1-capture 0.3`
for the Zivid's snapshot); the body alone and the tyre alone from builds with one change each.

## R2: the drive re-sized

The drive is re-sized, not the start accepted lower: `docs/rover-drive/envelope486.py` (its output
`envelope486_output.txt`; `--check` holds the envelope to it) carries 379's sizing to the rover with 434's eyes
(12.5 kg), J (38.8), F (18.8) and the PRO S over the Zivid (0.6): 70.7 kg on 379's rover.

| | before | after |
|---|---|---|
| rover everything counted / laden with the 9 | 2,457.5 / 2,867.8 kg | **2,533.9 / 2,946.3 kg** |
| force to start up 15 % at 1.0 m/s^2 | 9,227 N (gives 0.900 m/s^2 on the new rover) | **9,520 N** |
| motor torque continuous / peak (S1 18.5, 1.5x 27.75 N m) | 10.7 / 15.5 | 11.0 / 15.9 N m: fits |
| power peak / continuous | 21,710 / 14,991 W | 22,401 / 15,469 W |
| drive, battery | 193.5 kg, 16 strings 237.4 kg | 197.6 kg, 17 strings 251.5 kg (a shift 11.66 of 13.96 kWh) |
| gate: a rover <= 2,600 kg without its bay | margin 142.5 kg | **margin 66.1 kg** |

`tools/video/transport.py --check` passes at the new mass; `docs/transport/transport.json` is re-made.

## R3: the shrouds and the PRO S in the scene

- `interfaces/rover_envelope.json`: `shroud_joint_mass` 38.8 kg, `shroud_far_mass` 18.8 kg,
  `shroud_added_mass` 57.6 kg, `shroud_close_time` 0.45 s (441, ours); `snapshot_camera` the Mech-Eye PRO S,
  1.6 kg, `capture_time` 0.6 s, `light_rating` 80,000 lx (pub); each with its basis.
- J and F are bodies on the carriage (`field_placement/shrouds.h`): 441's 21 parts of J and 7 of F as boxes in
  the carriage's frame, each shroud's mass spread over its parts, the carriage's servos given their inertia.
- C16 (`shroud_clearance.h`): every 10 ms each rigid part against piles A, B and C, the saddles, the placed bay's
  end or the drive, 50 mm while the rover or the bay moves and 15 mm still; `WithinLimits` rows `c16_shroud_j`
  and `c16_shroud_f`, so a shroud's breach fails the placement and the count counts it.
- P1 waits for J's skirts and tray (0.45 s) and takes the PRO S's 0.6 s capture.
- `placement_sweep --mix` prints the rover without its bay, the envelope's `mass_counted` 2,533.9 kg, against
  2,600 kg: pass, margin 66.1 kg.

At zero errors (`--mix`, the entry driven) the tightest of each shroud, against 50 mm moving:

| bay | J | F | in the entry's motion (R7): J, F; the carriage's sway then |
|---|---|---|---|
| 9 | 55.7 mm, J's cap to the placed modules, P7.2 | 57.7 mm, F's floor ledge (aisle side) to saddle B, P7.1 | 168.9 mm (end wall to the placed tube), 84.0 mm (floor ledge to saddle B); across -0.1 / -0.1, along -0.3 / -0.7 mm |
| 8 | 56.8 mm, J's slot plate (far side) to the placed modules, P7.1 | 57.0 mm, F's floor ledge (aisle side) to saddle B, P7.1 | 169.5 mm, 76.1 mm; across 0.1 / -0.4, along -0.2 / -0.7 mm |
| 9 onto the drive (`--onto drive --baseline`) | 57.2 mm, J's end wall to the drive's adapter, P7.2 | 56.7 mm, F's floor ledge to saddle B, P3.0 | 168.3 mm, 84.1 mm |
| 9 at 150 kN/m (`--baseline --tyre-k 150`) | 55.8 mm, P7.2 | 57.0 mm, P7.1 | 168.5 mm, 87.1 mm |

So no shroud breaks C16 on the geometry every draw shares: the landing goes ahead (R5). But each clears
50 mm by 5.7-7.7 mm there, and the draws' errors take more than that (below).

## R4: the module-end slot

From `bay/bay_hardware.h` (`RailY`, `ModulePose`, which the layouts place modules by): a bay's first rail stands
0.160 m from its plain end and a module's edge 5 mm beyond it, so the plain end's modules begin 0.165 m from
it; at the neck end the modules end 0.065 m short of the shoulder. Seated, the slot between the two bays'
modules is 0.165 + 0.065 = **0.230 m**, against the **0.21 m** J's cap needs for its two posts (441 R1): it fits,
**20 mm** to spare. 441 read 0.22 m (the 5 mm taken the other way); the scene keeps 441's 0.155 m for the
placed modules' edge, 10 mm nearer the joint than drawn, so its C16 is conservative.

## R5: the landed tree on the envelope's tyre

### The count (`fault_count --bays 500`, seed 1, the first 500 bays of each type)

`field_placement/records/fault_count.txt` (counted again on the tree merged with task 501's: the record
byte for byte the same), paired bay by bay with 414's record (`8b08602d`) over the same 1,000
bays (`pair.py`, its output `pair_output.md` with every changed verdict):

| type | bays | 414 (before) faults | per 1,000 | **486 (after)** faults | **per 1,000** |
|---|---|---|---|---|---|
| 9 | 500 | 106 | 212.0 | 492 | **984.0** |
| 8 | 500 | 7 | 14.0 | 490 | **980.0** |
| mix | 1,000 | 113 | 113.0 | 982 | **982.0** |

| kind | 9 before | 9 after | 8 before | 8 after |
|---|---|---|---|---|
| clearance (C16; after: the shrouds' J 890 bays, F 773, the entry's own 2) | 0.0 | 984.0 | 0.0 | 980.0 |
| force limit | 160.0 | 12.0 | 2.0 | 0.0 |
| not inserted | 106.0 | 10.0 | 10.0 | 6.0 |
| not fastened | 12.0 | 2.0 | 4.0 | 4.0 |
| controller stopped | 0.0 | 2.0 | 0.0 | 0.0 |

871 verdicts changed: 870 from ok to a fault, 1 from a fault to ok. 970 of the 982 are recovered (the bay
placed and fastened, a limit passed); 12 need a person (1.2 %; 414's same bays: 66, 6.6 %).

Where the shrouds break C16 (the phase of each bay's breach): J in the entry 550 (its P1 tray and skirts close
at the rover's stopped pose, before P2 takes out the stop's error, and meet the placed bay or the drive's
adapter; 110 of the first 200 bays in contact), P2.0 159, P7.2 126, P7.1 31, P6.1 22; F at P2.0 285, P7.1 283,
P3.0 106, P6.1 80, P5.1 19 (its floor ledge to saddle B). The bays that breach drew no spread far out (mean
quantile 0.50-0.52 against all bays' 0.50): it is the common error, not the tail.

The same simulations judged without the shrouds' two rows (a first run whose record held 17 limit rows, so
dropped them; `records/rover486/fault_count_without_shroud_rows.txt`): **18 per 1,000** (9: 26.0, 8: 10.0),
against 414's 113.0 on the same bays. On the envelope's rover the joint's own faults fall by five sixths;
which of the changes (body, tyre, the shrouds' mass, P1's 1.05 s still) does it was not separated.

### The sweeps (100 draws each, seed 1)

`field_placement/records/rover486/` (each opens with its command), beside 464's `records/neck_default/` (the
same commands on `main` before, the 1.40 m rover without shrouds); `table.py` writes this table:

| sweep | within before | within after | median s before | after | faults after (draws) | three tightest margins after |
|---|---|---|---|---|---|---|
| `9_150` | 70/100 | **1/100** | 14.338 | 14.617 | C16 shroud J 98; C16 shroud F 65 | C16 shroud J (joint) in contact (d64); C16 shroud F (far saddle) in contact (d25); C16 to placed bay or drive 50.1 mm (d47) |
| `8_150` | 100/100 | **2/100** | 13.868 | 14.839 | C16 shroud J 93; C16 shroud F 88 | C16 shroud J (joint) in contact (d64); C16 shroud F (far saddle) in contact (d32); C16 to placed bay or drive 52.7 mm (d88) |
| `9_200` | 100/100 | **1/100** | 13.438 | 13.440 | C16 shroud J 99; C16 shroud F 69 | C16 shroud J (joint) in contact (d29); C16 shroud F (far saddle) 891 % of its C16 (d2); C16 to placed bay or drive 50.3 mm (d88) |
| `8_200` | 100/100 | **3/100** | 12.406 | 12.632 | C16 shroud J 90; C16 shroud F 87 | C16 shroud J (joint) in contact (d64); C16 shroud F (far saddle) in contact (d2); cradle Z3 force 2889 / 3000 (d34) |
| `9_300` | 100/100 | **1/100** | 12.727 | 12.303 | C16 shroud J 99; C16 shroud F 65 | C16 shroud J (joint) in contact (d29); C16 shroud F (far saddle) in contact (d2); C16 to placed bay or drive 50.0 mm (d88) |
| `8_300` | 100/100 | **4/100** | 11.597 | 11.919 | C16 shroud F 88; C16 shroud J 90 | C16 shroud F (far saddle) in contact (d27); C16 shroud J (joint) in contact (d33); cradle Z3 force 2937 / 3000 (d39) |
| `9_400` | 100/100 | **2/100** | 12.207 | 12.083 | C16 shroud J 98; C16 shroud F 62 | C16 shroud J (joint) in contact (d4); C16 shroud F (far saddle) in contact (d2); C16 to placed bay or drive 51.5 mm (d47) |
| `8_400` | 100/100 | **3/100** | 11.722 | 11.783 | C16 shroud F 87; C16 shroud J 90; cradle Z3 force 7 | C16 shroud F (far saddle) in contact (d27); C16 shroud J (joint) in contact (d4); cradle Z3 force 3036 / 3000 (d4) |
| `9_500` | 100/100 | **2/100** | 11.571 | 11.905 | C16 shroud J 98; C16 shroud F 61; net axial joint force 4 | C16 shroud J (joint) in contact (d4); C16 shroud F (far saddle) in contact (d2); net axial joint force 4998 / 1500 (d33) |
| `8_500` | 100/100 | **3/100** | 10.954 | 11.641 | C16 shroud F 87; C16 shroud J 90; cradle Z3 force 11 | C16 shroud F (far saddle) in contact (d27); C16 shroud J (joint) in contact (d27); cradle Z3 force 3085 / 3000 (d39) |
| `9_215` | 100/100 | **1/100** | 13.312 | 13.233 | C16 shroud J 99; C16 shroud F 68 | C16 shroud J (joint) in contact (d0); C16 shroud F (far saddle) 971 % of its C16 (d2); C16 to placed bay or drive 50.1 mm (d88) |
| `8_215` | 100/100 | **3/100** | 12.226 | 12.553 | C16 shroud F 89; C16 shroud J 90 | C16 shroud F (far saddle) in contact (d27); C16 shroud J (joint) in contact (d93); cradle Z3 force 2888 / 3000 (d34) |
| `9_drive_215` | 50/100 | **1/100** | 12.778 | 12.695 | C16 shroud J 70; C16 shroud F 96; net axial joint force 1; insert: jammed on the neck 5; inserted 13; latch: not engaged 3 | C16 shroud J (joint) in contact (d64); C16 shroud F (far saddle) in contact (d14); net axial joint force 4850 / 1500 (d38) |
| `8_drive_215` | 92/100 | **4/100** | 11.778 | 12.251 | C16 shroud J 58; C16 shroud F 94; inserted 1 | C16 shroud J (joint) in contact (d37); C16 shroud F (far saddle) in contact (d4); drive travel 0.3705 / 0.4 (d94) |
| `9_drive_300` | 83/100 | **1/100** | 12.217 | 11.710 | C16 shroud F 96; C16 shroud J 68; net axial joint force 1; insert: jammed on the neck 6; inserted 7 | C16 shroud F (far saddle) in contact (d18); C16 shroud J (joint) in contact (d0); net axial joint force 2006 / 1500 (d72) |
| `8_drive_300` | 91/100 | **2/100** | 11.088 | 12.777 | C16 shroud F 96; C16 shroud J 62; inserted 3 | C16 shroud F (far saddle) in contact (d14); C16 shroud J (joint) in contact (d0); drive travel 0.3708 / 0.4 (d94) |

Onto a placed bay every sweep counts 100 of 100 draws (onto the drive 79-99), but only 1-4 of 100 are within every limit: the shrouds'
C16 fails in nearly every draw, J in 58-99 and F in 61-96, and in most a part meets its obstacle. The sweeps'
draws are the design case's ranges (`SampleDraw`), wider than the count's spreads. Beside the shrouds: the 8 at
400 and 500 kN/m now passes its cradle Z3's 3 kN in 7 and 11 draws (3,036 and 3,085 N; 100/100 before, the
shrouds' 18.8-38.8 kg on the carriage); onto the drive the joint's own faults fall (the 9 at 215: 49 draws
failing a gate before, 21 after; at 300: 16 before, 13 after). Medians with the entry move by -0.4 to +1.7 s.

Each failing gate's draw (`failures:`) and the shrouds' tightest moment over each sweep:
and its cause (draw(gate)), the shrouds' tightest moment over the draws:

- `9_150`: none failed
  - C16 shroud J (joint) in contact (d64)
  - C16 shroud F (far saddle) in contact (d25)

- `8_150`: none failed
  - C16 shroud J (joint) in contact (d64)
  - C16 shroud F (far saddle) in contact (d32)

- `9_200`: none failed
  - C16 shroud J (joint) in contact (d29)
  - C16 shroud F (far saddle) 891 % of its C16 (d2)

- `8_200`: none failed
  - C16 shroud J (joint) in contact (d64)
  - C16 shroud F (far saddle) in contact (d2)

- `9_300`: none failed
  - C16 shroud J (joint) in contact (d29)
  - C16 shroud F (far saddle) in contact (d2)

- `8_300`: none failed
  - C16 shroud F (far saddle) in contact (d27)
  - C16 shroud J (joint) in contact (d33)

- `9_400`: none failed
  - C16 shroud J (joint) in contact (d4)
  - C16 shroud F (far saddle) in contact (d2)

- `8_400`: none failed
  - C16 shroud F (far saddle) in contact (d27)
  - C16 shroud J (joint) in contact (d4)

- `9_500`: none failed
  - C16 shroud J (joint) in contact (d4)
  - C16 shroud F (far saddle) in contact (d2)

- `8_500`: none failed
  - C16 shroud F (far saddle) in contact (d27)
  - C16 shroud J (joint) in contact (d27)

- `9_215`: none failed
  - C16 shroud J (joint) in contact (d0)
  - C16 shroud F (far saddle) 971 % of its C16 (d2)

- `8_215`: none failed
  - C16 shroud F (far saddle) in contact (d27)
  - C16 shroud J (joint) in contact (d93)

- `9_drive_215`: 4(insert: jammed on the neck) 6(insert: jammed on the neck) 7(inserted) 14(inserted) 22(insert: jammed on the neck) 31(inserted) 32(insert: jammed on the neck) 36(inserted) 37(latch: not engaged) 39(inserted) 41(inserted) 42(latch: not engaged) 54(inserted) 57(inserted) 64(latch: not engaged) 67(inserted) 72(inserted) 74(inserted) 75(inserted) 79(inserted) 94(insert: jammed on the neck)
  - C16 shroud J (joint) in contact (d64)
  - C16 shroud F (far saddle) in contact (d14)

- `8_drive_215`: 6(inserted)
  - C16 shroud J (joint) in contact (d37)
  - C16 shroud F (far saddle) in contact (d4)

- `9_drive_300`: 6(insert: jammed on the neck) 10(inserted) 24(insert: jammed on the neck) 25(insert: jammed on the neck) 32(insert: jammed on the neck) 55(insert: jammed on the neck) 67(inserted) 71(inserted) 72(inserted) 74(inserted) 89(inserted) 90(inserted) 97(insert: jammed on the neck)
  - C16 shroud F (far saddle) in contact (d18)
  - C16 shroud J (joint) in contact (d0)

- `8_drive_300`: 32(inserted) 55(inserted) 61(inserted)
  - C16 shroud F (far saddle) in contact (d14)
  - C16 shroud J (joint) in contact (d0)

## R6: the cell

With J and F added to the rover's boxes as the scene places them (`shroud_probe.patch`, not landed),
`plan_layout <layout> --margins` reads the chosen version's plan. The shrouds come within 50 mm of the line's
tools, and pass through them:

- **v67, `rover_cell_line_q_strap`**, chosen on `main` as this task landed (`cell_probe_margins_v67.csv`):
  - rivet_arm_0a's link 4 runs 151.1 mm into J's floor (step 277, 246.1 s);
  - rivet_arm_0b's link 4 runs 148.4 mm into J's far wall;
  - nut_arm_1's M12 nutrunner runs 148.3 mm into J's far wall;
  - the rivet tools run 64.0 mm into F's boom;
  - 113 of the 684 tightest rows are against J or F, on 7 arms.
- **v65, `rover_cell_line_q_shaded_dock_seat_rails_hover`**, chosen on `main` while this task ran
  (`cell_probe_margins_v65.csv`):
  - rivet_arm_0a's link 4 runs 151.4 mm into J's floor (step 277, 245.1 s);
  - rivet_arm_0b's link 4 runs 148.6 mm into J's far wall;
  - nut_arm_0 runs 98.1 mm into F's far wall;
  - nut_arm_1's nutrunner runs 85.1 mm into J's far wall;
  - 113 of the 684 tightest rows are against J or F, on 7 arms.
- **v62, `rover_cell_line_q_dock`**, chosen when the task began (`cell_probe_margins_v62.csv`):
  - rivet_arm_0a runs 151.2 mm into J's floor;
  - the nut arm runs 98 mm into F;
  - the module frame runs 12.9 mm into F;
  - 108 of the 670 tightest rows are against J or F.

The cell as planned cannot work on a rover that carries its shrouds. It needs the shrouds clear of the lane
(folded or swung away while the cell works, not designed) or a re-plan. This is reported for the rover cell's
manager, not repaired here.

## R7: the shrouds in the entry's motion, with the sway

`placement_sweep` prints, after each placement's shroud line, each shroud's least C16 while the rover drives in
(50 mm) and the carriage's offset then in the rover's frame since the entry began (the bay's sway on the masts;
up includes the masts' planned 129 mm lowering). At zero errors: the 9, J 168.9 mm, F 84.0 mm; the 8, J 169.5 mm,
F 76.1 mm; across and along within 1 mm. The entry's motion is not where the shrouds fail. Their tightest moments
come later: the entry's settle, once J's P1 parts are out (15 mm still), then P2, P6 and P7.

## R8: the two cases 464 left below 100/100, each failing draw's cause

`records/rover486/r8_9_150.txt` and `r8_9_drive_215.txt` (`--each`, 2 threads; each draw's gate and its
`draw N shrouds:` line); `r8.py` lists every failing draw and counts the causes (`r8_output.md`). The tightest
moment of each shroud is counted, and a draw can fail on both:

| cause | 9 at 150 kN/m (99 of 100 fail) | 9 onto the drive at 215 (98 of 100 fail) |
|---|---|---|
| F's floor ledge to saddle B | 65 | 96 |
| J's cap to the placed modules | 33 | - |
| J's P1 tray or skirts to the placed modules or tube (15 mm, still) | 59 | 19 (the tray's end wall to the drive's adapter) |
| J's end wall to the placed tube / the drive's adapter | 6 | 49 |
| gate: inserted / jammed on the neck / latch not engaged | 0 | 13 / 5 / 3 |

464's failing draws were the joint's: the 9 at 150, 25 over the net axial force and 8 not inserted. Now none
of those fail, and every failing draw fails on a shroud. Onto the drive at 215, the joint's gates fail 21 draws,
against 49 before.
