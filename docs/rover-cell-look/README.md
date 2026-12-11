# The rover cell as it would be built

The layout viewer (`//layout:viewer_layout`) now draws the platforms as built, in place of
the checked boxes (`layout/view_platform.h`). This changes only the drawing. The model, its
checks and every figure stay the same, and `--plain` brings back the old boxes.

| Picture | What |
|---|---|
| `0-before.png` | The chosen line (v67, `rover_cell_line_q_strap`) as drawn before, or with `--plain`: flat racks (wood deck, blue members), grey pedestal boxes |
| `1-overview.png` | The same view as built: steel skids, pedestals, presenters, rail magazines, controls stands |
| `2-pedestals-magazine.png` | Platform a: pedestals, rail magazine lanes, controls stand from inside |
| `3-controls-b.png` | Platform b's controls stand from the pad: doors out, e-stop and stack light at the end away from module_arm_b |
| `4-presenters.png` | Rivet presenters: grey boxes bolted to the skid |

What is drawn, from the mass rows (`rover_cell/mass/rows.csv`) and runs 325/344/381:

- **Skid:** W14x26 runners on shim packs, with sled-nosed ends and padeyes; a pair of cross
  members under each pedestal (W14x30 / W8x10 / W6x9 for KR 210 / 20 / 10), W12x26 end
  headers, W6x9 grating supports at spans over 1.2 m; flush aluminium bar grating, L3x3 edge
  angles (the lane's in yellow), six levelling jacks, a gravel pad.
- **Pedestals:** SHS 550 / 250 / 100, base and top plates, gussets, anchor bolts.
- **Rivet presenters:** grey boxes bolted to the skid, in their checked boxes.
- **Rail magazine:** each lane a box in the stock's colour, walls hiding the rails, open at
  the top. As the layout assumes, it keeps the top rail at the stock's pick place; how it
  does so is not modelled.
- **Controls:** a stand per platform with the rows' controllers and enclosures, doors facing
  out over the edge, and an e-stop and stack light at the end away from the platform's module
  arm. No cables, trays or site feeder are drawn.

## What is not checked, and how it was checked

Only the controls stands stand outside every checked box. `viewer_layout <name>
--unchecked-items` prints them as layout items. To check them:

1. Add the items to a copy of the layout and of its `_m8` twin.
2. Copy the plan, changing it to the copies' sha256s.
3. Run `plan_layout <copy> --margins`.

The committed plan is not changed.

- **Held line** (`rover_cell_line_q_shaded_dock_seat_rails_hover_held`):
  - Stand b's first place (y -2.95 to -1.81 m, on the outer edge) was hit by module_arm_b's
    gripper plate, 16.6 mm inside it at 244.77 s, while reaching for the pallet's -y end.
  - Stand b now stands narrower (1.0 m), at y -3.01 to -2.01 m and 0.20 m in from the edge.
    Candidates at 0.20, 0.30 and 0.40 m in were all clear.
  - With both stands, every new item is clear: none appears among the plan's 20 tightest rows
    (0.0531 to 0.0538 m), which are the plan's own.
- **Chosen line v67** (`rover_cell_line_q_strap`): both stands are clear. The 20 tightest rows (0.0530 to
  0.0537 m) are the same, row for row, as the plan run without them.

Make a picture (an X display on :7, as `tools/video/shot_viewer.sh` says):

    tools/video/shot_viewer.sh //layout:viewer_layout out.png 1600x1000 \
        rover_cell_line_q_strap --state finished \
        --lookat 0,-0.5,1.0 --distance 10 --azimuth 140 --elevation -30 --no-overlay --quit-at 0
