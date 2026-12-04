# Run 176: the 8-module bay gripped at hold_2/hold_6

## Outcome

**done.** The chosen cell's 8-module variant still checks clean and plans completely with the rover gripping at `hold_2`/`hold_6`: 936/936 rows pass, and **cycle_s is 520.32 s against 520.71 s** at `hold_3`/`hold_7`. The 0.572 m CG offset puts 0.625 of the bay on the `hold_6` mast. The worst LL30 load is 3.93 kN (×2.54 of 10 kN on 124×4.3), and tip across is ≥1.87 (limit 1.33). Published 5.000 in (127.0 mm) round tube at 0.188 in wall carries the 9.472 m span (u 0.86; 0.92 on the A500 design wall) in a 416.9 kg bay. No 124 mm tube at ≥4.28 mm wall was found.

## Delivered

| Repository | Branch | Head | Landed |
|---|---|---|---|
| org-004/solar-bay-assembly | `org/176-an-8-module-bay-gripped-at` | see the last commit on the branch | no (delivery `branch`) |

On the branch, from `origin/main` d524490:
- `rover_cell/layouts/rover_cell_v4_m8_h26.json`, made by `tools/r176/mk_variant.py`. Only `rover.grips` [2,6], `angle_pin_hold` 2 and the text that names them change.
- `rover_cell/plans/rover_cell_v4_m8_h26.json`, the 3-bay plan.
- `interfaces/rover_envelope.json` with `mast_y_min` −2.860 and `mast_y_max` +1.716, on this branch only. `rover_envelope_test.cc` now asserts the new values and the 0.572 m offset in place of the symmetry. `field_placement/rover_machine.cc` now takes `hold_half` as (max − min)/2, which is still 2.288 m.
- `docs/r176/`: `bay176.py` and its output (R2), `tubes176.py` and its output (R3), the check CSV, the planner summary, the score, and the row and step diffs against `rover_cell_v4_m8`. `tools/r176/diff_checks.py` and `diff_plans.py` produce the diffs.
- `//interfaces:rover_envelope_test` and `//field_placement:field_placement_test` pass on the branch. The full suite was not run.

## Acceptance criteria

| id | result | evidence |
|---|---|---|
| AC1 | pass | `bazel run --config=agent //layout:check_layout -- rover_cell_v4_m8_h26` exits 0 with 936 pass and 0 fail (125 s). `bazel run --config=agent //layout:plan_layout -- rover_cell_v4_m8_h26 --no-early-steps --summary --out …/rover_cell/plans/rover_cell_v4_m8_h26.json` exits 0 with complete: true and 357/357 moves (689 s). `score_layout` gives cycle_s 520.32 s. |
| AC2 | pass | `python3 -I docs/r176/bay176.py` prints loads and tip for 365.3 and 400.8 kg. The full output is below. |
| AC3 | pass | `python3 -I docs/r176/tubes176.py` gives Atlas/Zekelman HSS 5.000×0.188 and ×0.250, and Wheatland galvanized 5.000 in up to 0.220 in, each with its source. For 124×≥4.28 it records "none found" and where it looked. |
| AC4 | pass | The R4 table and verdict are below. |

### R1: the check and the plan

`check_layout` lines for the variant (the whole CSV is `docs/r176/check_h26.csv`):
```
# bay time 427.2 s
# stage 1: tube moved +0.000 m along Y; rails 0-3; modules 0-2; grips bay_hold_2, bay_hold_6; 170.3 s
# stage 2: tube moved -3.432 m along Y; rails 4-6; modules 3-5; grips bay_hold_2, bay_hold_6; 128.2 s
# stage 3: tube moved -5.720 m along Y; rails 7-8; modules 6-7; grips bay_hold_2, bay_hold_6; 113.5 s
936 rows pass, 0 fail; exit 0   (rover_cell_v4_m8 re-checked here: 936 pass, bay time 427.2 s)
```
`plan_layout --summary` (excerpt from `docs/r176/plan_h26.txt`): `moves 357, moves_found 357, bay_planned_s 519.49, bay_model_s 427.22, bays 3, least_clearance_m 0.0180, least_arm_to_arm_m 0.0191, least_joint_margin_deg 5.24, complete: true`. `score_layout` prints `cycle_s 520.321844`.

**What differs from `hold_3`/`hold_7`.** 48 of 959 check rows differ (`docs/r176/check_diff_m8_vs_h26.txt`):
- The hold rows only rename the grips and the roll lock. Every grip passes at 0.300 m, and the angle-pin clearance is unchanged at 0.0145 m.
- In the rover-place variants, across +100 mm the least clearance goes from 0.0169 to 0.0187 m, because the C-arm no longer stands beside swage 4/3.
- Three module-arm wait-pose rows change by 0.0006 m.
- Every reach, approach and clearance row of a locate, pin, swage or strap bolt has the same figure.

In the plan, all 18 rover events have the same path. 96 of 486 steps change duration (`docs/r176/plan_diff_m8_vs_h26.txt`):
- On the bolt arm, the strap bolts of rails 2 and 6 now sit beside the cradles at `hold_2`/`hold_6` and take +3.10 s and +3.75 s.
- Rail 3, which sat beside `hold_3`, is freed and takes −1.93 s. The bolt arm's return to wait takes −3.56 s.
- The pin arms shift by ±1–3 s per 3 bays.

The bolt arm is off the critical chain, so cycle_s moves −0.39 s. The rover's moves do not change: stage offsets and paths are unchanged, and the rover's time does not depend on where it grips.

### R2: full output of `python3 -I docs/r176/bay176.py`
```
Run 176 R2: the bay's CG offset from the masts' midpoint; masts, cradles, tip.
Basis: pub = maker/standard, der = derived here or by the run named, ours = assumed.
Inputs: LL30 10000 N (pub, 158); clamp rated 6500 N (pub, 158); grip_force 4400 N (der, 140); moving mast mass 80 kg (ours); mu 0.3 (ours); rover 1500 kg at 0.45 m (ours, 140); track 1.1 / wheelbase 4.6 m (der, 140); 15 % = 8.53 deg; tip >= 1.33 (run 100).

== 8 mod, 124x3.0, hold_2/hold_6 ==
bay 365.3 kg (der: tube 84.9 = 8.97 kg/m x 9.472 m, 9 rails, 8 modules); payload margin to 450 kg: +84.7 kg
CG at Y 4.736 m from the plain end, 103 mm over the axis (der); masts hold_2 -2.860 / hold_6 +1.716 m from the CG, spacing 4.576; CG +0.572 m from their midpoint (der)
overhangs beyond the grips: plain end 1.876 m, neck end 3.020 m (der; the longer one sets the grip's bending stress and the first mode, 50.5 MPa / 6.40 Hz at 3.020 m on 124x3.0, run 099)
  mast at hold_2: bay share 0.375 =   1344 N (der); on the LL30 held   2129 N (0.21 of 10 kN); braking 2.0 m/s^2   2155 N (0.22); braking + 2 m/s^2 up   2589 N (0.26); margin x3.86
  mast at hold_6: bay share 0.625 =   2240 N (der); on the LL30 held   3025 N (0.30 of 10 kN); braking 2.0 m/s^2   3051 N (0.31); braking + 2 m/s^2 up   3668 N (0.37); margin x2.73
  cradles along: braking force 731 N (der); lighter cradle 1317 N down, takes half 365 N; friction capacity at grip_force 3035 N (x8.3); grip needed 0 N of 4400 (ours mu); both cradles 6355 N (x8.7)
  cradles across at 2.0 m/s^2: 274 / 457 N; mast-tip sway at 52 kN/m (der, 158): 5.3 / 8.8 mm
  clamp hold-down: the bay leaves the saddle at an upward 4.27 g / 2.96 g (grip_force 4400 N over each share, der); clamp rated 6500 N (pub) vs grip 4400 N: x1.48
  tip, pile top 1.47 m (axis 1.877, bay CG 1.980 m): across (side-shift 0.245) rigid/100/300 kN/m 2.59/2.14/2.45; along (CG +0.572 m toward the downhill wheels) 11.38/11.24/11.33  [>= 1.33]
  tip, pile top 1.66 m (axis 2.067, bay CG 2.170 m): across (side-shift 0.245) rigid/100/300 kN/m 2.43/1.99/2.29; along (CG +0.572 m toward the downhill wheels) 10.67/10.54/10.62  [>= 1.33]

== 8 mod, 124x4.3, hold_2/hold_6 ==
bay 400.8 kg (der: tube 120.4 = 12.72 kg/m x 9.472 m, 9 rails, 8 modules); payload margin to 450 kg: +49.2 kg
CG at Y 4.736 m from the plain end, 94 mm over the axis (der); masts hold_2 -2.860 / hold_6 +1.716 m from the CG, spacing 4.576; CG +0.572 m from their midpoint (der)
overhangs beyond the grips: plain end 1.876 m, neck end 3.020 m (der; the longer one sets the grip's bending stress and the first mode, 50.5 MPa / 6.40 Hz at 3.020 m on 124x3.0, run 099)
  mast at hold_2: bay share 0.375 =   1474 N (der); on the LL30 held   2259 N (0.23 of 10 kN); braking 2.0 m/s^2   2287 N (0.23); braking + 2 m/s^2 up   2747 N (0.27); margin x3.64
  mast at hold_6: bay share 0.625 =   2457 N (der); on the LL30 held   3242 N (0.32 of 10 kN); braking 2.0 m/s^2   3270 N (0.33); braking + 2 m/s^2 up   3931 N (0.39); margin x2.54
  cradles along: braking force 802 N (der); lighter cradle 1447 N down, takes half 401 N; friction capacity at grip_force 3074 N (x7.7); grip needed 0 N of 4400 (ours mu); both cradles 6460 N (x8.1)
  cradles across at 2.0 m/s^2: 301 / 501 N; mast-tip sway at 52 kN/m (der, 158): 5.8 / 9.6 mm
  clamp hold-down: the bay leaves the saddle at an upward 3.98 g / 2.79 g (grip_force 4400 N over each share, der); clamp rated 6500 N (pub) vs grip 4400 N: x1.48
  tip, pile top 1.47 m (axis 1.877, bay CG 1.971 m): across (side-shift 0.245) rigid/100/300 kN/m 2.47/2.02/2.33; along (CG +0.572 m toward the downhill wheels) 10.88/10.75/10.84  [>= 1.33]
  tip, pile top 1.66 m (axis 2.067, bay CG 2.161 m): across (side-shift 0.245) rigid/100/300 kN/m 2.31/1.87/2.17; along (CG +0.572 m toward the downhill wheels) 10.18/10.05/10.14  [>= 1.33]

== 9 mod, 124x3.0, hold_3/hold_7 (main) ==
bay 410.3 kg (der: tube 95.2 = 8.97 kg/m x 10.616 m, 10 rails, 9 modules); payload margin to 450 kg: +39.7 kg
CG at Y 5.308 m from the plain end, 103 mm over the axis (der); masts hold_3 -2.288 / hold_7 +2.288 m from the CG, spacing 4.576; CG +0.000 m from their midpoint (der)
overhangs beyond the grips: plain end 3.020 m, neck end 3.020 m (der; the longer one sets the grip's bending stress and the first mode, 50.5 MPa / 6.40 Hz at 3.020 m on 124x3.0, run 099)
  mast at hold_3: bay share 0.500 =   2013 N (der); on the LL30 held   2797 N (0.28 of 10 kN); braking 2.0 m/s^2   2827 N (0.28); braking + 2 m/s^2 up   3397 N (0.34); margin x2.94
  mast at hold_7: bay share 0.500 =   2013 N (der); on the LL30 held   2797 N (0.28 of 10 kN); braking 2.0 m/s^2   2827 N (0.28); braking + 2 m/s^2 up   3397 N (0.34); margin x2.94
  cradles along: braking force 821 N (der); lighter cradle 1983 N down, takes half 410 N; friction capacity at grip_force 3235 N (x7.9); grip needed 0 N of 4400 (ours mu); both cradles 6488 N (x7.9)
  cradles across at 2.0 m/s^2: 410 / 410 N; mast-tip sway at 52 kN/m (der, 158): 7.9 / 7.9 mm
  clamp hold-down: the bay leaves the saddle at an upward 3.19 g / 3.19 g (grip_force 4400 N over each share, der); clamp rated 6500 N (pub) vs grip 4400 N: x1.48
  tip, pile top 1.47 m (axis 1.877, bay CG 1.980 m): across (side-shift 0.245) rigid/100/300 kN/m 2.43/1.98/2.29; along (CG +0.000 m toward the downhill wheels) 11.42/11.33/11.39  [>= 1.33]
  tip, pile top 1.66 m (axis 2.067, bay CG 2.170 m): across (side-shift 0.245) rigid/100/300 kN/m 2.27/1.83/2.13; along (CG +0.000 m toward the downhill wheels) 10.68/10.60/10.65  [>= 1.33]

== 9 mod, 124x4.0, hold_3/hold_7 ==
bay 441.0 kg (der: tube 125.9 = 11.86 kg/m x 10.616 m, 10 rails, 9 modules); payload margin to 450 kg: +9.0 kg
CG at Y 5.308 m from the plain end, 96 mm over the axis (der); masts hold_3 -2.288 / hold_7 +2.288 m from the CG, spacing 4.576; CG +0.000 m from their midpoint (der)
overhangs beyond the grips: plain end 3.020 m, neck end 3.020 m (der; the longer one sets the grip's bending stress and the first mode, 50.5 MPa / 6.40 Hz at 3.020 m on 124x3.0, run 099)
  mast at hold_3: bay share 0.500 =   2163 N (der); on the LL30 held   2948 N (0.29 of 10 kN); braking 2.0 m/s^2   2978 N (0.30); braking + 2 m/s^2 up   3579 N (0.36); margin x2.79
  mast at hold_7: bay share 0.500 =   2163 N (der); on the LL30 held   2948 N (0.29 of 10 kN); braking 2.0 m/s^2   2978 N (0.30); braking + 2 m/s^2 up   3579 N (0.36); margin x2.79
  cradles along: braking force 882 N (der); lighter cradle 2133 N down, takes half 441 N; friction capacity at grip_force 3280 N (x7.4); grip needed 0 N of 4400 (ours mu); both cradles 6578 N (x7.5)
  cradles across at 2.0 m/s^2: 441 / 441 N; mast-tip sway at 52 kN/m (der, 158): 8.5 / 8.5 mm
  clamp hold-down: the bay leaves the saddle at an upward 3.03 g / 3.03 g (grip_force 4400 N over each share, der); clamp rated 6500 N (pub) vs grip 4400 N: x1.48
  tip, pile top 1.47 m (axis 1.877, bay CG 1.973 m): across (side-shift 0.245) rigid/100/300 kN/m 2.34/1.88/2.20; along (CG +0.000 m toward the downhill wheels) 11.06/10.98/11.04  [>= 1.33]
  tip, pile top 1.66 m (axis 2.067, bay CG 2.163 m): across (side-shift 0.245) rigid/100/300 kN/m 2.18/1.74/2.05; along (CG +0.000 m toward the downhill wheels) 10.33/10.25/10.31  [>= 1.33]

== summary (worst of each) ==
case | bay kg | near-mast share | worst LL30 load N (x margin) | tip across / along (worst tyres; pile 1.66 for hold_2/6, 1.47 for hold_3/7)
8 mod, 124x3.0, hold_2/hold_6 | 365.3 | 0.625 | 3668 (x2.73) | 1.99 / 10.54
8 mod, 124x4.3, hold_2/hold_6 | 400.8 | 0.625 | 3931 (x2.54) | 1.87 / 10.05
9 mod, 124x3.0, hold_3/hold_7 (main) | 410.3 | 0.500 | 3397 (x2.94) | 1.98 / 11.33
9 mod, 124x4.0, hold_3/hold_7 | 441.0 | 0.500 | 3579 (x2.79) | 1.88 / 10.98
```

Basis of each figure:
- **pub:** LL30 10 kN and SCHUNK 6.5 kN (run 158), module mass (Jinko), tube OD.
- **der:** bay masses, CG, mast shares, braking couple, tip ratios, grip_force 4.4 kN (140), mast stiffness 52 kN/m (158).
- **ours:** 80 kg of moving mast parts per LL30 (no maker's figure), μ 0.3 at the cradle pads, rover 1,500 kg with its CG at 0.45 m, 100 kN/m tyres.

Run 140's split-force form of run 100's criterion: 15 % slope, 2 m/s² out and 2 m/s² up on the bay, side-shift 0.245 m.

The longer overhang is 3.020 m, as on the 9-module bay, so the grip stress (50.5 MPa) and the first bending mode (6.40 Hz) of run 099 still hold at the `hold_6` end.

### R3: published round tubes for the 9.472 m span

Basis of the requirement: 174's reference is 9.198 m on 124×4.0 at u 1.0, and the moment goes as span². That needs S ≥ 46,478 mm³ (the task gives 46,300). 124×4.28 gives 46,576 mm³ (u 0.998).

| Tube | Source (pub) | u nominal (A500 0.93 t) | 8-module bay kg (vs 450) |
|---|---|---|---|
| 127.0×4.78 (5.000×0.188 in) HSS | Atlas Tube (Zekelman) capability chart, rounds, rev Jan 2020: 5.000 in at 0.125/0.134/0.188/0.250/0.313/0.375/0.500. Zekelman lists "torque tubing for tracking systems" | 0.861 (0.918) | 416.9 (+33.1) |
| 127.0×6.35 (5.000×0.250) HSS | same | 0.672 (0.715) | 459.6 (**−9.6**) |
| 127.0×4.19–5.59 (0.165–0.220 in), galvanized | Wheatland Tube *Solar Applications* brochure: in-line galvanized, A513 T1/2 and A500, rounds 0.706–5.000 in, wall 0.035–0.220 in. Each OD×wall pair is not confirmed | 0.967–0.750 (1.033–0.799) | 400.8–439.1 (+49–+11) |
| 127×3.0 torque tube | Tianjin Rainbow Steel, solar tracking system (114×3.0, 127×3.0) | 1.313: no | 367.4 |
| "5 in" torque tube 2.2–4.0 | Jennmar (JM Steel) | ≥1.009: no | — |
| 124×≥4.28 | **none found**. Searched Jennmar (to 4.0), Tianjin Rainbow (3.0), Kloeckner (3.5–5 in, 10–12 ga), Tata Steel NL (square, rectangular and octagonal only), Zekelman's solar page, and run 174 | — | 400.3 at 4.28 |

If the OD is 127 instead of 124 (ours, from `parts.md`):
- **Rails:** the rail's saddle arcs go from R62.5 to about R64.0.
- **Straps:** each strap gets about 4.7 mm longer round the lower half.
- **Rover cradle:** the saddle, cheeks and the SCHUNK jaws are re-cut for 127, and the cell's clearance rows must be re-run, since the tube's radius grows by 1.5 mm.
- **Joint, neck and swage:** the 127×4.78 bore is 117.4 mm, so the neck must be about 116.4 mm. That is an 8.3 % reduction on a 4.78 mm wall, against 5.6 % on 3.0 mm today: a heavier swage.
- **Joint, rivets:** the 6 blind rivets of ½ in must grip 9.6 mm, against 6.0 mm today.
- **Code:** `bay/bay_hardware.h` OD, wall and neck, and `models/bay.xml` must be regenerated.

### R4: 8 modules at `hold_2`/`hold_6` against 9 at `hold_3`/`hold_7`

| Row | 8 mod, hold_2/6 | 9 mod, hold_3/7 |
|---|---|---|
| Cell check | `rover_cell_v4_m8_h26`: 936/936 pass | `rover_cell_v4`: 1,009/1,009 pass (re-checked here; still over torque in physics, `layouts.md`) |
| cycle_s | 520.32 s (planned, 3 bays) | 536.72 s (`scores/rover_cell_v4.json`) |
| cycle_s per module | 65.04 s | 59.64 s |
| Worst mast (LL30 10 kN; braking + 2 m/s² up) | 3,668 N ×2.73 (3.0 wall); 3,931 N ×2.54 (4.3) | 3,397 N ×2.94 (3.0); 3,579 N ×2.79 (4.0) |
| Cradle: hold-down at 4.4 kN; along friction | lifts off at 2.96 g (3.0) / 2.79 g (4.3); ×8.3 / ×7.7 | 3.19 g / 3.03 g; ×7.9 / ×7.4 |
| Tip across (worst, 100 kN/m); along | 1.99 / 1.87 at pile top 1.66; along 10.5 / 10.0 | 1.98 / 1.88 at 1.47; along 11.3 / 11.0 |
| Tube and wind | 124×3.0 u 1.38 (0.85 of ref wind); 124×4.0 u 1.06 (0.97); 124×4.3 u 0.99 (unpublished); **127×4.78 u 0.86 (pub)** | 124×3.0 u 1.73 (0.76); 124×4.0 u 1.33 (0.87); none published that carries it within 450 kg (174) |
| Bay mass vs 450 kg | 365.3 (3.0), 400.8 (4.3), 416.9 (127×4.78) | 410.3 (3.0), 441.0 (4.0) |
| Pile-top cap | 1.66 m (174) | 1.47 m (169, manager) |
| Entry clearance | both directions at the 0.5 m pile offset, worst +0.584 m (174) | both directions, +0.58 m at the field model's offset (140) |

**Verdict.** The 8-module bay at `hold_2`/`hold_6` is fit to propose as the shared bay. The cell checks clean and plans at 520.32 s. Masts, cradles and tip keep margins of ×2.5 or more and ≥1.87, as close as the 9-module bay's. It carries its span at the reference wind on a published 127.0×4.78 mm round tube (416.9 kg, 33 kg under the payload). The proposal should name the tube change (OD 127, its neck and rivets) and the cost of +5.4 s per module placed in the cell.

### R5 (SHOULD): single drive or locked at each pile

Answered only partly, and only from a patent. Nextracker's US 11,984,841 "Distributed locking tracker" (priority 2020-09-08, now Nextpower):
- On a row held only at its drive, "the force of the wind collected along the very long solar tracker … is ultimately concentrated on a single pier".
- Lock-outs "on every pier, every other pier, or as many as needed" prevent "torsional instability at all wind speeds" and allow a smaller tube.

Reading (der): on a single-drive row, the free torsional length from the drive to the row's end sets galloping, not the span. Locked at each pile, the span between locks would set it. No published stow datasheet or manual from Nextracker, GameChange or Array found here ties galloping to span.

## Figures and tightest margins

| Measure | Before (hold_3/7, 8 mod) | After (hold_2/6) |
|---|---|---|
| Check rows pass | 936/936 | 936/936 |
| cycle_s | 520.71 s | 520.32 s |
| Least planned clearance | — | 0.0180 m (limit 0.015) |
| Near-mast share of the bay | 0.625 (`hold_3`: −1.716/+2.860, mirrored) | 0.625 |

Tightest margins:
1. **Joint margin 5.24°** against 5.0°, in the plan's least joint margin.
2. **Wind u 0.998** against 1.0 for 124×4.28, the thinnest 124 wall that carries the span (none published).
3. **Least planned clearance 0.0180 m** against 0.015 m, arm to bay or rover, in the plan's verifier.

Further out: the payload margin is +33.1 kg (416.9 against 450) on the 127×4.78 bay, and tip across on 124×4.3 at a 1.66 m pile top is 1.87 against 1.33.

## Deviations

- **The cell's rover is the portal form.** `rover_cell_v4_m8` reads `rover.form` "portal" (105's C-arm cradles from +X, envelope `rover_envelope_105_portal.json`). The variant inherits it, so the check covers the cradles' positions and the arms' work, not 140's body beneath the modules: no body-form layout is on main. The cell takes its grips from the layout, not from `mast_y_*`.
- **`field_placement` changed on the branch.** Changing the envelope's `mast_y` would have broken `field_placement`, which read `mast_y_max` as the half-spacing. It now uses (max − min)/2, which is still 2.288 m. That model still treats the bay as centred; the CG offset in the field is in `bay176.py` only.
- **R2 assumptions:** braking is taken along the bay's axis, and "2 m/s²" also as run 100's vertical term. The moving mast mass (80 kg) and μ 0.3 are ours. Tip is taken at a 1.66 m pile top (174's cap) for `hold_2`/`hold_6`, and at 1.47 m for 9 modules.
- **9-module comparator:** `rover_cell_v4` (9 modules, `hold_3`/`hold_7`; cycle 536.72 s), not v5.
- **Report length:** it is over 1,200 words, because AC2 requires the full script output.

## For the next run

- Check a body-form cell (branch `org/166-…` `rover_cell_r1h`) with `bay_modules` 8 and grips [2,6]. That is the rover the owner chose; this run checked the portal form only.
- Ask Wheatland or Atlas for 5.000×0.188 in-line galvanized in 9.5 m lengths and for swaging a 4.78 mm wall. Size the neck swage and the ½ in rivets' grip.
- The check (about 2 min) and the 3-bay plan (11.5 min) ran from the shared cache with no rebuild of MuJoCo. The whole R1 cost about 15 min of machine time.
- Before a C13 proposal, run the field placement (146's model) with mast_y −2.860/+1.716 and its CG offset: the near mast's stroke and sway were not simulated.

## For the library

- The 8-module bay at hold_2/6 checks 936/936 and plans at 520.32 s (`rover_cell_v4_m8_h26`, branch org/176). Only the bolt arm's rails 2, 3 and 6 change time. → `layouts.md`
- Atlas Tube's round chart lists 5.000 in at 0.188/0.250 in. 127×4.78 carries a 9.472 m span (S 54,003 mm³) in a 416.9 kg 8-module bay. → `parts.md`
- The rover_cell v4 layouts are form "portal" and read `rover_envelope_105_portal.json`, not `mast_y_*`. → `layouts.md`
