# A floor for P3, P6 and P7 under the force limits (run 123)

Task 123 asked where the last 1.75 s of placement can come from. Run 117 (`0dd54e2`) placed the bay
in 4.352 s within every limit, with P3 + P6 + P7 = 3.652 s. Run 100's floor (2.60 s) prices those
three phases at 1.006 s, but it assumes the 2 m/s² acceleration limit, which is ours, not a force
limit. This page derives the least time that any controller can take for P3, P6 and P7 in the
model of `field_placement/` at `0dd54e2` under the limits as they stand, and prices the mechanism
levers against that floor.

Figures come from `floor.py` (pure Python 3, no packages). Run it with:

    python3 -I docs/placement/floor/floor.py

It reproduces `floor.out` exactly. "der" marks a figure derived here or by a cited run. "ours"
marks a figure that a run chose, as in `library/placement.md`. "117" marks a figure measured with
`placement_sweep` at `0dd54e2`.

## Result

| phase | 117, zero errors (s) | 117, worst of 200 draws (s) | floor, zero errors (s) | floor, worst draw (s) | gap at zero errors (s) | gap at worst (s) | run 100 (s) | binding limit |
|---|---|---|---|---|---|---|---|---|
| P3 settle | 0.750 | 1.039 | **0.000** | 0.000 | 0.750 | 1.039 | 0.359 | none (P2+P3 bound by the Y servo, 2.5 kN) |
| P6 insert | 1.552 | 1.878 | **0.301** | 0.301 | 1.251 | 1.577 | 0.447 | Y servo 2.5 kN (slide); axial 1.5 kN (seat, 0.012 s) |
| P7 lower and unload | 1.350 | 1.381 | **0.362** | 0.396 | 0.988 | 0.985 | 0.200 | cradle Z 3 kN (braking the turn) |
| P3+P6+P7 | 3.652 | 3.902 | **0.663** | 0.697 | 2.989 | 3.205 | 1.006 | |
| total | 4.352 | 5.329 | **1.364** with 117's P2 and rest; 1.176 with P2+P3 floored together | | 2.988 | | 2.600 | |

117's worst-of-200 figures are the largest value of each phase over the 200 draws, not one draw.
They come from `placement_sweep --sweep 200 --each` at `0dd54e2`, which reproduced 117's figures
exactly: 100 %, median 4.229 s, max 5.329 s, axial 1,398 N, seat 1,212 N. 117's P2 is above the
P2+P3 floor in every draw, because each of its axes runs below the force-limited rate, so P3's
floor is zero in every draw.

**The force limits as they stand do not bind P3, P6 or P7 anywhere near 117's times.** P3 + P6 + P7
cannot go below 0.66 s (der), against 3.65 s measured. That leaves about 3.0 s to the controller and
to the model. By the task's test, the floor is not near 3.3 s or 1.5 s but well below 1.5 s, so
tuning is still worth runs. The floor is lower than run 100's for P3 and P6 because 100 assumed
2 m/s² (ours). Under the limits, a controller can accelerate the Y axis at 3.9 m/s² and pitch the
bay at 1.17 rad/s², 3.1 times 117's rate. The floor is higher than run 100's for P7, because P7
must turn the bay 0.034 rad about its end and unload the cradles.

**What a floor here is.** Each figure is a lower bound: no controller that keeps within the limits
below, in this model, can beat it. It is not a time that a controller can reach. The bounds are
rigid-body momentum bounds plus single-mode bounds, so they leave out the share of the cradles'
margin that the bay's own modes take while it moves. Run 117 measured that share at about 600 N of
the 987 N Z margin at 2 m/s². The reachable time therefore lies above these floors. How far above
is open. The simulation check (R5, below) took 0.29 s off P6 within limits by two settings alone.

## Limits and model (R1's "as they stand")

| limit | value | where | basis (R2, below) |
|---|---|---|---|
| net axial joint force | 1,500 N | `kInsertForce` | ours (104) |
| cradle X and Z, each | 3,000 N | the scorer's limit | the model's choice |
| Y servo | 2,500 N | `ServoOf(0)` | the model's choice (104) |
| X and Z servos | 6,000 N | `ServoOf(1, 2)` | the model's choice |
| penetration | c/4 = 0.25 mm | scorer | ours (104) |
| Y stroke | 0.40 m | scorer | the model's choice |

Moving masses come from `placement_model.cc`. The bay is 410.3 kg. The Y-moving mass is 640.3 kg
(the bay plus the carriage's 230 kg). The bay's pitch inertia is 3,853 kg m² about its centre and
15,414 kg m² about its end. Each overhang is 3.020 m long and weighs 116.7 kg, with EA/L 75.5 MN/m.
The static load per cradle is 2,013 N, so the Z margin is 987 N.

The sensors come from `placement_run.cc`. The camera runs at 100 Hz with 20 ms latency. Its σ is
0.05 mm on the neck and 0.5 mm on the saddle. The inclinometer's σ is 0.01 mrad and the force
sensors' σ is 5 N. Servo kv is 6×10⁴ N s/m.

Assumptions, each chosen so that the bound stays a floor:

- At the end of every phase the bay is at rest: seated, on its saddles, unloaded. The measure stops
  at release, and the model's gates would let a controller drop the bay and release it mid-fall.
  That would move the unload past the clock, so it is read as not allowed.
- The portal's modes (pitch 2.66 Hz, roll 1.54 Hz) are cancelled from the inclinometer, as 117
  does on Y in P6. The bay's motion in the world is what the cradle forces act on, so the portal's
  ringing costs servo stroke, not time. Within each bound this is exact: the bounds use the forces
  on the bay and carriage, whatever the portal does.
- Bands use ±3σ of what the sensors can know: about 1 draw in 370 lies outside. A controller that
  takes more risk could beat the band terms. Those terms are 3 to 12 ms, so the floors do not
  depend on this choice.

## P6, the insertion (floor 0.301 s, der)

- **Slide (0.289 s).** The bay and carriage (640.3 kg) must travel at least the neck's 100 mm,
  from rest to rest along the row. The only forces on them along the row are the Y servo
  (≤ 2,500 N) and the joint's axial force (≤ 1,500 N). The joint's force only opposes the motion
  (friction, the shoulder), so it can only help braking. By the momentum bound,
  T ≥ √(2d(1/a₊ + 1/a₋)), with a₊ = 3.904 m/s² and a₋ = 6.247 m/s². This holds for any internal
  flexibility: it bounds the motion of the centre of mass, and both ends are at rest.
- **Seat (0.012 s).** Run 117 measured the seat force as v·√(K·M). Here K is the overhang's EA/L and
  M runs from 523 to 640 kg (the floor takes 523, the lightest). With the servo braking at its
  limit, contact must happen at v ≤ √(F² + 2F·F_Y)/√(KM) = 15.7 mm/s. The shoulder's distance is
  known to σ 0.022 mm: the camera's neck frames averaged over P4 and the slide (34 frames), the
  encoder, and the inclinometer × 1.99 m. The ±3σ band costs 0.008 s at that speed, and the force
  rise (a quarter period at 380 rad/s) costs 0.004 s.
- **The worst draw is the same.** The neck is 100 mm in every draw. A lateral offset at the tip is
  P5's business (rest) or the lead-in's. With the end on axis within the camera's σ the bore does
  not touch.
- **What 117 spends instead** (trace of `--baseline --trace`, zero errors):

| piece | s |
|---|---|
| approach from the 30 mm standoff (ours), shaped | 0.38 |
| tip and lead-in at 30 then 6 mm/s, the 6 mm/s because the model's box rings catch the bore's mouth (108) | 0.47 |
| along the neck at 2 m/s² (ours) and 0.25 m/s | 0.45 |
| pre-seat 1 mm and seat 0.4 mm zones, touch and stall | 0.25 |

None of these pieces is set by a force limit.

## P7, the turn and the unload (floor 0.362 s zero errors, 0.396 s worst draw, der)

- **Turn (0.293 s).** At P6's end the bay lies along the neck's axis, which tilts 2.06°, so its far
  point is 0.344 m over its seat (117 trace). It must turn 0.034 rad about its end, which the joint
  holds. The bound uses the angular momentum about the end, I_e = 15,414 kg m².
  - Accelerating down, gravity (21,365 N m) and the cradles pulling at −3 kN act together:
    3.45 rad/s².
  - Braking, the cradles at +3 kN (31,848 N m) work against gravity, helped at most by the seated
    joint's moment at rest, 2,635 N m. That moment is derived from saddle B's 0.46 share (117). The
    result is 0.851 rad/s².
  - Landing: the saddle stops the far point within milliseconds. The servos' damping then loads
    the far cradle by kv·(r_cg + 2l)/2/r_far = 29,312 N per m/s of the far point. The cradle's
    6 kN swing therefore caps the landing at 0.205 m/s.
  - Without the landing cap (an ideal stop) the turn's bound would be 0.140 s.
- **Unload (0.066 s).** Saddle B's share (1,852 N) must leave the two cradles, which are bounded at
  ±6 kN together. The load passes through the bays' first supported mode: 1.88 Hz with the placed
  bay's plain end pinned, 2.53 Hz at fixity 0.95. The beam model in `floor.py` takes the seated
  joint as rigid and leaves the carriage out, both of which make the mode stiffer and the bound
  shorter, and the floor uses 2.53 Hz. The time-optimal transfer of an undamped mode from rest to
  rest under a bounded force (two bang-bang arcs) takes 1.057 rad of the mode. The unload cannot
  start before the far point lands, so it follows the turn.
- **Worst draw.** The tilt plus the piles' ±20 mm put the far point 0.422 m over its seat, and the
  turn takes 0.327 s.
- **What 117 spends:** a turn at 2 m/s² (ours), braking at 0.4 of that (0.151 rad/s², one fifth of
  the floor's), plus the overhang shaper, about 1.0 s. The admittance unload takes about 0.35 s.
  117 still reached Z7 2,822 N and axial 1,398 N. The bay's modes and the joint's bending, which
  the rigid bound leaves out, are what fill those margins at a fifth of the floor's braking.

## P3, the settle (floor 0.000 s; P2+P3 together 0.392 s, der)

Settling is not a physical necessity. A move that ends with no residual needs no settle, so P3's
floor alone is zero and the bound applies to P2 and P3 together: the coarse move from arrival to
rest.

- **Zero errors.** The Y axis must close the 0.150 m arrival gap (ours, `kArrivalGap`) at
  ≤ 3.904 m/s², which takes 0.392 s and binds. The pitch of 0.0317 rad, at the cradles'
  differential limit 2·(3,000 − 2,013)·2.288 = 4,517 N m (1.173 rad/s²), takes 0.329 s.
- **Worst draw.** Y 0.250 m takes 0.506 s. X 0.258 m (portal ±0.15, piles ±0.015,
  heading 1° × 5.3 m) takes 0.305 s at 6 kN on 540 kg. Pitch 0.059 rad takes 0.449 s.
- **P2+P3 against 117.** The floor of 0.392 s is below 117's P2 alone (0.580 s, at 2 m/s², ours).
  P2+P3 measured 1.330 s: the per-axis shaper tails (0.43 s), the 0.30 s settle window (ours) and
  frame latency. P2 is out of the task's scope, but the derivation shows that it hides a lever, so
  the total is given both ways.

## R2: the basis of each limit that binds a floor

| limit | binds | basis | what fails if exceeded | correct value the record supports |
|---|---|---|---|---|
| Y servo 2.5 kN | P6 slide (0.289 s), P2+P3 at zero errors | the model's choice (`ServoOf`, 104), no part behind it | nothing fails: a drive saturates | none recorded; a 5 kN drive is a part choice (R3) |
| cradle Z 3 kN | P7 turn braking; P2+P3 pitch at the worst draw | the model's choice | grip bending stress: 50.5 MPa static (rover.md, 099), about 75 MPa at 3 kN (×1.49), against yield 290 MPa (A500 B, parts.md) | der: about 7.7 kN at 2/3 yield (193 MPa). The tube is not what caps the cradle. The grip's own clamping is not in the record. |
| axial 1.5 kN | P6 seat band only (0.012 s) | ours (104) | the placed bay slides on its saddle at 1,427 N (μ 0.3, run 109), only if it is not fastened to the bay before it | 1,427 N if the placed bay is free (−5 %, +0.001 s). 11.5 kN once 112's latch holds the placed bay to the row (the latch, not the friction, limits). Reacting the push against the placed tube (a grip on it) makes the force internal, and the joint's own strength (tens of kN) limits. |
| portal pitch 2.66 Hz | no floor | the model's tyres (100 kN/m, ours) | n/a | n/a |

The 1.5 kN axial limit is close to the saddle friction it may stand for, so the record supports
reading it as "the placed bay must not slide". That reading holds only until the placed bay is
fastened to the row. With 112's latch in P6, the limit for the next bay's seat rises to the latch
and the row's friction.

## R3: what each mechanism lever takes off the floor (zero errors)

| lever | P6 (s) | P7 (s) | P3 / P2+P3 (s) | what it costs the machine |
|---|---|---|---|---|
| series spring in the Y carriage (its 230 kg off the seat's impact) | −0.003 | 0 | 0 | a spring and guide between the Y carriage and the clamp, and a position sensor across it |
| axial limit 1.5 → 3.0 kN (react on the placed tube) | −0.019 | 0 | 0 | a second grip on the placed tube, about 30-50 kg and an actuator |
| axial limit 1.5 → 11.5 kN (the placed bay latched, 112) | −0.049 | 0 | 0 | nothing beyond 119's latch; it needs the previous joint latched first |
| portal pitch stiffer or damped (any figure) | 0 | 0 | 0 | stiffer tyres or a damped suspension; no floor gain, because the inclinometer cancels it |
| cradle Z 3 → 4.5 kN | 0 | −0.094 | P2+P3 pitch 0.329 → 0.207 (Y still binds at 0.392) | larger Z and pitch drives, about +50 % on the vertical axes; the tube allows it (R2) |
| (derived) Y servo 2.5 → 5 kN | −0.078 | 0 | P2+P3 0.392 → 0.329 | a larger Y drive, a heavier carriage |
| (derived) far point 0.1 m lower at P6's end (less neck tilt: a stiffer placed end, or a lower arrival) | 0 | −0.050 | 0 | a pile or a prop under the joint, or the arrival rise cut from 0.2 m (ours) |

**No mechanism lever takes more than 0.1 s off the floor.** The levers that matter are the
controller's, because the gap between 117 and the floor (3.0 s) is thirty times the best lever.

## R4: against 2.60 s and 4.352 s, and the next task

| | P3 (s) | P6 (s) | P7 (s) | P3+P6+P7 (s) | total (s) |
|---|---|---|---|---|---|
| run 117 (measured) | 0.750 | 1.552 | 1.350 | 3.652 | 4.352 |
| run 100's floor (2 m/s², ours) | 0.359 | 0.447 | 0.200 | 1.006 | 2.600 |
| this floor (force limits) | 0.000 | 0.301 | 0.362 | 0.663 | 1.364 (1.176 with P2+P3 floored together) |
| gap, 117 − floor | 0.750 | 1.251 | 0.988 | 2.989 | |

**Recommendation: one P6 controller task.** P6 has the largest gap (1.25 s), and its pieces are
choices rather than limits:

- Cross the tip and the lead-in at entry speed when the end is on axis (0.47 s now). This needs
  the joint model's box rings changed so that they stop catching the bore's mouth, or a check
  that the catch is real.
- End P2 at the tip instead of 30 mm short. P2's Y then moves 0.148 m in 0.544 s, still under
  P2's 0.58 s, so the approach's 0.38 s disappears.
- Slide at 3 m/s² and 0.55 m/s, as R5 below did: −0.29 s.

Expected gain: 0.6 to 1.0 s at zero errors, to be confirmed on ≥ 40 draws, because P6's seat
peak swings ±30 % (117). It touches P6 beside 119's latch, so it should follow 119.

The next largest single piece is P3's 0.30 s settle window (ours), which a shaped move with a known
residual could cut to about one frame.

## R5: checking the P6 floor's lever in the simulation

The check used a local edit, not committed: P6's acceleration and the Y servo's limit were read
from the environment (`r5.patch`), with `placement_sweep --baseline` on the axial chain, zero
errors.

| run | P6 (s) | seat (N) | axial max (N) | Y (N) | counts |
|---|---|---|---|---|---|
| 117 (2 m/s², 0.25 m/s) | 1.552 | 657 | 1,371 (P7.2) | 1,817 | yes |
| 3 m/s², 0.55 m/s, Y 2.5 kN | 1.264 | 646 | 1,486 (P7.1) | 2,500 | yes |
| 4.5 m/s², 0.65 m/s, Y 5 kN | 1.182 | 801 | **1,789 (P7.1)** | 5,000 | yes, over the axial limit in P7.1 |
| 6 m/s², 0.55 m/s, Y 5 kN | jammed | 8,101 | 8,101 | 5,000 | no |
| 3.5 m/s², 0.7 m/s, Y 2.5 kN | 1.898 | 39,445 | 39,445 (P6.1) | 2,500 | counts, far over |

Raising the Y limit from 2.5 to 5 kN moved P6 by −0.082 s. R3 predicts −0.078 s for the floor.
P6's own seat stayed within the limit (801 N), but P7.1's axial force rose to 1,789 N, so the
check holds for P6 and the run as a whole was not within limits. Above about 3 m/s², 117's force
loop overshoots the shoulder (seat 2.5 to 8 kN). That is a controller limit, not a force limit.
This is one draw, and P6 is sensitive.

## Caveats

- These bounds are loose by construction: rigid-body momentum plus one mode. A tighter bound that
  still holds needs the time-optimal problem with the bay's and overhangs' modes and the cradle
  limits as constraints, solved as a linear program on a beam model (needs an LP solver; not done).
  It would raise mainly P7's turn and the P2+P3 pitch term.
- The seat band and the landing cap use the model's sensors and servo gains (ours, 104). A real
  machine's force-loop bandwidth may set a lower contact speed than the 15.7 mm/s used here.
- Task 119 (a latch in P6, cam about +100 N in the lead-in) had not landed on `main` (`94ad7c3`)
  when this was written. Its work-in-progress branch also makes P8 release at a sensed unloaded
  instant, which moves time between P7 and P8, not the floor. A 100 N cam in the lead-in moves no floor: the slide bound has 1,500 N of axial braking
  in it, and the seat term moves by under 1 ms.
