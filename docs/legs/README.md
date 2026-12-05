# Approach and retreat legs: what limits them (run 193)

Every approach (free air to the work point) and retreat (contact to free air) of the rover
cell's arms was capped at 0.5 m/s and 3.0 m/s² of the working point (`layout/layout.h`, run
036/118, no source). A leg of length L follows the law s(u) = 3u² − 2u³: its peak speed is
1.5 L/T and its peak acceleration 6 L/T², so it takes T = max(1.5 L/v, sqrt(6 L/a)). The cell's
legs are 0.12-0.40 m (C16: 0.14 m locate/pin/swage, 0.12 m strap bolt; module legs 0.15-0.40 m),
so the acceleration binds: at 3 m/s² a 0.14 m leg takes 0.53 s.

## What the makers publish

| Figure | Value | Source |
|---|---|---|
| Joint speeds, KR 210 R2700-2 | 120/115/112/179/172/220 °/s | KUKA data sheet 0000-325-858 V11.1 (`arm/arm_catalog.h`) |
| Joint speeds, KR 20 R1810-2 | 200/175/190/430/430/630 °/s | KUKA data sheet (`arm/arm_catalog.h`) |
| Joint speeds, KR 10 R1100-2 | 300/225/330/360/360/433 °/s | KUKA data sheet (`arm/arm_catalog.h`) |
| Joint or TCP acceleration | not published by any arm maker | `library/mechanisms-and-fastening.md` (run 083) |
| Straight (CP) motion ceiling, KR C4 | 2 m/s, `DEF_VEL_CP` default | third-party KUKA notes (industrialmonitordirect.com, "Configuring KUKA DEF_VEL_CP for faster LIN motion beyond 2 m/s"); not from a KUKA manual |
| Sensor-guided path correction cycle | 12 ms (normal RSI), 4 ms (fast) | KUKA.RobotSensorInterface product page (4 ms); Quanser QUARC KUKA RSI block docs (12 ms / 4 ms) |

The planner already holds every free move to the datasheet joint speeds, reached in
`to_full_speed_s` = 0.3 s (ours, `layout/layout_plan_data.h`), with `speed_scale` on the two
KR 210s that carry modules (0.80 / 0.75: velocity × s, acceleration × s², run 154, held in
physics). Until this run a leg was held to the joints' speeds but not to their acceleration.
Now it is held to both (`LegAt`, `layout/layout_replay.cc`): T ≥ sqrt(6 Δq_j / a_j) for every
joint, so a leg asks no joint for more than a move may.

What the joints give each kind of leg at the cell's own poses (`rover_cell_v6_two`'s plan, the
same arms and poses as v7; per leg min over joints of a_j L / Δq_j and v_j L / Δq_j):

| Arm (model, speed_scale) | legs a bay | TCP accel the joints give, min / median | speed, min | joint that binds |
|---|---:|---|---|---|
| module_arm (KR 210, 0.80) | 40 | 4.5 / 5.9 m/s² (approach), 4.9 / 6.2 (retreat) | 1.68 m/s | 2, 3 |
| module_arm_a (KR 210, 0.75) | 36 | 3.5 / 5.3 (approach), 4.0 / 5.3 (retreat) | 1.39 m/s | 3 (2) |
| pin_arm_a, pin_arm_b (KR 20) | 132 | 5.3 / 10.3-10.5 | 1.60 m/s | 2 |
| bolt_arm (KR 10) | 20 | 7.7 / 7.7 | 2.31 m/s | 3 |

## What sensing at the end of an approach needs

- **Camera.** The cell senses with depth cameras (program brief). Run in practice as
  look-then-move: the frame is taken with the arm at rest and the corrected target sent before
  the leg; the workpiece is still (C16's working zone is "at a still workpiece"). A 90 fps frame
  is 11 ms; latency is about one frame inside the camera (Intel RealSense support, citing its
  high-speed capture white paper) and 35 ms measured by a user on a D455 at 90 fps. Frame and
  latency, under 50 ms, fit in the 0.3 s `settle_s` that ends every move before the leg, so the
  camera binds the settle, not the leg. (Servoing on the camera during the leg would bind it to
  15 mm / ~50 ms ≈ 0.3 m/s; the cell does not, and a faster leg leaves the frame less stale.)
- **Force-guarded contact** is the work's, inside `process_s` ("Tip up, once round the slot at
  most, nose in" for locate; "Lay down" for a module set; "Run down" for a strap bolt): the leg
  ends at rest at the work point before it. What the leg must allow for is a contact the camera
  missed: up to e = 2 mm before the leg's end (ours: a wrist depth camera's error at a
  0.2-0.3 m standoff is a few tenths of a millimetre by Intel's RMS-error rule, and the bay's
  hole and flange tolerances are 0.5-1.0 mm, `bay/sources.md` "Tolerances"). On the law the speed
  d before the end is at most sqrt(2 a d). A force guard reacting in one 12 ms RSI cycle must stop
  the tool within its float δ = 2 mm (ours: the nose's floating mount, the suction cup's
  bellows): v ≤ δ / 12 ms = 0.167 m/s at d = 2 mm, so **a ≤ 0.167² / (2 × 0.002) = 6.9 m/s²**,
  taken as **6 m/s²**. With the fast 4 ms cycle the same rule gives 62 m/s² and the joints bind.

## What C16's 15 mm working zone allows

- Inside the working zone a tool may come within 15 mm of the workpiece and its neighbours. A
  stop ordered anywhere in the zone, reacting in one 12 ms cycle, must not use up those 15 mm:
  **v ≤ 15 mm / 12 ms = 1.25 m/s** in the zone, taken as **1.0 m/s** for approaches.
- Outside it (retreats leave the zone into free air, 50 mm kept): 50 mm / 12 ms = 4.2 m/s; the
  KR C4's 2 m/s straight-motion ceiling binds first.
- The kinematic plan keeps 15 mm and 50 mm at the plan's poses; how far the real arm lags the
  plan at the new figures is measured in physics for the module arm (the only arm in physics,
  carrying its 32.4 kg module): its least clearance and Cartesian error are in the report.

## The caps and what binds each

| Leg | speed | accel | What binds |
|---|---|---|---|
| Approach (`kMaxApproachSpeed`, `kMaxApproachAccel`) | 1.0 m/s | 6.0 m/s² | accel: a contact the camera missed stopped within the float in one RSI cycle; speed: a stop within the 15 mm working zone. Below the cap: the KR 210s' joints (3.5-6.2 m/s²) |
| Retreat (`kMaxRetreatSpeed`, `kMaxRetreatAccel`) | 2.0 m/s | 10.0 m/s² | nothing sensed: the arm. Its joints (KR 210 3.5-6.2, KR 10 7.7, KR 20 5.3-10.5 m/s²), the held part's torque (physics); 10 m/s² is above every KR 210 and KR 10 leg; 2 m/s the KR C4's CP ceiling |

The two differ because only an approach ends at rest in a working zone where something unseen
may be met; a retreat starts at rest after the work has finished and moves away from it.

Assumptions marked "ours" (e, δ, look-then-move) are the derivation's inputs, not measurements;
a larger float or the fast RSI cycle would let the joints bind approaches as well.
