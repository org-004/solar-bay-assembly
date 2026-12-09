# Can a rivet arm insert while the KR 210 on its skid moves? (task 349)

A study for the line run that follows: it changes no row, plan or layout. Run 344 found that a KR 210
moving on its skid rocks the whole skid on the gravel pad and every small arm on it with it, and
that no steel fixes it (`docs/rover-cell-skids/`). Here the rocking is taken from K's committed plans
(and L's, run 331's branch) by inverse dynamics, and every insertion is checked against it.
**Basis**: *published* (a maker's figure, linked), *derived* (computed here from published or
committed inputs), *ours* (an estimate with its reasoning).

## Headline

- **Yes, it matters, and only while the KR 210 moves.** In K's plans 36 of 108 rivet insertions (9-module
  bays; 30 of 96 at 8) overlap their skid's KR 210 moving: the finish rivets set while it fetches the next
  module, and the tacks of the module place held by the other skid's KR 210. During those the rivet tool
  moves against its hole by up to **0.59 / 0.28 / 0.12 mm at 50 / 100 / 200 MN/m³** against ±0.20 mm of slot
  play (and 0.05 mm, 344's share for the base). Insertions with the KR 210 still move ≤ 0.01 mm (100 MN/m³).
- **The skid rocks at 18.0 Hz (roll) and 21.3 Hz (pitch)** at 100 MN/m³ (derived; mass from rows.csv, height of
  its centre ours), five times or more above the plans' fastest ramps (0.3 s to full speed): it follows the
  moment quasi-statically, and after the KR 210 stops it settles within 0.05 mm at the hole in **0.19 s** at most (ζ 0.05, ours).
- **344's two figures:** what moves a tool is the *change* of the moment between the camera's look and the
  insertion, which the plans' inverse dynamics give: up to 14.0 kN m about the roll axis inside one insertion,
  between 344's changing moment (10.96, which leaves out the static part's swing as the load is carried)
  and its full moment (28.0, a bound only for a tool that never looks again; the plans' whole swing is 25.8).
- **A "no insert while its KR 210 moves or settles" rule** costs K at most **+2.64 s a module** (15.58 -> 18.22,
  the timeline's upper bound at 100 MN/m³; 18.37 at 50, 17.99 at 200) and about +1.44 (-> 17.02) if only the rivet
  arms wait. The bound crosses the 18.0 s gate; on L (17.87 s planned) even the estimate does (21.00).
- **Recommended remedy: a compliant (XY float) mount on each rivet head**, e.g. SCHUNK AGE-F-XY-063-1
  (±4 mm, 0.78 kg, published): **0 s a module, +3.12 kg in transit** (four heads), on K and on L alike.
  On the KR 10 R1100-2 (run 332) stacked under the 8 kg head it fails KUKA's diagram as 332 reads it
  (8.78 kg at Lz 138 mm against the 9 kg curve's 133 mm): the line run must fold the float into the
  head's own 1 kg mount and prove it in KUKA.Load, or carry the head on 332's UR10e (+0.20 s a module by
  332's plans); keeping the KR 20 costs the ~1.1 t the KR 10 saves.

## Run it

    python3 -I docs/rover-cell-rivet-crosstalk/crosstalk.py --check   # fails if this README differs
    python3 -I docs/rover-cell-rivet-crosstalk/crosstalk.py --list rover_cell_line_k [--pad 50]
    # the data (inverse dynamics along the committed plans; on 331's branch for L):
    bazel build --config=agent --nocheck_visibility //layout:torque_steps //docs/rover-cell-rivet-crosstalk:base_wrench
    cd bazel-bin/layout/torque_steps.runfiles/_main && LAYOUT_DIR=rover_cell/layouts PLAN_DIR=rover_cell/plans \
      MODELS_DIR=models VERSIONS_JSON=rover_cell/versions.json UR10E_XML=$(find -L . -name ur10e.xml) \
      ../../../docs/rover-cell-rivet-crosstalk/base_wrench rover_cell_line_k | gzip -9 -n > wrench_rover_cell_line_k.csv.gz

`--check` takes about 10 s. `base_wrench` (C++, manual) runs the torque gate's model (`ArmDynamics`:
arm links, tool, held module; `layout/layout_torque.h`) along every segment of each KR 210 every 10 ms,
as the gate reads the plan (`ConfigAt`, 1 ms central differences), and writes what the moving arm puts on
its base (`mj_rnePostConstraint`'s `cfrc_int` of link 1, gravity included), each small arm's tool point
at each approach and work, and the plan's steps and events (`data/`, 11 s a plan).

## R1: the tool's motion against its hole

**Model.** Each skid is 344's (runners W14x26 at −0.89 / +0.83 m, shimmed full length, pad modulus ours)
rocking as a rigid body on the pad: about its long axis (roll, at the runners' mid-line, pad level) and
across (pitch, mid-length): k = 2 K b L (d/2)² and 2 K b L³/12. The KR 210's moment about each axis is
its base moment plus its base force times the lever to the axis. J = m (W²/12 + h²) and m (L²/12 + h²),
m the platform's mass in transit (rows.csv: a 6842, b 6360 kg), h 0.9 m (ours). Damping ζ 0.05 (ours).
The response is solved exactly for the moment taken linear between samples. A tool on the skid moves
horizontally by roll x and pitch x its height above the pad (the hole at z 1.968 m; 344 used the arm's
reach, 1.813 m); the hole is on the tube, carried by the rover in the lane, so it does not move with
the skid. The cell's camera looks at rest at the start of each approach leg (the layout's
`approach_legs`), so the error of an insertion is the largest horizontal change of the tool's
position from that look to the leg's end (the rivet body rising 140 mm into its slot, 0.31 s).

<!-- skid -->
| Skid (K) | KR 210 | roll / pitch Hz at 50, 100, 200 MN/m³ | settles to 0.05 mm at the hole, s (50 / 100 / 200) | planned moment at pad level, kN m: roll min..max, pitch min..max |
|---|---|---|---|---|
| a | module_arm_a | 12.7 / 15.1 ; 18.0 / 21.3 ; 25.5 / 30.1 | 0.19 / 0.19 / 0.00 | -13.5..10.2, 10.9..31.2 |
| b | module_arm_b | 13.2 / 15.6 ; 18.7 / 22.1 ; 26.4 / 31.2 | 0.37 / 0.18 / 0.00 | -11.8..14.0, -5.3..13.8 |

**344's changing against full moment, at 100 MN/m³, roll, the hole 1.968 m above the pad:**

<!-- moment -->
| Moment | kN m | skid roll mrad | at the hole mm | what it stands for |
|---|---|---|---|---|
| 344 R1: KUKA normal less static (R3300-2 K, 210 kg) | 10.96 | 0.096 | 0.19 | the change during a stop |
| 344 cross-talk table: KUKA normal, full | 28.00 | 0.245 | 0.48 | a tool that never looks again |
| K's plans: largest roll change inside one insertion (look to end) | 13.99 | 0.122 | 0.24 | what an insertion sees |
| K's plans: the KR 210's whole roll swing over the plan | 25.77 | 0.225 | 0.44 | a tool taught once, KR 210 anywhere |

Pitch adds to it: K's largest pitch change inside one insertion is 12.82 kN m (0.05 mm at the hole; pitch is
4.1 times stiffer). **Reading, which is right:** neither as 344 used them. What moves a tool is the change
of the moment between the look and the act. 344's R1 rule (normal less static) is a change, but it takes
the static part as constant, and it is not while the KR 210 moves: its 1,077 kg and its load swing across
the skid, so a change inside one 0.3 s insertion reaches 128 % of 10.96. The full normal moment (28.0) is
the right bound only for a tool taught once and never re-sensed, which then sees the whole swing (25.8
in the plans). K's layout looks at the start of every approach, so the plans' own changes govern: the
per-insertion errors below, not either table of 344. The plans' figures are an R2700-2 with a 68 kg load,
not KUKA's R3300-2 K with 210 kg, so they sit under KUKA's normal envelope (28.0), which stays the bound.

## R2: K's insertions against its KR 210s

An insertion overlaps when its approach leg meets its own skid's KR 210 moving (a move, approach or
retreat) or settling after it. Per rivet arm, 9-module plan (`rover_cell_line_k`; `--list` prints every
insertion of either plan); stop = the tube's stage; error = the tool against its hole, mm, at 50 / 100 /
200 MN/m³, worst of the arm's overlapping insertions; s = what the rule delays that arm's insertions, summed.

<!-- arms -->
| Rivet arm (skid, its KR 210) | insertions | overlapping: bay.stop seconds | error mm 50 / 100 / 200 | error mm when not overlapping (100) | rule s (100) |
|---|---|---|---|---|---|
| rivet_arm_0a (a, module_arm_a) | 30 | 1: 0.5 0.31 | 0.13 / 0.06 / 0.03 | 0.01 | 0.98 |
| rivet_arm_1a (a, module_arm_a) | 24 | 12: 0.3 0.31, 0.4 0.31, 0.5 0.31, 0.6 0.31, 1.3 0.31, 1.4 0.31, 1.5 0.31, 1.6 0.31, 2.3 0.31, 2.4 0.31, 2.5 0.31, 2.6 0.31 | 0.50 / 0.25 / 0.12 | 0.00 | 32.83 |
| rivet_arm_0b (b, module_arm_b) | 30 | 3: 0.6 0.31, 1.6 0.31, 2.6 0.31 | 0.33 / 0.16 / 0.08 | 0.00 | 8.58 |
| rivet_arm_1b (b, module_arm_b) | 24 | 20: 0.3 0.27, 0.3 0.31, 0.4 0.30, 0.4 0.31, 0.5 0.31, 0.6 0.30, 1.3 0.31, 1.3 0.31, 1.4 0.20, 1.4 0.31, 1.5 0.19, 1.5 0.31, 1.6 0.28, 2.3 0.26, 2.3 0.31, 2.4 0.31, 2.4 0.31, 2.5 0.19, 2.5 0.31, 2.6 0.31 | 0.58 / 0.23 / 0.11 | 0.00 | 35.14 |

**The rule's seconds.** Each overlapping insertion waits until its KR 210 has stopped and settled
(re-tested at its new time); the plan is not re-made. *Bound*: the sum of every wait, each lengthening
the whole timeline (no wait can add more than itself). *Estimate*: only the rivet arms wait, the KR 210s
keep their times; per stop each rivet arm's waits add along its own insertions, and the stop lengthens by
what its latest rivet arm then ends past the bay's next transfer. s a module = (three bays of 9 + three
of 8, end to end) / 51, as the scorecard's mix.

<!-- rule -->
| Layout | pad MN/m³ | overlapping (9 / 8) | added s, bound (9 + 8) | added s, estimate | s a module: planned -> bound / estimate | gate 18.0 |
|---|---|---|---|---|---|---|
| line_k | 50 | 36 / 30 | 142.4 | 74.6 | 15.58 -> 18.37 / 17.04 | estimate passes, bound fails |
| line_k | 100 | 36 / 30 | 134.4 | 73.3 | 15.58 -> 18.22 / 17.02 | estimate passes, bound fails |
| line_k | 200 | 36 / 28 | 122.6 | 68.8 | 15.58 -> 17.99 / 16.93 | bound and estimate pass |
| line_l | 50 | 27 / 24 | 285.8 | 166.3 | 17.87 -> 23.47 / 21.13 | fails |
| line_l | 100 | 27 / 24 | 274.2 | 159.6 | 17.87 -> 23.24 / 21.00 | fails |
| line_l | 200 | 27 / 24 | 265.0 | 154.1 | 17.87 -> 23.06 / 20.89 | fails |

## R3: what an insertion tolerates and what widens it

- **The slot** (parts.md, 287, published/derived): the rivet body ≤ 6.60 mm (Howmet ABP-4U8) through the
  frame's 10 x 7 slot and the rail's 7.0 x 9.0 slot laid across each other: 7.0 mm both ways, ±0.20 mm
  when centred, less by however far the two slots sit apart. The skid's roll moves the tool across the
  tube and its pitch along it, so both 7.0 mm widths bind; neither direction is spared.
- **The nose and the rivet:** Gesipa publishes no nose lead-in or float for the GAV HF (its page names a
  sprung pressure-booster suspension, not a float); Howmet publishes no chamfer on the ABP's blind end.
  So no lead-in is claimed: today the insertion tolerates ±0.20 mm and no more.
- **Practice** (published, patents): robot blind-rivet heads carry a compensating unit that lets the setter
  move against the robot hand so the hole's edge pulls the fastener into line (US 7,685,700), or a sprung,
  ball-jointed self-centring nose (US 11,738,384); a hole-finding sensor is the alternative.
- **Float units (published):**

<!-- floats -->
| Unit | float XY | mass kg | height mm | rated | KR 10 load row with the 8 kg head (332's curves) | source |
|---|---|---|---|---|---|---|
| SCHUNK AGE-F-XY-040-1 | ±2.0 mm | 0.23 | 32.0 | 4.0 kg vertical (recommended) | 8.23 kg at Lz 131 mm: passes (9 kg curve, 133 mm) | [link](https://schunk.com/us/en/p/000000000000324920) |
| SCHUNK AGE-F-XY-063-1 | ±4.0 mm | 0.78 | 47.0 | 12.5 kg vertical (recommended) | 8.78 kg at Lz 138 mm: fails (9 kg curve ends at 133 mm) | [link](https://schunk.com/us/en/p/000000000000324940) |
| ATI L1-063 lateral compliance compensator | ±1.5 mm | 0.90 | 55.8 | 30 kg vertical re-centre | 8.90 kg at Lz 145 mm: fails (9 kg curve ends at 133 mm) | [link](https://www.ati-ia.com/Library/documents/L1-063%20LCC_Lateral_Compliance_Compensator_Flyer.pdf) |

A float needs to take the worst error, 0.59 mm at 50 MN/m³, with the rest of the ±0.20 budget: ≥ ±1 mm with
re-centring, which the AGE-F-XY-063-1 (±4) and the ATI L1-063 (±1.5) give. The AGE-F-XY-040-1 is light
enough for the diagram but rated for half the head. Stacked between flange and head, each of the two
rated units moves the head's centre past the 9 kg curve's 133 mm. The head's 8 kg already holds a 1 kg
mount (304's envelope): a float that replaces it keeps Lz near 102 mm and the load near 8 kg (ours, to be
proven in KUKA.Load, which KUKA requires for any load case anyway). If it cannot, the KR 10 is lost: the
UR10e (332: 12.5 kg, 10 kg to 150 mm) carries it at 332's +0.20 s a module, the KR 20 at ~+1.1 t.

## R4: the remedy

<!-- remedy -->
| Remedy | s a module (K) | kg in transit (K) | holds for L | verdict |
|---|---|---|---|---|
| none | 0 | 0 | no | 36 of 108 insertions see up to 0.28 mm against ±0.20 |
| timing rule | +2.64 (bound) / +1.44 (estimate) | 0 | no: L 17.87 -> 23.24 / 21.00 | the bound crosses 18.0 at 100 MN/m³ |
| **XY float on each rivet head (AGE-F-XY-063-1)** | **0** | **+3.12** (4 x 0.78) | yes, same heads | **recommended**: needs its mount folded into the head's (KR 10) |
| sensing at the insert | 0 if it tracks within the 0.3 s leg | camera exists; tracking sensor unsourced | yes | no product found that tracks a hole at 12 ms |

On **L** (one KR 210 with the two-module gripper on skid a, run 331's branch d55a3e3, not on main) only
skid a's rivet arms see it: 27 of 108 insertions overlap (9-module bays), up to 0.60 / 0.28 / 0.14 mm at 50 / 100 /
200 MN/m³; the heavier gripper swings more and its moves are longer, so the rule costs more there and the float
holds the same. L's masses for J are 326's C6 (a 7215, b 3744 kg; L has no rows).

## R5: rail and nut arms

- **rail arms** (rail along the tube by sensing, ±1.4 mm (parts.md, 287)): 30 of 57 insertions overlap; error up to 0.50 / 0.25 / 0.15 mm at 50 / 100 / 200 MN/m³ against a share of 0.35 mm: inside the tolerance at every modulus, over the share at 50 MN/m³.
- **nut arms** (socket onto the strap's M8 nut, ±1.0 mm (ours, 344)): 0 of 57 insertions overlap; error up to 0.04 / 0.02 / 0.01 mm at 50 / 100 / 200 MN/m³ against a share of 0.25 mm: inside the tolerance at every modulus.

## Sensitivity (K, 100 MN/m³)

<!-- sens -->
| Case | settle s (a / b) | worst error mm | rule bound s (9-module plan) |
|---|---|---|---|
| as above | 0.19 / 0.18 | 0.25 | 77.5 |
| ζ 0.02 | 0.73 / 0.66 | 0.27 | 105.6 |
| ζ 0.10 | 0.02 / 0.02 | 0.25 | 71.6 |
| J x 0.5 | 0.04 / 0.03 | 0.25 | 72.1 |
| J x 2 | 0.02 / 0.21 | 0.29 | 75.9 |

## Readings and assumptions

- The insertion is the approach leg (the camera's look at rest at its start, the body in its slot at its
  end): the set itself (3 s) holds the rivet in its hole and is not counted.
- Each skid rocks alone: the pad under one skid is not loaded by the other, and the rover holding the
  tube stands on its own ground. A skid does not slide (344: Fh normal 8.2 kN against ~35 kN of friction).
- The vertical part of the rocking (along the rivet's axis) is left out: it changes how far the nose
  rises, not whether it enters.
- K's pad, runners and their offsets are 344's; L is taken on the same skid design. The KR 210 base
  wrench is the torque gate's model (KUKA's links via kroshu's URDF, the 36 kg gripper and 32.4 kg module ours).
- What settles it: the pad plate load test (344), a timed insertion on a coupon with the float, and KUKA.Load.
