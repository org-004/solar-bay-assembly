# How much of each tool's tolerance the platform's own tilt may take (task 398)

Runs 344, 381 and 394 sized the skids and pedestals so that the base's **changing** tilt (from the
camera's look to the end of the set) takes at most **25 %** of every tolerance an arm serves. That
25 % was ours. It sets all three of C3's tightest margins (run 394: 3,503.4 kg). This study
replaces it with an error budget per tolerance (R1), states the share the base may take under
worst-case, root-sum-square and a recommended combination (R2), re-sizes C3 at those shares,
each class's share on its own arms (R3), and gives a verdict (R4).
**Basis**: *published* (a maker's figure, linked), *derived* (computed by the stated formula),
*ours* (an estimate with its reason). Line M's rows, as 394 scored C3; `light_skid.py` and
`skid.py` unchanged (this folder carries its own copies of `arm_mount()` and `stiff_ratio()`).

## Headline

- **R6 first: the module-to-rail joint along the tube (±1.40 mm) does not close even with a rigid
  base.** The joint is used twice: once when the rail arm places the rail and once when the KR 210
  sets the module. Jinko's drawing gives the module's two hole rows as **1,096 ± 2 mm** apart
  (published). With the module centred on its two rails, that alone takes **±1.00 of the joint's
  ±1.40** at each side. Added worst-case, the other terms come to 2.60 mm plus 0.22 mm of
  cross-talk, so the joint fails by 1.42 mm before the base takes anything. Combined as recommended below,
  the two bases have **0.029 mm each (2 %)**, and no skid meets that. The joint closes with 25 % at
  each base only if it is **±2.04 mm**. Run 292's fallback (7.1 x 13.5 mm rail slots, a 7.3 mm
  window, ±3.65 mm) gives ±3.65 mm. This is a finding about the cell, not the skid.
- **R2, the shares** (recommended combination: the base's own tilt and the cross-talk added
  linearly, every other term root-sum-square): **rivet arms 49 % (recommended 45 %), nut arms 71 %
  (70 %)**; KR 210 and rail arms 2 % each, so they **stay at 25 %** until the joint is fixed.
  Worst-case gives rivet 14 %, nut 44 % and the joint negative. Plain RSS gives rivet 93 %, nut
  96 % and the joint 41 % a base.
- **R3, C3: 3,503.4 kg at 25 % (reproduced); 3,474.3 kg at the recommended shares (−29.0)**. At RSS
  shares it is 3,304.2 kg (−199.1). With 292's fallback slots it is **3,206.1 kg (−297.2)**, because the
  KR 210 and rail arms could then take 80 %. At the worst-case shares, or at the joint's own 2 %,
  no skid meets.
- **R4 verdict: "25 % stands"** for the landing run. The recommended shares move C3 by −29.0 kg,
  less than 100 kg. What sets each class's share, and the measurement that would settle it, are in R4.
- **R5**: a per-class share is not worth carrying into `skid.py` now (−29 kg). It is worth −297 kg
  only together with 292's slots.

## Run it

    python3 -I docs/rover-cell-error-budget/budget.py                  # all tables, ~50 s
    python3 -I docs/rover-cell-error-budget/budget.py --check docs/rover-cell-error-budget/README.md
    python3 -I docs/rover-cell-error-budget/budget.py --no-crosstalk   # 394's cross-talk figures, ~40 s

The check recomputes every table below and C3's masses (its run at 25 % must print 3,503.4 kg).

## R1: the budgets

The terms are what uses the tolerance **between the look and the end of the set**. What the
look sees (the hole's or the rail's place, the static sag, the base's static tilt) is taken out.
Each value is a ± bound at the tool along the binding direction. *Kind* marks a term as one of:
**sys** (systematic: the same at a given hole every bay: hand-eye, the arm's geometric error,
trueness, thermal), **rnd** (random from part to part or set to set), **xt** (cross-talk: another
arm tilting this base, from 349's `crosstalk.py` on C3's skids) or **base** (the base's own
changing tilt, which is solved for).

**Which combination fits.** *Worst-case* (every term at its bound, all the same way) is a bound
nobody will meet: it needs the hand-eye error, the module's spacing and the rivet's runout all at
their limits on the same side at once. *Plain RSS* treats the base's tilt as a random term, but it
is not random. It is a deterministic function of the plan, the same leg peaks the same way every
bay, and the skid is sized to it. So plain RSS overstates the room. **Recommended**: the base's own
tilt and the cross-talk (both deterministic, sized at their worst leg) are added linearly to the
RSS of all other terms. The other terms are independent of the base and of each other, and each is
stated as a bound of like confidence. This is the usual "worst-case for bias, statistical for
scatter" rule. A miss costs a retry, not a scrap: a tip that misses its passage, or a module that
will not take its rivet, is seen and redone. So a statistical (≈ 3σ) closure is the right standard.
The systematic terms go into the RSS because their sign differs from hole to hole and from arm to
arm. If they all lined up, as worst-case assumes, a site calibration on reference holes (the
owner's calibration step) would see it and take it out.

**Rivet's tip into its passage** (381: ±1.40 mm, the float's capture of Howmet's tapered tip). The
camera is on the rivet arm's wrist and looks up at the slot from 0.35 m (ours). Then the arm moves
straight up to it.

<!-- budget-rivet -->
| Term | Who | Value ±mm | Kind | Basis |
|---|---|---|---|---|
| arm pose repeatability | rivet arm | 0.020 | rnd | published: KUKA KR 10 R1100-2: pose repeatability ±0.02 mm (ISO 9283) (https://robodk.com/robot/KUKA/KR-10-R1100-2) |
| hand-eye calibration (camera to flange) | rivet arm | 0.164 | sys | derived: Zivid's good dataset, mean residuals 0.270 mm and 0.056° over 14 poses (https://support.zivid.com/camera/support/unsatisfactory-hand-eye-calibration-results-far-distance.html): 0.270/√14 + 0.056°/√14 × 0.35 m standoff (ours) |
| arm's error over the look-to-set move | rivet arm | 0.210 | sys | ours: 0.06 % of a 0.35 m straight move; the maker publishes repeatability only, an uncalibrated arm's absolute error is ~0.5-1 mm over its envelope |
| camera trueness at the feature | rivet arm | 0.100 | sys | derived: (1 - 99.8 %) × 50 mm off the image centre (trueness: https://www.zivid.com/zivid-2-plus-m60; offset ours) |
| camera's fit of the feature's centre | rivet arm | 0.048 | rnd | derived: 0.24 mm resolution (https://www.zivid.com/zivid-2-plus-m60) / √(100/4) edge points a side (count ours) |
| rivet in the nose (body in the nose bore, pin in the jaws) | rivet arm | 0.150 | rnd | ours: Huck publishes no runout for nose 99-3305; a 6.6 mm body in its bore |
| slot edges against the seen passage (frame and rail slots) | parts | 0.100 | rnd | ours: punched/laser-cut edges and the frame slot seen through the rail's |
| float's return to centre | rivet arm | 0.010 | rnd | published: SCHUNK AGE-F-XY-063-1 repeat accuracy ±0.01 mm (https://schunk.com/us/en/p/000000000000324940) |
| float's friction | rivet arm | 0.000 | rnd | ours: its 12 N spring preload (published) re-centres it; SCHUNK publishes no friction; any rest is in its repeat accuracy |
| arm compliance under the tip's side force | rivet arm | 0.017 | rnd | derived: 16.6 N (381: the float's spring at the capture) / 1000 N/mm (arm at the tool, ours) |
| thermal: camera-to-tool chain since calibration | rivet arm | 0.023 | sys | derived: 23.1e-6/K × 0.20 m aluminium × 5 K (length and ΔT ours; over the look-to-set seconds ≈ 0) |
| cross-talk: the KR 210 moving during the insertion | base | 0.369 | xt | derived: 349's crosstalk.py on C3's skids at 25 %, 100 MN/m³ |
| **the base's own changing tilt** | base | (solved) | base | solved for: what is left |
| tolerance | | ±1.40 | | sum of the others 0.841, their RSS 0.342, cross-talk 0.369 |

**The module-to-rail joint along the tube** (287/381: ±1.40 mm: the frame's 7.0 slot ±0.20 over the
rail's 9.0 ±1.20). The rail arm places each rail with its own look (0.50 m, ours) and holds it while
the strap is tightened. The KR 210 then sets the module on two rails, centred between them. Its look
sees the module's flange and the rail's edge in one image (ours), so its hand-eye and absolute
errors cancel to first order. The module's spacing error is shared by its two joints. The rail
terms are counted at full weight (conservative: the joint sees half the difference of two
rails' errors). The rail arm's base and the KR 210's base split the room equally in mm.

<!-- budget-joint -->
| Term | Who | Value ±mm | Kind | Basis |
|---|---|---|---|---|
| module's hole rows 1,096 ± 2, split between its two joints | parts | 1.000 | rnd | published: Jinko EAGLE G7B drawing, 1,096 ± 2 (bay/sources.md S18, https://jinkosolar.us/wp-content/uploads/2025/09/30mm-EAGLE-G7B-JKM615-640N-66HL4M-BDV-F1-US.pdf); /2 derived: the module centred on its two rails |
| module's spacing at the day's temperature | parts | 0.025 | sys | derived: 23.1e-6/K × 1.096 m / 2 × 2 K (ours: the rail station scales its pitch to the frames' temperature; at ±20 K unscaled 0.25 mm) |
| tube hole pitch beyond the tab's play | parts | 0.000 | rnd | ours: the tab's ±0.93 mm play in its Ø14 hole (parts.md, derived) takes a predrilled pitch error within it |
| rail slot against the rail's gripped faces | parts | 0.100 | rnd | ours: our part, laser-cut |
| arm pose repeatability | rail arm | 0.040 | rnd | published: KUKA KR 20 R1810-2 data sheet: ±0.04 mm (ISO 9283) (https://www.scribd.com/document/607962989/0000321012-EN) |
| hand-eye calibration (camera to flange) | rail arm | 0.203 | sys | derived: Zivid's good dataset, mean residuals 0.270 mm and 0.056° over 14 poses (https://support.zivid.com/camera/support/unsatisfactory-hand-eye-calibration-results-far-distance.html): 0.270/√14 + 0.056°/√14 × 0.50 m standoff (ours) |
| arm's error over the look-to-set move | rail arm | 0.300 | sys | ours: 0.06 % of a 0.50 m straight move; the maker publishes repeatability only, an uncalibrated arm's absolute error is ~0.5-1 mm over its envelope |
| camera trueness at the feature | rail arm | 0.100 | sys | derived: (1 - 99.8 %) × 50 mm off the image centre (trueness: https://www.zivid.com/zivid-2-plus-m60; offset ours) |
| camera's fit of the feature's centre | rail arm | 0.048 | rnd | derived: 0.24 mm resolution (https://www.zivid.com/zivid-2-plus-m60) / √(100/4) edge points a side (count ours) |
| rail in its gripper | rail arm | 0.050 | rnd | ours: the jaws centre the rail along the tube |
| arm compliance under the nutrunner's feed | rail arm | 0.025 | rnd | derived: 50 N feed / 2000 N/mm (both ours) |
| thermal: camera-to-tool chain since calibration | rail arm | 0.035 | sys | derived: 23.1e-6/K × 0.30 m aluminium × 5 K (length and ΔT ours; over the look-to-set seconds ≈ 0) |
| cross-talk on the rail arm: the KR 210 moving during the hold | base | 0.195 | xt | derived: 349's crosstalk.py on C3's skids at 25 %, 100 MN/m³ |
| **the rail arm's base: own changing tilt** | rail | (solved) | base | solved for |
| arm pose repeatability | KR 210 | 0.060 | rnd | published: KUKA KR 210 R2700-2: ±0.06 mm (ISO 9283; KUKA's figure as listed) (https://encycam.com/component-library/kuka-kr_210_r2700-2) |
| arm's error over the approach leg | KR 210 | 0.120 | sys | ours: 0.06 % of a 0.20 m approach; the look sees flange and rail in one image, so hand-eye and the arm's absolute error cancel (ours) |
| camera trueness between flange and rail | KR 210 | 0.060 | sys | derived: (1 - 99.8 %) × 30 mm flange to rail feature (https://www.zivid.com/zivid-2-plus-m60; distance ours) |
| camera's fit of flange and rail edges | KR 210 | 0.068 | rnd | derived: two fits as above, √2 × 0.048 |
| module hole against its flange's seen edge | parts | 0.200 | rnd | ours: Jinko publishes the rows' spacing only |
| gripper compliance under the tack rivet's side force | KR 210 | 0.166 | rnd | derived: 16.6 N (381) / 100 N/mm cups (ours) |
| thermal over the stop (KR 210 chain) | KR 210 | 0.000 | sys | ours: the look sees module and rail together; the chain's drift between look and set (seconds) ≈ 0 |
| cross-talk on the KR 210: the small arms moving | base | 0.027 | xt | derived: the KR 20/KR 10's changing moment (344's scaled rule) × C3's pad compliance × 2.701 m reach |
| **the KR 210's base: own changing tilt** | module | (solved) | base | solved for |
| tolerance | | ±1.40 | | sum of the others 2.599, their RSS 1.120, cross-talk 0.222 |

**The same joint with UR20 rail arms** (run 391): the arm's repeatability (±0.1, UR's current sheet;
2022's preliminary ±0.05) and its stiffness change. The share moves by 0.002 mm.

<!-- budget-joint_ur20 -->
| Term | Who | Value ±mm | Kind | Basis |
|---|---|---|---|---|
| module's hole rows 1,096 ± 2, split between its two joints | parts | 1.000 | rnd | published: Jinko EAGLE G7B drawing, 1,096 ± 2 (bay/sources.md S18, https://jinkosolar.us/wp-content/uploads/2025/09/30mm-EAGLE-G7B-JKM615-640N-66HL4M-BDV-F1-US.pdf); /2 derived: the module centred on its two rails |
| module's spacing at the day's temperature | parts | 0.025 | sys | derived: 23.1e-6/K × 1.096 m / 2 × 2 K (ours: the rail station scales its pitch to the frames' temperature; at ±20 K unscaled 0.25 mm) |
| tube hole pitch beyond the tab's play | parts | 0.000 | rnd | ours: the tab's ±0.93 mm play in its Ø14 hole (parts.md, derived) takes a predrilled pitch error within it |
| rail slot against the rail's gripped faces | parts | 0.100 | rnd | ours: our part, laser-cut |
| arm pose repeatability | rail arm | 0.100 | rnd | published: UR20 tech sheet: pose repeatability ±0.1 mm (ISO 9283) (https://www.universal-robots.com/manuals/EN/DataSheets/UR20-1750_techsheet_pdf_online/UR20-1750_techsheet_en.pdf) |
| hand-eye calibration (camera to flange) | rail arm | 0.203 | sys | derived: Zivid's good dataset, mean residuals 0.270 mm and 0.056° over 14 poses (https://support.zivid.com/camera/support/unsatisfactory-hand-eye-calibration-results-far-distance.html): 0.270/√14 + 0.056°/√14 × 0.50 m standoff (ours) |
| arm's error over the look-to-set move | rail arm | 0.300 | sys | ours: 0.06 % of a 0.50 m straight move; the maker publishes repeatability only, an uncalibrated arm's absolute error is ~0.5-1 mm over its envelope |
| camera trueness at the feature | rail arm | 0.100 | sys | derived: (1 - 99.8 %) × 50 mm off the image centre (trueness: https://www.zivid.com/zivid-2-plus-m60; offset ours) |
| camera's fit of the feature's centre | rail arm | 0.048 | rnd | derived: 0.24 mm resolution (https://www.zivid.com/zivid-2-plus-m60) / √(100/4) edge points a side (count ours) |
| rail in its gripper | rail arm | 0.050 | rnd | ours: the jaws centre the rail along the tube |
| arm compliance under the nutrunner's feed | rail arm | 0.050 | rnd | derived: 50 N feed / 1000 N/mm (both ours) |
| thermal: camera-to-tool chain since calibration | rail arm | 0.035 | sys | derived: 23.1e-6/K × 0.30 m aluminium × 5 K (length and ΔT ours; over the look-to-set seconds ≈ 0) |
| cross-talk on the rail arm: the KR 210 moving during the hold | base | 0.195 | xt | derived: 349's crosstalk.py on C3's skids at 25 %, 100 MN/m³ |
| **the rail arm's base: own changing tilt** | rail | (solved) | base | solved for |
| arm pose repeatability | KR 210 | 0.060 | rnd | published: KUKA KR 210 R2700-2: ±0.06 mm (ISO 9283; KUKA's figure as listed) (https://encycam.com/component-library/kuka-kr_210_r2700-2) |
| arm's error over the approach leg | KR 210 | 0.120 | sys | ours: 0.06 % of a 0.20 m approach; the look sees flange and rail in one image, so hand-eye and the arm's absolute error cancel (ours) |
| camera trueness between flange and rail | KR 210 | 0.060 | sys | derived: (1 - 99.8 %) × 30 mm flange to rail feature (https://www.zivid.com/zivid-2-plus-m60; distance ours) |
| camera's fit of flange and rail edges | KR 210 | 0.068 | rnd | derived: two fits as above, √2 × 0.048 |
| module hole against its flange's seen edge | parts | 0.200 | rnd | ours: Jinko publishes the rows' spacing only |
| gripper compliance under the tack rivet's side force | KR 210 | 0.166 | rnd | derived: 16.6 N (381) / 100 N/mm cups (ours) |
| thermal over the stop (KR 210 chain) | KR 210 | 0.000 | sys | ours: the look sees module and rail together; the chain's drift between look and set (seconds) ≈ 0 |
| cross-talk on the KR 210: the small arms moving | base | 0.027 | xt | derived: the KR 20/KR 10's changing moment (344's scaled rule) × C3's pad compliance × 2.701 m reach |
| **the KR 210's base: own changing tilt** | module | (solved) | base | solved for |
| tolerance | | ±1.40 | | sum of the others 2.684, their RSS 1.124, cross-talk 0.222 |

**The socket onto the strap's M8 nut** (344: ±1.00 mm, ours: a socket's chamfer). The nut arms
are KR 10s on skid b.

<!-- budget-nut -->
| Term | Who | Value ±mm | Kind | Basis |
|---|---|---|---|---|
| arm pose repeatability | nut arm | 0.020 | rnd | published: KUKA KR 10 R1100-2: pose repeatability ±0.02 mm (ISO 9283) (https://robodk.com/robot/KUKA/KR-10-R1100-2) |
| hand-eye calibration (camera to flange) | nut arm | 0.164 | sys | derived: Zivid's good dataset, mean residuals 0.270 mm and 0.056° over 14 poses (https://support.zivid.com/camera/support/unsatisfactory-hand-eye-calibration-results-far-distance.html): 0.270/√14 + 0.056°/√14 × 0.35 m standoff (ours) |
| arm's error over the look-to-set move | nut arm | 0.210 | sys | ours: 0.06 % of a 0.35 m straight move; the maker publishes repeatability only, an uncalibrated arm's absolute error is ~0.5-1 mm over its envelope |
| camera trueness at the feature | nut arm | 0.100 | sys | derived: (1 - 99.8 %) × 50 mm off the image centre (trueness: https://www.zivid.com/zivid-2-plus-m60; offset ours) |
| camera's fit of the feature's centre | nut arm | 0.048 | rnd | derived: 0.24 mm resolution (https://www.zivid.com/zivid-2-plus-m60) / √(100/4) edge points a side (count ours) |
| nut on its bolt (seen by the look) | parts | 0.000 | rnd | ours: the camera sees the nut itself |
| thermal: camera-to-tool chain since calibration | nut arm | 0.023 | sys | derived: 23.1e-6/K × 0.20 m aluminium × 5 K (length and ΔT ours; over the look-to-set seconds ≈ 0) |
| cross-talk on the nut arms | base | 0.000 | xt | derived: 349's crosstalk.py on C3 (381: 0.00 mm) |
| **the base's own changing tilt** | nut | (solved) | base | solved for |
| tolerance | | ±1.00 | | sum of the others 0.565, their RSS 0.290, cross-talk 0.000 |

**Rows by basis** (rivet, joint and nut tables, 45 rows; the UR20 table repeats the joint's with one
row changed): **6 published, 22 derived, 13 ours, 4 solved for** (the base rows). Every row has a
basis. The published rows are the four arms' repeatability (KUKA, UR), the float's repeat accuracy
(SCHUNK) and the module's hole-row spacing (Jinko). The derived rows rest on Zivid's published
trueness (> 99.8 %), its spatial resolution (0.24 mm) and its published hand-eye residuals (a good
dataset: 0.270 mm and 0.056° mean over 14 poses). Zivid says the residuals measure consistency, not
accuracy. They are used here as the scatter of one pose, and the solution's error is taken as that
scatter over √14.

## R2: the shares

<!-- shares -->
| Tolerance | Class(es) | ±mm | Others: sum / RSS | Cross-talk | Base room each, mm: worst-case / RSS / recommended (base + cross-talk linear, others RSS) | Share: worst-case / RSS / recommended | Largest term (mm) |
|---|---|---|---|---|---|---|---|
| rivet | rivet | 1.40 | 0.841 / 0.342 | 0.369 | 0.190 / 1.307 / 0.689 | 13.6 % / 93.3 % / 49.2 % | cross-talk: the KR 210 moving during the insertion (0.369, derived) |
| joint | rail + module | 1.40 | 2.599 / 1.120 | 0.222 | -0.711 / 0.573 / 0.029 | -50.8 % / 40.9 % / 2.1 % | module's hole rows 1,096 ± 2, split between its two joints (1.000, published) |
| joint_ur20 | rail + module | 1.40 | 2.684 / 1.124 | 0.222 | -0.753 / 0.569 / 0.027 | -53.8 % / 40.6 % / 1.9 % | module's hole rows 1,096 ± 2, split between its two joints (1.000, published) |
| nut | nut | 1.00 | 0.565 / 0.290 | 0.000 | 0.435 / 0.957 / 0.710 | 43.5 % / 95.7 % / 71.0 % | arm's error over the look-to-set move (0.210, ours) |

**Recommended per class:**

| Class (arms) | Recommended share | Why |
|---|---|---|
| rivet (4 x KR 10) | **45 %** (0.63 mm) | the recommended combination gives 49.2 %, rounded down to 5 %. It still closes with the cross-talk recomputed on the re-sized skid (margins below) |
| nut (2 x KR 10) | **70 %** (0.70 mm) | 71.0 %, rounded down. The tolerance itself (±1.00) is ours, from 344 |
| rail (2 x KR 20) | **25 %, held** | the joint leaves 2 % a base, and no skid meets that. A stiffer skid cannot close a tolerance the module's own spacing nearly fills. Keep 344's figure until the joint is fixed (R6) |
| module (KR 210) | **25 %, held** | as the rail. With 292's slots both may take 80 % (1.15 mm each) |

**Sensitivity** (the recommended combination's room for each base, every *ours* row scaled; and the joint without
its published spacing term, at 292's slots, and the tolerance it needs):

<!-- sens -->
| Case | rivet | joint (each base) | nut |
|---|---|---|---|
| every 'ours' row x0.0 | 0.830 mm (59 %) | 0.065 mm (5 %) | 0.800 mm (80 %) |
| every 'ours' row x0.5 | 0.787 mm (56 %) | 0.056 mm (4 %) | 0.774 mm (77 %) |
| every 'ours' row x1.0 | 0.689 mm (49 %) | 0.029 mm (2 %) | 0.710 mm (71 %) |
| every 'ours' row x2.0 | 0.442 mm (32 %) | -0.068 mm (-5 %) | 0.535 mm (53 %) |
| joint with the module's spacing term at 0 | - | 0.337 mm (24 %) | - |
| joint at 292's fallback slots (±3.65 mm) | - | 1.154 mm (82 % of 1.40) | - |
| joint tolerance that closes with 25 % (0.35 mm) at each base | - | ±2.04 mm needed | - |

The rivet's share stays between 32 % and 59 % for any scaling of the *ours* rows from 0 to 2. The
joint stays under 5 % for every scaling: what closes it is published. Without the module's spacing
term the joint would leave 24 % a base, close to 344's 25 %.

## R3: C3 at those shares

C3 is `light_skid.py`'s concept (runner section free, deck lowered) on `rover_cell_line_m`, with
381's allowables and 386's pad (100 MN/m³). Each class's share applies to its own arms:

<!-- masses -->
| Shares | rivet | rail | module | nut | C3 skids + pedestals kg | vs 25 % |
|---|---|---|---|---|---|---|
| 25 % every class (394) | 25.0 % | 25.0 % | 25.0 % | 25.0 % | 3,503.4 | +0.0 |
| worst-case | 13.6 % | 0.0 % | 0.0 % | 43.5 % | no skid meets | - |
| RSS | 93.3 % | 40.9 % | 40.9 % | 95.7 % | 3,304.2 | -199.1 |
| budget's own (recommended method, unrounded) | 49.2 % | 2.1 % | 2.1 % | 71.0 % | no skid meets | - |
| recommended, the joint at 292's fallback slots | 45.0 % | 80.0 % | 80.0 % | 70.0 % | 3,206.1 | -297.2 |
| **recommended** | 45.0 % | 25.0 % | 25.0 % | 70.0 % | 3,474.3 | -29.0 |

The rivet and nut arms' mounts are light (KR 10 pedestals, 60 kg). Raising their share saves 29 kg.
The mass is in the KR 210's mount and the rail arms', which the joint holds at 25 %. With
292's slots they may take 80 %: −297.2 kg against 25 %, more than the manager's 50 % run (−229).

**C3's margins at the recommended shares** (the tightest, smallest fraction left first; each budget's
closure uses the cross-talk recomputed on this skid):

<!-- margins -->
| Margin at the recommended shares | Value | Limit | Fraction left |
|---|---|---|---|
| joint budget closed (own 0.674 + cross-talk 0.250 + others' RSS 1.120) | 2.043 mm | 1.40 mm | -0.460 |
| rivet budget closed (own 0.610 + cross-talk 0.413 + others' RSS 0.342) | 1.366 mm | 1.40 mm | 0.025 |
| rail arms' own changing tilt at the tool (skid a), share 25 % | 0.340 mm | 0.350 mm | 0.028 |
| rivet arms' own changing tilt at the tool (skid b), share 45 % | 0.610 mm | 0.630 mm | 0.031 |
| module arms' own changing tilt at the tool (skid a), share 25 % | 0.333 mm | 0.350 mm | 0.047 |
| skid b's runner deflection on its ends | 16.7 mm | 20.2 mm | 0.171 |

The three tightest margins of the skid at the recommended shares:

- the **rivet budget's closure**: 1.366 of 1.40 mm. The cross-talk grows from 0.369 to 0.413 mm on
  the lighter rivet mounts.
- the **rail arms'** own changing tilt: 0.340 of 0.350 mm.
- the **rivet arms'** own changing tilt: 0.610 of 0.630 mm.

The joint's closure (2.043 of 1.40 mm) is negative at every share. It is R6's finding, not a skid
margin.

## R4: verdict

**"25 % stands."** The recommended shares move C3 by **−29.0 kg** (less than 100 kg either way).
The share that would matter is the KR 210's and the rail arms', and their tolerance does not close
at any share until the joint is fixed.

| Class | Term that sets its share | The one measurement that settles it |
|---|---|---|
| rivet | the cross-talk (0.37-0.41 mm, derived), then the KR 10's error over its 0.35 m look-to-set move (0.21, ours) and the hand-eye (0.16) | a look-and-insert test on a rigid floor: 50 looks and moves of a KR 10 with a Zivid to a 7 mm slot, the tip's offset measured with the float locked. That measures every non-base term at once |
| nut | the KR 10's error over the move (0.21, ours) | the same test on the nut |
| rail and module | the module's hole-row spacing, 1,096 ± 2 mm (published), ±1.00 at each joint | **measure the hole-row spacing of one pallet of modules** (36, a tape or the KR 210's camera). Even with no spacing error the joint leaves 24 % a base (0.337 mm). At a measured spread of ±1.0 mm it leaves 17 % (0.234), and at ±0.6 mm 21 % (0.296). Below 25 % C3 grows (the manager's 15 % run: +488 kg), so 292's slots remain the fix |

## R5: carrying a per-class share into `skid.py`

Not now: −29.0 kg. If 292's slots are adopted it is worth −297.2 kg, and the code change is small. `skid.py`: give each `CLASSES` entry a `share` (default
`SHARE`), and use `cls.get("share", SHARE)` in place of `SHARE` in `allowable()`, `arm_mount()`,
`md_r1()`, `md_cross()`, `md_skid()` and `main()`'s summary. `light_skid.py` (or whichever file lands
C3): the same in `arm_mount()` and `stiff_ratio()`. Then re-run 349's `crosstalk()` on the re-sized
skid and check each budget's closure. This file's `arm_mount()`, `stiff_ratio()` and `xt_of()` are
that code.

## Assumptions and readings

- **Ours** (each in its row): the look standoffs (0.35 / 0.50 m, KR 210 0.20 m approach), the arm's
  error over a move (0.06 % of it), the feature 50 mm off the image centre, 100 edge points, the
  aluminium chain lengths and 5 K, the rivet's runout in its nose (0.15 mm), the slot edges (0.10),
  the module hole against its flange's edge (0.20), the cups' 100 N/mm, the arms' stiffness, the
  nutrunner's 50 N feed, and the rail station scaling its pitch to the frames' temperature (else
  0.25 mm at ±20 K).
- The KR 210's look sees the flange and the rail together. If it saw only the rails, its hand-eye
  (0.23 mm at 0.6 m) and its move error would be added, and the joint would be worse.
- Line M's UR20 successor (391) changes one row and not the answer.
- Out of scope and untouched: `skid.py`, `rows.csv`, the layout, the tolerances themselves. R6 names
  the joint's tolerance as the cell's problem and does not re-derive it.
