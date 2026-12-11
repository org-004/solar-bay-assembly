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

At zero errors (`--mix`) the tightest of each shroud: SHROUD_ZERO

## R4: the module-end slot

From `bay/bay_hardware.h` (`RailY`, `ModulePose`, which the layouts place modules by): a bay's first rail stands
0.160 m from its plain end and a module's edge 5 mm beyond it, so the plain end's modules begin 0.165 m from
it; at the neck end the modules end 0.065 m short of the shoulder. Seated, the slot between the two bays'
modules is 0.165 + 0.065 = **0.230 m**, against the **0.21 m** J's cap needs for its two posts (441 R1): it fits,
**20 mm** to spare. 441 read 0.22 m (the 5 mm taken the other way); the scene keeps 441's 0.155 m for the
placed modules' edge, 10 mm nearer the joint than drawn, so its C16 is conservative.

## R5: the landed tree on the envelope's tyre

R5_TABLES

## R6: the cell

With J and F added to the rover's boxes as the scene places them (`shroud_probe.patch`, not landed),
`plan_layout rover_cell_line_q_dock --margins` (the chosen version, v62) finds the shrouds within 50 mm of the
line's tools, and through them: rivet_arm_0a's link 4 151.2 mm into J's floor (step 137, 143.5 s),
rivet_arm_0b's 148.5 mm into J's far wall, nut_arm_0 98 mm into F, the module frame 12.9 mm into F; 108 of the
670 tightest rows are against J or F, on 7 arms. The cell as planned cannot work on a rover that carries its
shrouds; it needs the shrouds clear of the lane or a re-plan (the rover cell's manager).
