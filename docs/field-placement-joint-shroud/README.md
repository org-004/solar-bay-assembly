**Withdrawn 2026-12-11 (owner).** The owner decided that the field rover carries no sun shrouds, as the cell
carries no canopy: the joint is assumed readable, and only a bench test (the owner's) reopens it. Task 486 put J
and F on the scene's rover (`cdf40043` on `main`); task 523 took them off. This note stays as the record of what
was tried.

# The sun shrouds at the field joint and the far saddle (task 441)

A desk study over the scene's own geometry: whether a closed shroud at the joint (J) and one at the far
saddle (F), as task 439 adopted them (F1, with the PRO S for P1 as F2), can be open for the parallel-park entry,
closed round the sensors' looks and still keep C16 at every step; what they add in seconds and kilograms; how much
light they let in. Neck leading, grips counted from the lead, heading toward, 215 kN/m tyres (the flags of 418), the
9- and 8-module bays onto a placed bay, and the 9 onto the drive's adapter. The scene is not changed.
**Basis:** *pub* published (cited), *der* derived here or in the scene, *ours* assumed with its reason.

## Run it

    python3 -I docs/field-placement-joint-shroud/shroud.py           # R2's tightest three, R3's and R4's figures (~70 s, stdlib)
    python3 -I docs/field-placement-joint-shroud/shroud.py --steps   # and every step's least clearance for each shroud
    python3 -I docs/field-placement-joint-shroud/shroud.py --scene    # first rewrite frames/ from the repository's build (~4 min)

`frames/` holds what the scene gives (`--scene` rewrites it): `placement_sweep --baseline --poses` for each case, replayed by
`field_placement:shroud_frames` (new, read only) into the world frames of the rover, the carriage, the bays' links and the
scene's sites from the hand-over to 2 s after release; and `shroud_frames --entry`, the entry plan the scene drives
(`entry_path.h`, every 10 ms). `shroud.py` hangs each shroud's rigid parts on the carriage as boxes, builds the scene's
obstacles from the same frames with the scene's C16 sections (`entry_drive.cc`, `row_drive.h`), and takes the least
distance between convex solids by alternating projection at every frame.

## Headline

| | J (joint) | F (far saddle) |
|---|---|---|
| Least C16 clearance, all steps, three cases | **55.8 mm / 50** (its -y end wall to the placed tube, end of the entry, 9, stop error -0.10 m along) | **56.4 mm / 50** (floor ledge to saddle B, P6 drive home, 9 onto the drive) |
| Moving parts in the clock | 3 roller skirts + a floor tray for P1, out in the settle, in with P2 / P3 | none |
| Seconds a bay (mix) | +0.007 to +0.292 s (with F2) | 0 |
| Light inside, worst hour (cavity mean) | 0.4-0.9 klux at P3-P8; 0.9-1.8 klux at P1 | 0.8-2.0 klux |
| Mass, price (ours) | 38.8 kg, ~US$5k | 18.8 kg, ~US$2k |

Gates with F1 + F2: **11.921 → 11.928-12.212 s** (gate 15.0, margin 2.788 s); **2,445.1 → 2,503.3 kg** (gate 2,600, margin
96.7 kg; 2,515.7 kg and 84.3 kg on program.md's 2,457.5 kg). C16 holds at every step of the entry (nominal and the eight
corners of 166's stop error), the settle, P2-P7, release and the drive-off, for both shrouds and all three cases.

## R1: the geometry

Frame: x across the row (+ the aisle), y along it from the placed end's face at the hand-over pose (the placed bay at
-y), z from the carried bay's axis at its lead. Everything hangs on the carriage (the cradles' side-shift, swivel and
masts), so after P2 it is aligned with the placed tube to the controller's ±10 mm. After P6's drive home (0.270 m) the
whole rover frame sits 0.270 m further -y. Rigid frame: 25 x 25 x 2 aluminium; skin: opaque PVC-coated polyester,
black inside; seals: two staggered rows of nylon brush (ours).

**Joint shroud J** (on a 2.6 m boom from the hold_3 cradle, under the modules):

| Part | x (m) | y (m) | z (m) | When |
|---|---|---|---|---|
| Trough floor | -0.40 to 0.65 | 0.16 to 0.90 | -0.62 to -0.60 | always |
| Side walls | at -0.40 and 0.65 | 0.16 to 0.90 | -0.60 to +0.074 (50 mm under the modules once seated) | always |
| End wall -y | full width; notch ±0.120 from -0.46 up, brush curtain | 0.16 to 0.18 | -0.60 to +0.074 | always |
| End wall +y | full width; notch ±0.120 from -0.112 up round the carried tube, brushes | 0.88 to 0.90 | -0.60 to +0.074 | always |
| Slot plates (close the slot's ends) | at -0.40 and 0.65 | 0.175 to 0.285 | +0.074 to +0.240 | until the drive-off |
| Cap: two roller blinds on telescopic rails | -0.40 to 0.65 | -0.179 to 0.771 | +0.240 to +0.260 (86 mm over the module tops once seated) | until the drive-off |
| Cap posts (telescopic, 0.54 m) | ±0.14 to ±0.20, beside the tubes | 0.185 to 0.265 | -0.60 to +0.240 | until the drive-off |
| P1 skirts, three roller blinds | at y -0.179 and x -0.40, 0.65 | -0.179 to 0.30 | +0.010 to +0.240 | settle only |
| P1 tray (floor, sides, end wall) | -0.40 to 0.65 | -0.12 to 0.16 | floor -0.62; sides to +0.010; end wall to -0.372 | settle only |

The slot is the gap between the bays' module ends: 0.155 m of placed tube and 0.065 m of carried tube without modules
(der, `bay_figures.h`: first rail 0.160 m from the plain end, last 0.060 m from the shoulder, module edges 5 mm inside the
rails, ours), 0.22 m once seated. The cap closes it from above, its posts and plates stand in it with 50-57 mm to each
module edge while P6 drives. **Sensors:** PRO S (P1) inside the trough at (0.0, 0.62, -0.40) looking -y and up at the
placed end's face (0, 0, -0.19): 0.655 m, inside 0.5-1.0 m (pub); its view passes under the carried neck. Gocator 2350
under the joint at z -0.50 once seated (0.44 m to the tube: CD 300 + MR 400, pub), its line along y centred 0.03 m
on the shroud's side of the joint (FOV ~0.17 m at that range, inside J's -y end at -0.11 seated).

**Far-saddle shroud F** (on a boom and 1.0 m slide rail beside the tube, x 0.42-0.50, from the hold_7 cradle):
y within ±0.25 m of saddle B once seated; walls at x -0.65 and +0.40 from z -0.075 (50 mm over saddle B's top when the far
end arrives 0.19 m up, with the stop error; the 8's far end sits lowest) to +0.080; roof rails at the walls' tops
(+0.080 to +0.088), the roof between them tensioned fabric; floor ledges x -0.65 to -0.185 and 0.185 to 0.40 at z -0.075,
the slot between them (saddle B's ±0.125 + 60 mm) closed by brushes; brush curtains round the tube at both ends.
Gocator 2380 on the far wall looking +x at the tube and saddle B's V from ~0.5 m (CD 350, MR 800, pub). **F has no moving
part in the clock:** its floor clears saddle B by height in the entry and by plan from P6 on.

**Open and close.** Through the entry J and F are closed except P1's skirts and tray: J's -y end stays 0.16 m short of the
placed end at the hand-over, so the placed tube enters J only in P6, axially, through the -y notch. At the end of the entry
motion (rover still) the skirts unroll to 30 mm over the placed module tops and the tray slides 0.28 m -y under the
placed end; P1 looks; the skirts roll up as P2 lowers the bay; the tray returns in P3 (rover still, 1 s). **Drive-off**
(after release, ours: the scene stops 2 s after release): the cap's blinds roll in, its cassettes go down through the slot
on the posts, F slides +0.85 m past the tube's far end, the carriage goes 0.20 m further down (J's tops 92 mm under the
tube), and the rover backs out along the entry's path.

## R2: least clearance at every step (`--steps`; mm, limit by C16)

| Step | J, 9 | J, 8 | J, 9 drive | F, 9 | F, 8 | F, 9 drive | Rule |
|---|---|---|---|---|---|---|---|
| Entry, nominal + 8 stop-error corners | 55.8 | 56.1 | 56.3 | 69.5 | 58.7 | 69.5 | 50 driving |
| Settle at the hand-over (skirts, tray out) | 26.4 | 34.7 | 35.0 | 35.8 | 38.1 | 35.8 | 15 rover and bay still |
| P2-P5 | 57.7 | 57.3 | 57.7 | 33.8* | 57.8 | 56.5 | 50 (* 15: carried bay) |
| P6 drive home | 56.8 | 56.8 | 57.8 | 32.2* | 57.3 | 56.4 | 50 driving |
| P7 set-down | 56.7 | 56.8 | 57.1 | 57.8 | 56.6 | 56.6 | 50 |
| Release and 2 s after | 57.6 | 57.8 | 57.6 | 59.6 | 59.4 | 59.4 | 15 |
| Drive-off: stow, slide, lower (still) | 57.7 | 50.8 | 57.8 | 168.7 | 172.6 | 167.5 | 15 |
| Drive-off: the entry's path backwards | 90.8 | 64.5 | 93.7 | 291.3 | 295.3 | 289.6 | 50 driving |

The tightest three (margin over the limit): **J's -y end wall to the placed tube at the end of the entry, 55.8 / 56.1 /
56.3 mm** (9, 8, 9 onto the drive; the -0.10 m along corner of the stop error). Against the obstacles: piles A, B, C and
saddles A, B; the placed bay's tube and modules (or the drive's adapter, body, motor and the other side's first bay); the
carried bay's near overhang (its links from the poses), its far end and modules; after release the new bay itself.

## R3: time and light

- **Time.** J's trough, cap and F are closed from the entry to release: 0 s. P1 must wait for the skirts and tray
  (0.45 s, ours: 0.225 m of skirt at 0.5 m/s) and the PRO S's capture (0.3-0.6 s, pub) inside the settle the scene
  already takes (9: 0.780 s, 8: 0.737 s, der): **+0.000 / +0.013 s at 0.3 s, +0.270 / +0.313 s at 0.6 s; mix +0.007 to
  +0.292 s.** Retracting the skirts and tray is hidden in P2 and P3. The drive-off's stowing (~2 s, ours) is after release.
- **Light inside** (der from 439's `sun.py` forms, the worst hour: 111.5 klux on the brightest face with the sun overhead,
  43.1 klux low sun at 10° square to a side opening, 20.1 klux in the bays' shade, 23.9 klux off the ground; integrating
  cavity, interior reflectance 0.05, ours; brushes 1-5 % transmittance, ours: no maker found publishing one; the skin 0,
  makers of blackout coated fabric state 0 %, a claim not opened here):

| Shroud, look | Gaps (m², kind, outside light) | Inside |
|---|---|---|
| J, P3-P8 | notch brushes 0.162 (shade); slot-plate brushes 0.040 (sun); slits under the carried modules 0.057 open (low sun); labyrinth under the cap 0.307 (sun, one bounce) | **0.4-0.9 klux** |
| J, P1 | window under the placed modules over the tray's end wall 0.30 open (shade); skirts' 30 mm gaps 0.060 (low sun); slits 0.040 (low sun) | **0.9-1.8 klux** |
| F, P6-P8 | floor-slot brushes 0.163 (ground); end curtains 0.155 (sun) + 0.155 (shade); slits 0.044 (low sun) | **0.8-2.0 klux** |

All under 439's ≤ 3 klux (ours) and under the LJ-X8400's 10 klux (pub); P1's 0.9-1.8 klux is within the Zivid's 1.5-3 klux
test range and far under the PRO S's 80 klux. The figure is a cavity mean: a gap's own patch is brighter.

## R4: mass, actuators, price; the gates

| | Mass (ours) | Actuators (ours) | Price (ours) |
|---|---|---|---|
| J | 38.8 kg: frame 6.1, skin 3.9, brushes 2.2, cap blinds 5.0, posts 4.0, skirts 4.0, tray 4.0, boom 6.0, +10 % | 8: 2 blind cassettes, 2 telescopic posts, 3 skirt rollers, 1 tray slide; 24 V | ~US$5k |
| F | 18.8 kg: frame 3.1, skin 1.2, brushes 1.6, boom and rail 8.3, slide 3.0, +10 % | 1 slide (drive-off only) | ~US$2k |
| F2 | +0.6 kg (PRO S 1.6 vs Zivid 1.0, pub) | | US$10,350 (pub, reseller, 421) |

| Gate | Base | With F1 + F2 | Gate | Margin |
|---|---|---|---|---|
| Seconds a bay, mix | 11.921 s (396) | 11.928-12.212 s | < 15.0 | 2.788 s |
| Rover without its bay | 2,445.1 kg | 2,503.3 kg | ≤ 2,600 | 96.7 kg |
| (on 434's 2,457.5 kg) | 2,457.5 kg | 2,515.7 kg | ≤ 2,600 | 84.3 kg |

## R5: what a bench mock-up should measure

1. Light inside a J and F mock-up (cardboard or the real skin on a frame) round a galvanised tube pair and a V-saddle,
   outdoors at 30-100 klux, lux meter at the joint, the bore and the saddle seat: replaces the cavity model and the brush
   and skin transmittances (ours).
2. Brush strips' transmittance and their drag on the tube and on module frames at 0.3 m/s (two rows, 50-100 mm bristles).
3. The skirts' and tray's deploy time on real roller motors (ours 0.45 s) against the settle (0.737-0.780 s).
4. The module edges' real place on a finished bay (the slot: 0.22 m here, from the rails): the cap's posts and plates need
   0.11 m plus 50 mm each side.
5. The near and far overhangs' deflection against a cradle-mounted boom on a driven rover (the scene's links give it here),
   and the 2350/2380/PRO S fill and miss rates inside the mock-up (439's bench, now with the real shroud).

## Assumptions and readings

- C16 applies to the rigid parts. Brushes, skirt fabric and F's roof fabric are seals meant to touch the tubes, the pile
  and module frames, as 439's F1 has brush seals round the tubes; the skirts and tray are checked as rigid in the settle.
- To the carried bay: 15 mm, the shroud and the bay are carried on the same carriage and move apart only by the
  overhangs' bending, which the poses carry. Rover still with the bay still (settle, after release, the drive-off's
  stowing): 15 mm. Everything else, including P2-P7 where the carriage moves the bay: 50 mm.
- The entry is the planned path rigidly (the scene drives that plan; its report puts the end of the motion within 0.2 mm).
  The bay's sway at the end of the motion (scene: 18.5 mm across and yaw, 2.8 mm along) is not in it; the tightest entry
  pair is along the row, so it would read about 53 mm.
- Drive-off: the entry's path backwards from the seated pose (ours; the scene has none). The cradles 0.228 m under the tube.
- Stop error: 166's ±0.10 m, ±0.10 m, ±1° at the eight corners, applied to the whole entry as the scene's draws apply it;
  P2-P9 from the zero-error draw only.
