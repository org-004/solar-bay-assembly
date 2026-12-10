# The rover's look: the Hauler

The owner chose this look for the rover on 2026-12-10 and kept today's tyre: "keep the same tire and take
only the hauler's look for now". It is **a drawing, not a machine**: nothing here is a checked box, a mass, a
contact or a plan, and nothing in `interfaces/rover_envelope.json` moves for it. The rover drawn in the cell's
and the field's pictures (`viewer/rover_look.h`) is to take this look; until it does, those pictures show the
earlier one.

![The Hauler carrying a bay of nine modules between two piles](img/hauler_hero.jpg)

| | |
|---|---|
| ![Masts lowered, no bay](img/hauler_bare.jpg) | ![A front wheel](img/wheel.jpg) |
| ![A mast raised under the tube](img/tower4_up.jpg) | ![The clamp open on a seated tube](img/rel3.jpg) |
| ![The rover steering out from under the bay](img/rel4.jpg) | ![Today's drawing and the Hauler from the front, a person 1.75 m tall beside each](img/pair_front.jpg) |

## What the look is

Everything stands inside today's box: 1.29 m wide, 5.20 m long, underside 0.20 m and top 0.70 m above the
ground, track 1.10 m, wheelbase 4.60 m, masts at +-2.288 m, wheels steering 35 degrees either way.

| Part | As drawn (m; colours as red, green, blue) |
|---|---|
| Backbone | one yellow beam (0.95, 0.68, 0.12) of eight-sided section, 0.475 wide, 0.33 to 0.70 high, to +-2.50 along: as wide as leaves a wheel at full lock 30 mm of room |
| Battery pods | one either side of the backbone, yellow, out to the box's full width (+-0.645), 2.0 to 2.2 long, 0.20 to 0.63 high, the ends and edges tapered; a dark panel (0.15, 0.155, 0.17) with four black ribs on the outer face; open air between a pod and the wheels |
| Axle heads | a dark block 0.48 long round the backbone at each axle, 0.23 to 0.71 high, the mast standing in it |
| Nose | a dark cap at each end, tapering to +-2.60, a white light bar in its face; **no bumper** and no nudge bar |
| Frame | black tubes (0.09, 0.095, 0.105) from each pod's end to the axle heads; a black skid plate under the backbone |
| Wheels | open, at the four corners: today's tyre (0.728 tall, 0.18 wide, lugged, near black) on a yellow steel wheel (0.93, 0.69, 0.10) with hand holes and eight nuts; two black wishbones and a grey strut (0.52, 0.54, 0.57) at each |
| Masts | a telescoping tower of four dark box sections (0.17, 0.18, 0.20), 0.25, 0.21, 0.172 and 0.136 square, each with a black collar at its top, sliding one from the next as the tube rises |
| Head | a black slide across the rover, 0.68 long; on it the clamp from below: a dark body, a pad the tube rests on and two grey fingers with dark V pads that squeeze the tube's sides; nothing passes over the tube |
| Small parts | grey, never red: struts, fingers, bolts; an amber beacon by one mast; a sensor head on each axle head |

The lashing eyes are drawn on the axle heads; the envelope puts them on the body's sides (`tie_down_x`,
`tie_down_y`), which on this look are the pods' outer faces.

`side_by_side.png` is the look before this one (task 432): the cell's and the field's rover drawn alike, an
amber body with arches over its wheels.

## What it was chosen over

A larger stock tyre (the 12-16.5 skid-steer tyre, 853 x 300 mm) was tried on 2026-12-10 on the branch
`hauler-rover` (`docs/rover-hauler/` there): the rover's ride, drive and weight hold on it, but the chosen
cell's rivet arms meet the larger wheel and one placement draw in a hundred leaves its joint force limit. The
owner kept today's tyre. `HAULER_TYRE=skid` draws that variant.

## Drawing it again

`draw/` is the code that drew the pictures (Python with `mujoco`, `numpy` and `pillow`; headless with
`MUJOCO_GL=egl`): `kit.py` the shapes, `concepts.py` the Hauler (`hauler()`), `masts.py` the masts, the scenes
and the camera of each picture.

```
cd docs/rover-look/draw && MUJOCO_GL=egl python3 masts.py hauler_hero,wheel   # writes out/<name>.jpg
```
