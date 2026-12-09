# A lighter module station for line N (task 392)

A paper study from `main` at cb4f71d. It reads line N's layout and plans
(`rover_cell/layouts/rover_cell_line_n.json`, `rover_cell/plans/rover_cell_line_n{,_m8}.json`) and
line K's for the two-arm case. It changes no layout, plan, `rows.csv` row or catalogue entry. Every
table below is printed by the script, in about 20 s, with no numpy:

    python3 -I docs/rover-cell-module-station/station.py
    python3 -I docs/rover-cell-module-station/station.py --check docs/rover-cell-module-station/README.md

`--check` exits 1 if any printed line is missing from this page. The pallets are read where they
are today; run 387 may move them.

## The answer

- **No candidate meets all three of R3's conditions together: ≥ 200 kg saved, seconds under the
  gate, and a route to a torque model. As the task defines it, the lever is closed.**
- **The one near miss is the Kawasaki BX200L.** It is 890 kg, carries 200 kg and has 154.9 kg m²
  at JT6.
  - It is the only published arm lighter than the KR 210 that carries the loaded pair within
    every published wrist limit (payload 0.77, JT6 inertia 0.61).
  - On today's base it saves **254-304 kg** with today's gripper, or **286-349 kg** with a
    lighter pair gripper. That includes the F02 controller (25 kg against the KR C5 dualcab's
    92) and the pedestal re-sized by `skid.py`.
  - It fails on the other two conditions:
    - **No torque model.** Kawasaki publishes no URDF of the BX series (its `khi_robot` covers
      RS and duAro only) and no motor torques.
    - **Seconds.** Its joints are slower (105/90/100/120/120/200 against 120/115/112/179/172/220
      °/s). Scaling N's planned moves by the speed bounds gives **+1.76 s a module**, against
      0.61 s of margin. The speed floor alone gives 0 s. The KR 210's moves take 2.55× their
      speed bound because they are torque-bound, so only the BX200L's own torques can settle the
      figure. That is the missing model again.
- **Every other route is shut by the load's inertia or by mass.**
  - The two modules alone have 58.8 kg m² about the flange axis. That is more than the A6 limit
    of every lighter 165-180 kg arm found: GP180 46.3, R-2000iC/165F 46, TX2-200 20. A lighter
    gripper cannot fix that.
  - Two one-module arms (c) weigh more in transit: −21 to −398 kg with KR 70s, −483 to −772 kg
    with GP110s. The KR 70 also cannot reach both K's pallet and the set from one base.
  - The portal (d) is 1,634 kg ±30 % on paper, against today's 1,945. That band runs from
    +180 kg heavier to 801 kg lighter, too wide to adopt.
- **What reopens the lever:** Kawasaki's dynamic data for the BX200L (link inertias and motor
  torque limits, or a URDF). With those, a line run can plan it, and R3 below is written so it
  can be taken as is. Without them, the BX200L is not adoptable.

## The load (R1 b)

Line L's method (`docs/rover-cell-line-l/README.md` R3): the gripper's mass spread evenly over its
layout boxes, plus the modules (32.4 kg, 2.382 × 1.134 × 0.030 m, published, `parts.md`) at tool
y ±0.572, 0.315 m from the flange. The script reproduces L's 95.1 kg m².

<!-- loads -->
| Load | kg | Lz m | Ix, Iy, Iz about its centre, kg m2 | Iz about the flange axis |
|---|---|---|---|---|
| pair, today's 90 kg gripper (line N) | 154.8 | 0.278 | 56.5, 39.3, 95.1 | 95.1 |
| pair, light gripper 58.0 kg (R1 b) | 122.8 | 0.285 | 46.4, 36.2, 82.1 | 82.1 |
| two modules alone | 64.8 | 0.315 | 28.2, 30.6, 58.8 | 58.8 |
| one module, K's 36 kg gripper | 68.4 | 0.283 | 4.5, 19.1, 23.4 | 23.4 |
| one module, light gripper 22.3 kg | 54.7 | 0.290 | 4.1, 17.7, 21.6 | 21.6 |

**A lighter pair gripper (derived).** Today's 90 kg is run 326's estimate ("ours"). Built from the
80/20 1530 profile that `rows.csv` already uses (2.42 lb/ft = 3.60 kg/m, [zoro](https://www.zoro.com/8020-framing-extrusion-t-slotted-15-series-1530-48/i/G6662862)),
it is 58.0 kg. The single-module version is 22.3 kg. Neither is built or tested; whether the frames
are stiff enough to hold glass flat is the open question.

<!-- grippers -->
| Light gripper part | kg | basis |
|---|---|---|
| pair: frames, 2 x 4.8 m of 80/20 1530 at 3.60 kg/m | 34.6 | derived |
| pair: cups, hoses, manifold, 2 frames | 4.0 | ours |
| pair: beam, 2 x 1.444 m of 80/20 1530 | 10.4 | derived |
| pair: spreading slide, 40 mm | 4.0 | ours |
| pair: flange adapter and standoff | 5.0 | ours |
| one module: frame, 4.8 m of 80/20 1530 | 17.3 | derived |
| one module: cups, hoses, manifold | 2.0 | ours |
| one module: flange adapter and standoff | 3.0 | ours |

## R1: the candidates

Basis: every arm figure is published at the URL in the last column, except where a note says
otherwise. Controllers:

- KR C5 dualcab 92 kg: `rows.csv`, derived, an upper bound.
- KR C5 22 kg: `rows.csv`.
- Kawasaki F02 25 kg: the F0x sheet. Which column belongs to the BX is read from the sheet's
  layout.
- ABB OmniCore V250XT 80 kg: datasheet on a distributor's host.
- Yaskawa YRC1000 70 kg: maximum.

Cables are 40 kg for a large arm and 25 kg for the KR 70 (ours, the rows' rule). The pendant is
1.1 kg (KUKA's, used for all).

**How each maker's wrist limit is checked:**

- FANUC, Yaskawa, Kawasaki, Stäubli: the inertia about A6 (the flange axis) and about A5, taken
  0.20 m behind the flange (ours).
- KUKA: the rated inertia about the load's centre, as line L did.
- ABB and Comau publish no inertia in the documents read, so only payload is checked for them.

**Which load:**

- Pair arms (a) carry today's pair. When they fail, the light-gripper figure is shown in brackets.
- The Comau NJ-130-2.0 (b) is checked with the light pair gripper.
- One-module arms (c) carry one module with K's 36 kg gripper.

<!-- r1 -->
| Maker | Arm | Arm kg | Payload kg | Reach m | Speeds A1-A6 deg/s | Wrist limits as published | Controller, kg | Load it would carry | Binds: share | URDF / motor torques | Source |
|---|---|---|---|---|---|---|---|---|---|---|---|
| KUKA | KR 210 R2700-2 (today) | 1077.0 | 210.0 | 2.701 | 120/115/112/179/172/220 | rated load inertia 105 kg m2 about the load's centre (KR 210 R2700 prime spec) | KR C5 in a dualcab, 92.0 | pair, 90 kg gripper | rated inertia 0.91 | in the catalogue: kroshu URDF + $robcor.dat (physics.md) | https://teswel.ru/upload/iblock/25d/hi001104md7ig2a0ea13s3ke45u9ovd4.pdf ; supportwop.com/IntegrationRobot/content/2-Robots/Charges_élevées(80-300kg)/KR_Quantec/KR_Quantec_prime/English_Manual_KR_QUANTEC_prime_en.pdf (run 382 / line L README) ; KR C5: https://www.leobotics.fr/wp-content/uploads/2021/05/datasheet-fiche-technique-controlleur-robot-industriel-kuka-kr-c5.pdf; controller 92 kg = dualcab 70 + controller 22 (rows.csv, derived, an upper bound) |
| KUKA | KR 120 R2700-2 (KR QUANTEC-2, same frame) | 1068.9 | 120.0 | 2.701 | 136/130/120/292/258/284 | payload 120 kg < the pair; same castings as the KR 210 | KR C5 in a dualcab, 92.0 | pair, 90 kg gripper | payload 1.29 (light gripper: payload 1.02) | kroshu URDF (kr120_r2700_2) | https://www.kuka.com/en-de/products/robotics-systems/industrial-robots/kr-quantec ; mass = sum of link masses in https://github.com/kroshu/kuka_robot_descriptions (Apache-2.0); mass is the URDF's link sum (the KR 210's sums to 1,077.4); speeds ours (not read) |
| KUKA | KR 70 R2100 (KR IONTEC) | 536.0 | 70.0 | 2.101 | 180/158/160/230/230/320 | rated 70 kg; load inertia not on the data sheet; URDF efforts A5 583, A6 339 N m | KR C5, 22.0 | one module, 36 kg gripper | payload 0.98 | published: kroshu URDF kr70_r2100 with link masses, inertias and joint efforts (Apache-2.0) | https://robodk.com/robot/KUKA/KR-70-R2100 (536 kg, third-party; run 326 the same); KR C5 22 kg: https://www.leobotics.fr/wp-content/uploads/2021/05/datasheet-fiche-technique-controlleur-robot-industriel-kuka-kr-c5.pdf ; https://github.com/kroshu/kuka_robot_descriptions (Apache-2.0) kuka_iontec_support (links sum 529.8 kg; velocities 180/158/160/230/230/320 deg/s) |
| FANUC | R-2000iC/210F | 1090.0 | 210.0 | 2.655 | 120/105/110/140/140/220 | J4/J5 1,360 N m / 147 kg m2, J6 735 N m / 82 kg m2 | R-30iB Plus, not read | pair, 90 kg gripper | A6 inertia 1.16 (light gripper: A6 inertia 1.00) | none found: no maker URDF with inertias, no motor torques | https://fanuc.co.jp/en/product/catalog/pdf/robot/RR-2000iC(E)-09a.pdf |
| FANUC | R-2000iC/165F | 1090.0 | 165.0 | 2.655 | 130/115/125/180/180/260 | J4/J5 940 N m / 89 kg m2, J6 490 N m / 46 kg m2 | R-30iB Plus, not read | pair, 90 kg gripper | A6 inertia 2.07 (light gripper: A6 inertia 1.79) | none found | https://fanuc.co.jp/en/product/catalog/pdf/robot/RR-2000iC(E)-09a.pdf |
| FANUC | M-410iC/185 (4-axis palletiser) | 1330.0 | 185.0 | 3.143 | not read | 4 axes: cannot tilt a module from the pallet's edge to flat | R-30iB Plus, not read | pair, 90 kg gripper | payload 0.84 | none found | https://www.fanucamerica.com/products/robot/m-410ic-185; 1,330 kg without its pedestal |
| Yaskawa | GP180 | 1020.0 | 180.0 | 2.702 | 125/115/125/182/175/265 | R 1,000 N m / 90 kg m2, T 618 N m / 46.3 kg m2 | YRC1000, 70.0 | pair, 90 kg gripper | A6 inertia 2.05 (light gripper: A6 inertia 1.77) | ROS-I URDF (kinematics only), no motor torques | https://www.yaskawaindia.in/admin/uploads/products/GP-Series_Medium-Large-Size-Models-1.pdf ; https://www.yaskawa.eu.com/ecosystem/productdetail/product/motoman-yrc1000_17249 (70 kg max) ; https://github.com/ros-industrial/motoman (motoman_gp110_support, motoman_gp180_support) |
| Yaskawa | GP110 | 660.0 | 110.0 | 2.236 | 140/110/130/175/175/255 | R/B 721 N m / 60 kg m2, T 294 N m / 33.7 kg m2 | YRC1000, 70.0 | one module, 36 kg gripper | A6 inertia 0.69 | ROS-I URDF (kinematics only), no motor torques | https://www.yaskawaindia.in/admin/uploads/products/GP-Series_Medium-Large-Size-Models-1.pdf ; https://www.yaskawa.eu.com/ecosystem/productdetail/product/motoman-yrc1000_17249 (70 kg max) ; https://github.com/ros-industrial/motoman (motoman_gp110_support, motoman_gp180_support) |
| Yaskawa | GP88 | 630.0 | 88.0 | 2.236 | 170/140/160/230/230/350 | R/B 408 N m / 30 kg m2, T 206 N m / 11 kg m2 | YRC1000, 70.0 | one module, 36 kg gripper | A6 inertia 2.12 | none found | https://www.yaskawaindia.in/admin/uploads/products/GP-Series_Medium-Large-Size-Models-1.pdf ; https://www.yaskawa.eu.com/ecosystem/productdetail/product/motoman-yrc1000_17249 (70 kg max) |
| ABB | IRB 5720-180/2.6 | 990.0 | 180.0 | 2.600 | 110/90/110/200/150/210 | wrist torque 980 N m at 300 mm; load inertia not on the data sheet | OmniCore V250XT, 80.0 | pair, 90 kg gripper | payload 0.86 | none found | https://carolinamotioncontrols.com/content/abb-robotics/IRB-5720/ABB-IRB-5720-Datasheet.pdf ; https://carolinamotioncontrols.com/content/abb-robotics/V250XT/ABB-OmniCore-V250XT-Datasheet.pdf |
| ABB | IRB 5720-155/2.6 LID | 1050.0 | 155.0 | 2.600 | 110/90/110/250/200/250 | wrist torque 994 N m; load inertia not on the data sheet | OmniCore V250XT, 80.0 | pair, 90 kg gripper | payload 1.00 | none found | https://carolinamotioncontrols.com/content/abb-robotics/IRB-5720/ABB-IRB-5720-Datasheet.pdf |
| Kawasaki | BX200L | 890.0 | 200.0 | 2.597 | 105/90/100/120/120/200 | JT4/JT5 1,334 N m / 199.8 kg m2, JT6 588 N m / 154.9 kg m2 | F02, 25.0 | pair, 90 kg gripper | payload 0.77 | none: khi_robot has no BX model; Kawasaki publishes no motor torques | https://kawasakirobotics.com/uploads/sites/2/2022/01/BX200L-C_F-E.pdf ; https://kawasakirobotics.com/uploads/sites/2/2022/01/F0x-E-1-1.pdf ; https://github.com/Kawasaki-Robotics/khi_robot (RS series and duAro only); 890 kg without options; F02 25 kg read from the F0x sheet's column (ours) |
| Stäubli | TX2-200 | 980.0 | 170.0 | 2.209 | 160/160/165/260/360/450 | inertia A5 50, A6 20 kg m2 | CS9, not read | pair, 90 kg gripper | A6 inertia 4.75 (light gripper: A6 inertia 4.11) | none found | https://www.staubli.com/content/dam/robotics/products/robots/tx2/TX2-200-datasheet-EN.pdf |
| Comau | NJ-130-2.0 | 740.0 | 130.0 | 2.050 | 155/105/150/200/190/230 | A4/A5 638 N m, A6 314 N m; inertia not in the catalogue | C5G, not read | pair, light gripper | payload 0.94 | none found | https://www.comau.com/wp-content/uploads/2025/07/Comau_Robotics_CompactCatalogue2025_EN.pdf |
| Comau | PAL-180-3.1 (4-axis palletiser) | 1213.0 | 180.0 | 3.100 | not read | 4 axes | C5G, not read | pair, 90 kg gripper | payload 0.86 | none found | https://www.comau.com/wp-content/uploads/2025/07/Comau_Robotics_CompactCatalogue2025_EN.pdf |
| Comau | NJ-220-2.7 | 1220.0 | 220.0 | 2.701 | 100/90/110/130/130/195 | A4/A5 1,230 N m, A6 712 N m; inertia not in the catalogue | C5G, not read | pair, 90 kg gripper | payload 0.70 | none found | https://www.comau.com/wp-content/uploads/2025/07/Comau_Robotics_CompactCatalogue2025_EN.pdf |

What the table shows:

- **(a) Pair arms lighter than 1,077 kg:**
  - Kawasaki BX200L (890 kg): passes.
  - Yaskawa GP180 (1,020 kg): fails A6, 2.05.
  - ABB IRB 5720-180/2.6 (990 kg): inertia not published; payload 0.86.
  - Stäubli TX2-200 (980 kg): fails A6, 4.75.
  - FANUC's R-2000iC/210F and /165F are heavier (1,090 kg) and fail A6. The palletisers are
    heavier still (1,213-1,330 kg) and, with four axes, cannot tilt a module from the pallet's
    edge to flat.
  - The KUKA QUANTEC-2 family shares the KR 210's frame: the KR 120 R2700-2's URDF sums to
    1,068.9 kg.
- **(b) A lighter gripper** brings the pair to 122.8 kg and 82.1 kg m². No arm is lighter and
  passes with it that does not already pass without it. The FANUC 210F reaches A6 1.00, but it
  is heavier. The Comau NJ-130-2.0 (740 kg) takes 0.94 of its payload, but Comau publishes no
  inertia limit and its 2.05 m reach is short.
- **(c) One module an arm:** the module's own 18.8 kg m² about its normal rules out every
  ≤ 90 kg-class arm with a small wrist (GP88: A6 2.12).
  - The KR 70 R2100 is the light arm with a torque route. KUKA's
    `kuka_robot_descriptions` (Apache-2.0) carries its URDF with link masses, inertias and joint
    efforts. With K's gripper it carries 0.98 of its 70 kg; with the light gripper, 0.78.
  - The GP110 (660 kg) passes the load (A6 0.69) but has no torques.
- **(d) A purpose-built portal:** see R2.
- **URDFs and torques.** Published with inertias and efforts: KR 210 (in the catalogue), KR 120,
  KR 70. Kinematics only (ROS-Industrial): Yaskawa GP110 and GP180. None found: FANUC, ABB
  IRB 5720, Kawasaki BX, Stäubli TX2-200, Comau.

## R2: reach, seconds and kilograms

### Reach from today's bases to the take and set points

The wrist centres of every take and set in the plans, through the KR 210's kinematics
(`models/arm.xml`). "Reach use" is the wrist's distance from the shoulder over the stretched arm.
The limit of 0.95 is ours (run 390's). The geometry used:

- KR 210 and KR 70: their own models.
- Other arms: the KR 210's shoulder offsets (0.33 m out, 0.645 m up; ours) and their published
  reach.

<!-- reach -->
| Station (plans) | Farthest take: wrist radius, height from the base m | Farthest set | Arm | Reach use take / set (limit 0.95) | Base needed: toward the tube, height change m |
|---|---|---|---|---|---|
| N: module_arm at (-2.30, -1.432, 1.20) | 1.653, 0.691 | 2.300, 1.319 | KR 210 R2700-2 (today) | 0.56 / 0.90 | today's |
| N: module_arm at (-2.30, -1.432, 1.20) | 1.653, 0.691 | 2.300, 1.319 | BX200L | 0.58 / 0.94 | today's |
| N: module_arm at (-2.30, -1.432, 1.20) | 1.653, 0.691 | 2.300, 1.319 | GP180 | 0.56 / 0.90 | today's |
| N: module_arm at (-2.30, -1.432, 1.20) | 1.653, 0.691 | 2.300, 1.319 | IRB 5720-180/2.6 | 0.58 / 0.94 | today's |
| K: module_arm_a/b at (-2.30, -2.004) / (2.30, -0.86), 1.20 | 1.515, 0.119 | 2.300, 1.319 | KR 210 R2700-2 (today) | 0.55 / 0.90 | today's |
| K: module_arm_a/b at (-2.30, -2.004) / (2.30, -0.86), 1.20 | 1.515, 0.119 | 2.300, 1.319 | KR 70 R2100 (KR IONTEC) | 0.73 / 1.20 | none within 1.0 m / ±0.6 m |
| K: module_arm_a/b at (-2.30, -2.004) / (2.30, -0.86), 1.20 | 1.515, 0.119 | 2.300, 1.319 | GP110 | 0.68 / 1.12 | +0.175, +0.600 |

- The BX200L reaches N's farthest set at **0.94** from today's base: the tightest margin in this
  study.
- The KR 70 cannot serve K's pallet and the set from one base. Moving the base toward the tube to
  reach the set (1.20) loses the low take (0.12 m above the base). A K-like line with KR 70s would
  need its pallets moved in, which is run 387's work.

<!-- ranges -->
Joint angles N's module arm uses (KUKA's zero), deg: A1 -92..161 (span 253), A2 -102..-49 (span 54), A3 24..156 (span 132), A4 -93..173 (span 265), A5 -80..82 (span 162), A6 -10..313 (span 323). BX200L ranges (Kawasaki's zero): JT1 ±160, JT2 +76/-60, JT3 +90/-75, JT4 ±210, JT5 ±125, JT6 ±210.

The plans use A1 up to 161° against the BX200L's ±160°. A base turned 5-10° fixes that. The other
joints' zeros differ between makers, so the line run must solve IK anew.

### Seconds

Every module-arm move and leg in both N plans (3 bays of 9 and 3 of 8: the mix), each with its
planned time and its joint-speed bound along its waypoints. Two estimates:

- **Speed-scaled:** the planned time × (the arm's bound / the KR 210's bound). This assumes the
  arm is as torque-bound as the KR 210.
- **Speed floor:** extra time only where the arm's bound exceeds the planned time.

The module arm binds the stop: idle 0, M/N steady stop 27.18 s, busy 23.76, hold 3.43
(`docs/rover-cell-line-m/README.md`). So every added second of its motion is taken to lengthen the
stop (ours). The gate leaves 0.61 s a module. That is 31.1 s over the mix, +6.3 % on the 492 s of
planned moves.

<!-- seconds -->
| Arm (plans) | Planned moves and legs, s | Speed bound KR 210 / arm, s | Speed-scaled added s | a stop | **a module, over the mix** | Speed floor added, s a module | Busy a stop after, s |
|---|---|---|---|---|---|---|---|
| KR 210 R2700-2 (today) (N) | 492.0 | 192.7 / 192.7 | 0.00 | 0.00 | **0.000** | 0.000 | 22.80 |
| BX200L (N) | 492.0 | 192.7 / 227.0 | 89.53 | 2.98 | **1.755** | 0.000 | 25.79 |
| R-2000iC/210F (N) | 492.0 | 192.7 / 199.9 | 20.35 | 0.68 | **0.399** | 0.000 | 23.48 |
| GP180 (N) | 492.0 | 192.7 / 180.0 | -32.66 | -1.09 | **-0.640** | 0.000 | 21.71 |
| IRB 5720-180/2.6 (N) | 492.0 | 192.7 / 206.0 | 35.36 | 1.18 | **0.693** | 0.000 | 23.98 |
| KR 210 R2700-2 (today) (K, module_arm_a) | 279.8 | 98.4 / 98.4 | 0.00 | 0.00 | — | 0.000 | 16.66 |
| KR 210 R2700-2 (today) (K, module_arm_b) | 287.8 | 106.6 / 106.6 | 0.00 | 0.00 | — | 0.000 | 15.66 |
| KR 70 R2100 (KR IONTEC) (K, module_arm_a) | 279.8 | 98.4 / 70.7 | -79.02 | -3.29 | — | 0.000 | 13.36 |
| KR 70 R2100 (KR IONTEC) (K, module_arm_b) | 287.8 | 106.6 / 73.2 | -89.51 | -3.32 | — | 0.000 | 12.34 |
| GP110 (K, module_arm_a) | 279.8 | 98.4 / 91.7 | -19.15 | -0.80 | — | 0.000 | 15.86 |
| GP110 (K, module_arm_b) | 287.8 | 106.6 / 94.8 | -30.79 | -1.14 | — | 0.000 | 14.52 |

<!-- stopfigs -->
N (both plans, 3 bays each): 30 stops, 51 modules; module arm busy 22.80 s a stop on average (moves, legs, takes, sets and the hold for the tacks; waits excluded). K: module_arm_a 16.66 / module_arm_b 15.66 s a stop over 24 / 27 stops.

- **The BX200L's speed bound is 17.8 % over the KR 210's** (227.0 against 192.7 s).
  - To hold the gate, the BX200L must plan within +6.3 % of today's moves. It would have to be
    about 10 % less torque-bound than the KR 210, relative to its own speeds.
  - The BX200L has much more wrist headroom: JT6 0.61 of its inertia limit against the KR 210's
    0.91 rated. Its main axes' torques are unknown.
  - Result: **0 to +1.76 s a module, best estimate unknown.**
- The GP180 would be 0.64 s a module faster, but it fails the load.
- For the record, two KR 70s at K's bases would be 3.3 s a stop faster than K's KR 210s.

<!-- kr70 -->
KR 70 R2100, one module + K's 36 kg gripper: 68.4 kg = 0.98 of 70; A5 static 314 N m = 0.54 of its 583 N m effort; A6 23.4 kg m2 about the flange axis: 15 rad/s2 at 339 N m.
KR 70 R2100, one module + light gripper: 54.7 kg = 0.78 of 70; A5 static 255 N m = 0.44 of its 583 N m effort; A6 21.6 kg m2 about the flange axis: 16 rad/s2 at 339 N m.

### Kilograms

Each figure is the module station's own rows plus everything `skid.py` sizes:

- `rows.csv`'s line N rows: arm, controller, pendant, cables, gripper.
- **Skids a and b with every pedestal**, re-sized by `docs/rover-cell-skids/skid.py`: run 381's
  allowables, pad 100 MN/m³, lightest over the runner offsets. Each case puts the candidate's
  mass, payload, reach and footprint (ours: the KR 210's 0.754 m for pair arms, 0.60 m for the
  KR 70 and GP110) in place of the KR 210's, with its rows' change on each platform.
- **N has no wrench data**, so the rule reads M's (`data/wrench_rover_cell_line_m*.csv.gz`). N's
  rows are M's (manager, turn 444). The script reproduces today's 645 kg pedestal:

<!-- check -->
skid.py on line N today (M's wrench data): module_arm pedestal 645 kg (rows.csv 645), skid a 1614.7 kg, skid b 1516.3 kg, all pedestals 1345 kg.

What a new arm's moment change from look to set would be is not known without its plans. Each
saving is therefore given twice:

- with the KR 210's moment change, an upper bound on what the pedestal must resist;
- scaled by the arms' static moments (ours), a lower bound.

<!-- kg -->
| Station | Arms | Controllers + pendants | Cables | Gripper(s) | Station rows | Module pedestal(s), skid.py | Skids a + b and other pedestals, change | **Saved in transit, kg** |
|---|---|---|---|---|---|---|---|---|
| line N today: KR 210 R2700-2, KR C5 dualcab, 90 kg pair gripper | 1077.0 | 93.1 | 40.0 | 90.0 | 1300.1 | 645.0 | 0.0 | **0.0** |
| KR 210 + light pair gripper (b) | 1077.0 | 93.1 | 40.0 | 58.0 | 1268.1 | 645.0 / 625.0 | 0.0 / 0.0 | **32.0 / 52.0** |
| Kawasaki BX200L, today's gripper (a) | 890.0 | 26.1 | 40.0 | 90.0 | 1046.1 | 645.0 / 595.0 | 0.0 / 0.0 | **254.0 / 304.0** |
| Kawasaki BX200L + light pair gripper (a+b) | 890.0 | 26.1 | 40.0 | 58.0 | 1014.1 | 645.0 / 595.0 | 0.0 / -12.9 | **286.0 / 348.9** |
| ABB IRB 5720-180/2.6, today's gripper (a) | 990.0 | 81.1 | 40.0 | 90.0 | 1201.1 | 645.0 / 625.0 | 0.0 / 0.0 | **99.0 / 119.0** |
| two KR 70 R2100 at K's bases (reach not met), light grippers (c) | 1072.0 | 46.2 | 50.0 | 44.6 | 1215.8 | 870.0 / 640.0 | 230.0 / 110.4 | **-370.7 / -21.0** |
| two KR 70 R2100 at K's bases (reach not met), K's 36 kg grippers (c) | 1072.0 | 46.2 | 50.0 | 72.0 | 1243.2 | 870.0 / 640.0 | 230.0 / 110.4 | **-398.1 / -48.5** |
| two Yaskawa GP110 at K's bases, K's 36 kg grippers (c) | 1320.0 | 142.2 | 80.0 | 72.0 | 1617.2 | 870.0 / 700.0 | 230.0 / 110.4 | **-772.1 / -482.5** |

<!-- dm -->
Each pair of figures: the arm's moment change from look to set as the KR 210's (5.07 kN m class, from M's plans: an upper bound) / scaled by its static moment (ours, a lower bound): KR 210 + light pair gripper x0.92; Kawasaki BX200L x0.86; Kawasaki BX200L + light pair gripper x0.78; ABB IRB 5720-180/2.6 x0.91; two KR 70 R2100 at K's bases x0.35; two KR 70 R2100 at K's bases x0.37; two Yaskawa GP110 at K's bases x0.46.

- **The BX200L saves 254-304 kg with today's gripper.**
  - Rows give −254.0: arm −187, controller −67, gripper 0.
  - The pedestal gives 0 to −50.
- **With the light gripper it saves 286-349 kg.**
- **Of the controller's 67 kg, 22 may not be real.** If the KR C5 dualcab's 70 kg already holds
  the 22 kg controller (unconfirmed, task 345), the KR 210's side is 70 kg. The BX200L's saving
  is then 232-327 kg. That is still ≥ 200 kg.
- **The light gripper on today's KR 210 saves 32-52 kg.** It also takes 32 kg off a torque-bound
  arm.
- **The IRB 5720-180/2.6 saves 99-119 kg.** That is under 200, and its inertia is unpublished.
- **Two one-module arms add mass in every case.** The second pedestal and skid b's new cross
  members outweigh the lighter arms.

### (d) A purpose-built portal, bounded on paper

The concept: a travelling portal over the rover lane.

- A beam across the lane from over the pallets (x −4.6) to past the tube (x +1.0).
- Two telescoping legs on runways on skids a and b, travelling along y. Pallet 0, pallet 1 and
  the set lie 2.5-3.0 m apart in y.
- A carriage with a telescoping Z (1.8 m).
- A tilt head (B), which turns a module from standing on its edge to flat, and a turn head (C).

The beam's underside clears the 4.2 m that `mechanisms-and-fastening.md` asks for over the rover.
The steel is derived from section sizes; the rest is ours. No maker's figure was found for a
telescoping-leg portal.

<!-- portal -->
| Portal part | kg | basis |
|---|---|---|
| beam, RHS 250x150x8, 5.6 m | 270.1 | derived |
| legs, 2 x (RHS 200x200x8 2.4 m + RHS 180x180x8 2.4 m), telescoping | 438.9 | derived |
| runways on skids a and b, 2 x 4.0 m at 25 kg/m | 200.0 | ours |
| leg trucks with y drives, 2 x 80 kg | 160.0 | ours |
| x carriage and telescoping Z, 1.8 m stroke | 180.0 | ours |
| tilt (B) and turn (C) heads, 2 x 40 kg | 80.0 | ours |
| servo drive cabinet, 6 axes (as today's KR C5 dualcab) | 92.0 | ours |
| energy chains and cables | 60.0 | ours |
| leg erection screw jacks, 2 x 30 kg | 60.0 | ours |
| stiffeners, plates, welds (5 % of the steel, skid.py's rule) | 35.4 | ours |
| light two-module gripper (R1 b) | 58.0 | derived |
| **total** (range ±30 %, ours: 1144-2125) | **1634.4** | against today's station 1945.1: saves 310.7 (-180 to 801) before skid changes |

<!-- stow -->
Portal beam deflection under 300 kg: 0.4 mm at mid-span (4.2 m), 1.0 mm at the 1.4 m overhang over the pallets. Stowed: legs telescoped to 2.4 m, beam (0.25 m) laid along the 6.058 m skid on its legs' outer stage: top 3.960 m on the trailer, 0.155 m under 4.115 m.

- **It stows** with its legs telescoped and the beam laid along the skid, 0.155 m under 4.115 m.
  That is tighter than today's ~0.30 m.
- **It ties the two platforms together.** They are set separately to ±100 mm and need surveyed
  runways.
- **It needs erecting on site without a crane.** That is what the screw jacks are for.
- **The planner and physics know no Cartesian mechanism.** A portal's dynamics follow from its
  masses and drive forces, so a torque route exists in principle. None is built.
- **Seconds** (Güdel FP-5 class, `mechanisms-and-fastening.md`): a 3 m move takes about 1.7 s.
  The travelling legs are heavy (ours, 1 m/s²).
- **The ±30 % band straddles today's station.** Closing it needs a mechanism-design run with
  makers' figures for the axes. This is the only candidate whose central estimate saves more
  than the BX200L (311 kg before skid changes), and it is the least certain.

## R3: recommendation

**Do not change the module station in the next line run.** No candidate saves ≥ 200 kg with
seconds that fit under the gate and a route to a torque model. Stated plainly: **this closes
the lever** as the task defines it.

**If Kawasaki supplies the BX200L's dynamic data, a line run can adopt this as written:**

| What | Value |
|---|---|
| Station | Kawasaki BX200L (890 kg, 200 kg, 2,597 mm, JT4/5/6 1,334/1,334/588 N m and 199.8/199.8/154.9 kg m²; speeds 105/90/100/120/120/200 °/s; [spec 90151-0172DED](https://kawasakirobotics.com/uploads/sites/2/2022/01/BX200L-C_F-E.pdf)), F02 controller 25 kg ([F0x](https://kawasakirobotics.com/uploads/sites/2/2022/01/F0x-E-1-1.pdf)) |
| Gripper | the light pair gripper, 58.0 kg (derived above): same frames, pitch and spreading axis as today's `pair_gripper` |
| Base | today's: (−2.30, −1.432, 1.20); yaw turned 5-10° to keep A1 inside ±160°. Pedestal by `skid.py`: 595-645 kg |
| Expected kg | −286 to −349 kg in transit; line N 7,908.0 → about 7,560-7,620 kg. −232 to −327 if the KR C5 dualcab's 70 kg includes its controller |
| Expected s | 0 to +1.76 s a module over the mix (speed floor / speed-scaled); 0.61 s of margin. Gate risk: real |
| Planner | catalogue entry `bx200l` in `arm/arm_catalog.h` (payload 200, reach 2.597, mass 890, the speeds and ranges above) and its kinematics: from a Kawasaki drawing or URDF; none is published |
| Physics | an MJCF with link masses and inertias and the motor torque limits. **Neither is published: ask Kawasaki.** Then a gate fraction for its motors, as 227 did for KUKA's |
| Checks | plan both bay sizes; the physics gate with the pair off-axis (369's step 41); the set's reach use (0.94 here, ours); C16 for the BX's arm against the rivet arms; stowing (its folded height on a 1.20 m pedestal) |

**Small, adoptable now and independent of the arm:** the light pair gripper on the KR 210 saves
32-52 kg. It also cuts the load from 154.8 to 122.8 kg and from 95.1 to 82.1 kg m². That eases
the 0.86/0.88 torque limits the KR 210's moves are timed at, which may give seconds back. It
needs a gripper test, which is not in this task.

## Tightest margins

| Margin | Value | Limit | Belongs to |
|---|---|---|---|
| BX200L reach use at N's farthest set | 0.94 | 0.95 (ours) | the recommendation, today's base |
| BX200L seconds, speed-scaled | +1.755 s a module | 0.61 s under the gate (N 17.388 s) | the recommendation: fails unless its torques do better |
| N's A1 at the wait pose / pallet 0 | 161° | BX200L JT1 ±160° | base yaw |
| KR 70 payload with K's gripper | 0.98 | 1.00 | (c), not recommended |
| Portal stowed height | 0.155 m under | 4.115 m | (d), not recommended |

## Assumptions (ours)

- Inertia for non-KUKA arms is checked about A6 and about A5 taken 0.20 m behind the flange.
- Shoulder offsets for arms without a model are the KR 210's.
- Footprints and plates for `skid.py`: 0.754 m / 40 mm for pair arms; 0.60 m / 30 mm for the
  KR 70 and GP110.
- The new arm's moment change from look to set is bracketed: the KR 210's, and that scaled by
  static moment.
- Every added second of module-arm motion lengthens the stop.
- Cables are 40 kg (25 kg for the KR 70).
- The light grippers' cups, slides and adapters are ours.
- Every portal figure except the steel is ours.
- Kawasaki's F02 column reading is ours.
- ABB's V250XT figure is on a distributor's host. Robodk's 536 kg for the KR 70 matches run 326
  and the URDF's 529.8.
