# A smaller one-module arm for line K's module places (task 412)

A desk study on `main` at d0eb96f. It reads line K (v52) as committed: the layout
(`rover_cell/layouts/rover_cell_line_k.json`), its plans (`rover_cell/plans/rover_cell_line_k{,_m8}.json`:
3 bays of 9 and 3 of 8, the mix), the KR 210's kinematics (`models/arm.xml`), `rover_cell/mass/rows.csv`,
the skid and pedestal rule (`docs/rover-cell-skids/skid.py`, run 381's allowables from K's own wrench data
in `docs/rover-cell-rivet-crosstalk/data/`). It changes no layout, plan, row or catalogue entry. Every
table and figure line below is printed, in about 70 s with no numpy, by

    python3 -I docs/rover-cell-module-arm/module_arm.py
    python3 -I docs/rover-cell-module-arm/module_arm.py --check docs/rover-cell-module-arm/README.md

`--check` exits 1 if any printed line is missing from this page. `data/` holds the four KUKA URDFs the
torque estimate reads (kroshu `kuka_robot_descriptions` d2fa437, Apache-2.0, licence beside them).

## The answer (R4)

**Keep the KR 210 R2700-2 for the next line run, and give it the light one-module gripper.**

- **No smaller arm has both published dynamics and margin at K's places.** An arm can be planned and
  gated here only with a URDF with link masses and motor torque limits.
  - Of the arms lighter than the KR 210 that can carry the module, only the **KUKA KR 70 R2100**
    (536 kg) has a URDF with masses and torque limits. The repository's own KR 210 torque limits
    come from the same source.
  - The KR 70 does not reach K's sets from K's bases (reach use 1.19 against 0.95). With its base
    0.325 m toward the tube and 0.55 m higher, and the pallets 0.325 m in, it reaches them at
    exactly 0.95. Its foot then comes within 60 mm of the rivet arm's below it (ours).
  - With K's 36 kg gripper it carries 0.98 of its 70 kg. With the light gripper it carries 0.78.
  - **It holds the module closer to its motors' limits than the KR 210 does.** At the set, gravity
    alone takes 2,894 of A2's 4,630 N m (0.63) and 945 of A3's 1,783 (0.53). The KR 210 uses
    0.47 and 0.16 of its own limits. The planner times moves at 0.87 and physics counts a motor
    at its limit as a fault.
  - **Seconds: −3.20 to +1.29 s a module over the mix with the light gripper.** The low end is
    speed-scaled, the high end torque-scaled (ours). K has 2.42 s under the gate. With K's gripper
    the high end is +3.44 s, which can break the gate.
- **What a smaller arm would buy is real, but small for faults.**
  - The KR 70 halves the moment into the skid (0.43 of the KR 210's, ours).
  - It cuts the rivet tool's cross-talk from 0.28 to about 0.12 mm. K's rivet heads already float
    ±1.40 mm (381), so most of that gain is already in hand.
  - It saves 761-1,099 kg a platform. Mass is a gate K passes by thousands of kilograms: 7,824 kg
    for both platforms, against 13,608 kg each.
  - It does not lower the pedestal: the base must go 0.55 m **up**.
- **The arms with margin cannot be gated.**
  - The ABB IRB 5710-90/2.7 (830 kg) reaches from K's bases (0.90 at the set) and saves 434-571 kg
    a platform. It is speed-scaled 2.05 s a module quicker. ABB publishes no URDF, motor torques or
    load inertia limit, and its wrist torque is used to 0.94 with K's gripper.
  - The Kawasaki BX100L/BX165L (890 kg) reach at 0.94 and save 284-411 kg a platform. Their JT6
    inertia is used to 0.52/0.47. Kawasaki publishes no BX model or motor data.
  - So these arms are what the task's "Alternatives" excludes.
- **The light gripper on the KR 210:**
  - 22.3 kg against 36 (run 392, derived, unbuilt);
  - 14-35 kg off each platform;
  - 0 to −0.45 s a module (torque-scaled, ours).
  - It is the one change that is plannable now. The run must check that it holds the glass flat:
    neither 392 nor this study tested that.

**What reopens a smaller arm:**

- ABB's or Kawasaki's dynamic data (link inertias and motor torque limits) for the IRB 5710-90/2.7
  or the BX100L. Both fit K's bases as they are.
- Or, for the KR 70, rivet arms moved out from under the module arm's base and a KUKA load check
  (KUKA.Load) of 54.7 kg / 21.6 kg m². KUKA publishes no rated load inertia for the KR 70.

**If a run plans the KR 70 R2100 anyway, it must verify these, in this order:**

1. KUKA's load check of the light-gripper load.
2. The light gripper's flatness.
3. Plan both bay sizes with the arm's own torques: the catalogue entry `kr70_r2100` and an MJCF from
   `data/kr70_r2100_macro.xacro`, with its gate fraction as task 227 did.
4. Physics torque ratios at A2/A3 at the set.
5. C16 between its taller pedestal and the rivet arms.
6. The pallets' new place (0.325 m in, 0.466 m allowed).
7. A stow pose with A2 near −170°: 1.28 m against the KR 210's 1.38 m.
8. The cross-talk tools re-run on its plans.

## The load

Run 392's method: K's 36 kg gripper (`module_gripper`, mass spread over its boxes) and the module
(32.4 kg, 2,382 x 1,134 x 30 mm, `parts.md`) 0.315 m from the flange; the light gripper is 392's
derived one-module frame of 80/20 1530.

<!-- loads -->
| Load | kg | Lz m | Ix, Iy, Iz about its centre, kg m2 | Iz about the flange axis |
|---|---|---|---|---|
| one module, K's 36 kg gripper | 68.4 | 0.283 | 4.5, 19.1, 23.4 | 23.4 |
| one module, light gripper 22.3 kg (run 392) | 54.7 | 0.290 | 4.1, 17.7, 21.6 | 21.6 |
| the module alone | 32.4 | 0.315 | 3.5, 15.3, 18.8 | 18.8 |

The module alone has 18.8 kg m² about the flange axis. That rules out every arm whose A6 limit is
below about 20 kg m², whatever the gripper. Yaskawa's GP50 and GP88 have 11, and Stäubli's TX2-200
has 20.

## R1: the candidates

Every arm figure is published at the URL in the last column, except as follows:

- **Masses of KUKA's QUANTEC arms and the KR 50:** the sum of the URDF's links.
- **KR 70's mass:** robodk's figure, within 6 kg of the URDF's.
- **Controllers:** rows.csv for KUKA, run 392's for Yaskawa, ABB and Kawasaki. FANUC's, Comau's and
  Stäubli's masses were not read, and R3 counts them as 70 kg (ours).
- **Payload at Lz 0.283 m:** derived, as the most the published A5 moment carries at the load's
  centre plus A5-to-flange. ABB's A5-to-flange is implied by its rated point. KUKA publishes its
  load diagrams only as curves, so KUKA's value comes from the URDF's A5 effort instead.
- **Load checks against wrist limits:**
  - FANUC, Yaskawa, Kawasaki: A6 inertia about the flange axis, and A5 inertia and moment about A5.
  - KUKA KR 210: rated inertia about the load's centre.
  - ABB: wrist torque only.
  - Comau: A5 moment only.

<!-- r1 -->
| Maker | Arm | Arm kg | Payload kg | Reach m | Speeds A1-A6 deg/s | Wrist limits as published | Payload at Lz 0.283 m (derived; basis) | K's gripper: binds, share | Light gripper: binds, share | Controller, kg | URDF with masses + motor torques | Source |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| KUKA | KR 210 R2700-2 (today) | 1077.0 | 210.0 | 2.701 | 120/115/112/179/172/220 | rated load inertia 105 kg m2 about the load's centre (KR QUANTEC prime spec, run 392) | 210.0; URDF A5 effort (not KUKA's diagram) | payload 0.33 | payload 0.26 | KR C5 in a dualcab, 92.0 | yes: in the catalogue and physics (kroshu URDF masses/inertias + KUKA $robcor.dat of the KR 210 prime) | https://teswel.ru/upload/iblock/25d/hi001104md7ig2a0ea13s3ke45u9ovd4.pdf ; https://www.leobotics.fr/wp-content/uploads/2021/05/datasheet-fiche-technique-controlleur-robot-industriel-kuka-kr-c5.pdf ; https://github.com/kroshu/kuka_robot_descriptions (Apache-2.0, d2fa437) |
| KUKA | KR 120 R2700-2 (KR QUANTEC) | 1068.9 | 120.0 | 2.701 | 117/111/119/190/180/260 | rated inertia not read; URDF efforts A5 1,492, A6 908 N m | 120.0; URDF A5 effort (not KUKA's diagram) | payload 0.57 | payload 0.46 | KR C5 in a dualcab, 92.0 | yes: kroshu URDF kr120_r2700_2 with link masses, inertias, efforts | https://www.kuka.com/en-de/products/robotics-systems/industrial-robots/kr-quantec ; https://github.com/kroshu/kuka_robot_descriptions (Apache-2.0, d2fa437) kuka_quantec_support (mass = link sum, speeds = URDF limits) |
| KUKA | KR 150 R3100-2 (KR QUANTEC) | 1105.5 | 150.0 | 3.100 | 105/107/114/190/180/260 | rated inertia not read; URDF efforts A5 1,461, A6 893 N m | 150.0; URDF A5 effort (not KUKA's diagram) | payload 0.46 | payload 0.36 | KR C5 in a dualcab, 92.0 | yes: kroshu URDF kr150_r3100_2 with link masses, inertias, efforts | https://www.kuka.com/en-de/products/robotics-systems/industrial-robots/kr-quantec ; https://github.com/kroshu/kuka_robot_descriptions (Apache-2.0, d2fa437) kuka_quantec_support (mass = link sum, speeds = URDF limits) |
| KUKA | KR 70 R2100 (KR IONTEC) | 536.0 | 70.0 | 2.101 | 180/158/160/230/230/320 | rated 70 kg; load inertia not on the data sheet; URDF efforts A5 583, A6 339 N m | 70.0; URDF A5 effort (not KUKA's diagram) | payload 0.98 | payload 0.78 | KR C5, 22.0 | yes: kroshu URDF kr70_r2100 with link masses, inertias, efforts | https://robodk.com/robot/KUKA/KR-70-R2100 (536 kg; URDF links 529.9) ; https://www.kuka.com/en-de/products/robotics-systems/industrial-robots/kr-iontec ; https://www.leobotics.fr/wp-content/uploads/2021/05/datasheet-fiche-technique-controlleur-robot-industriel-kuka-kr-c5.pdf ; https://github.com/kroshu/kuka_robot_descriptions (Apache-2.0, d2fa437) |
| KUKA | KR 50 R2500 (KR IONTEC) | 551.1 | 50.0 | 2.500 | 175/158/175/250/250/360 | rated 50 kg; URDF efforts A5 484, A6 339 N m | 50.0; URDF A5 effort (not KUKA's diagram) | payload 1.37 | payload 1.09 | KR C5, 22.0 | yes: kroshu URDF kr50_r2500 with link masses, inertias, efforts | https://www.kuka.com/en-de/products/robotics-systems/industrial-robots/kr-iontec ; https://www.leobotics.fr/wp-content/uploads/2021/05/datasheet-fiche-technique-controlleur-robot-industriel-kuka-kr-c5.pdf ; https://github.com/kroshu/kuka_robot_descriptions (Apache-2.0, d2fa437) kuka_iontec_support (mass = link sum) |
| Yaskawa | GP50 | 570.0 | 50.0 | 2.061 | 180/178/178/250/250/360 | R/B 216 N m / 28 kg m2, T 147 N m / 11 kg m2 | 48.1; A5 moment | A6 inertia 2.12 | A6 inertia 1.97 | YRC1000, 70.0 | no: ROS-I URDF kinematics and efforts, no link masses | https://www.yaskawaindia.in/admin/uploads/products/GP-Series_Medium-Large-Size-Models-1.pdf ; https://www.yaskawa.eu.com/ecosystem/productdetail/product/motoman-yrc1000_17249 ; https://github.com/ros-industrial/motoman (noetic-devel) |
| Yaskawa | GP88 | 630.0 | 88.0 | 2.236 | 170/140/160/230/230/350 | R/B 408 N m / 30 kg m2, T 206 N m / 11 kg m2 | 88.0; A5 moment | A6 inertia 2.12 | A6 inertia 1.97 | YRC1000, 70.0 | no: ROS-I URDF kinematics and efforts, no link masses | https://www.yaskawaindia.in/admin/uploads/products/GP-Series_Medium-Large-Size-Models-1.pdf ; https://www.yaskawa.eu.com/ecosystem/productdetail/product/motoman-yrc1000_17249 ; https://github.com/ros-industrial/motoman (noetic-devel) |
| Yaskawa | GP110 | 660.0 | 110.0 | 2.236 | 140/110/130/175/175/255 | R/B 721 N m / 60 kg m2, T 294 N m / 33.7 kg m2 | 110.0; A5 moment | A6 inertia 0.69 | A6 inertia 0.64 | YRC1000, 70.0 | no: ROS-I URDF kinematics and efforts, no link masses | https://www.yaskawaindia.in/admin/uploads/products/GP-Series_Medium-Large-Size-Models-1.pdf ; https://www.yaskawa.eu.com/ecosystem/productdetail/product/motoman-yrc1000_17249 ; https://github.com/ros-industrial/motoman (noetic-devel) |
| Yaskawa | GP180-120 | 1090.0 | 120.0 | 3.058 | 125/115/125/182/175/265 | R/B 883 N m / 79 kg m2, T 520 N m / 40 kg m2 | 120.0; A5 moment | A6 inertia 0.58 | A6 inertia 0.54 | YRC1000, 70.0 | no: ROS-I URDF kinematics and efforts, no link masses | https://www.yaskawaindia.in/admin/uploads/products/GP-Series_Medium-Large-Size-Models-1.pdf ; https://www.yaskawa.eu.com/ecosystem/productdetail/product/motoman-yrc1000_17249 ; https://github.com/ros-industrial/motoman (noetic-devel) |
| FANUC | R-1000iA/100F | 665.0 | 100.0 | 2.230 | 130/110/120/170/170/250 | J4/J5 690 N m / 57 kg m2, J6 260 N m / 32 kg m2 | 100.0; A5 moment | A6 inertia 0.73 | A6 inertia 0.68 | R-30iB Plus, not read | no: ROS-I URDF of the /80F (same frame and reach) kinematics only; no motor data | https://fanuc.co.jp/en/product/catalog/pdf/robot/RR-1000iA(E)-07b.pdf ; https://github.com/ros-industrial/fanuc (noetic-devel) fanuc_r1000ia_support (r1000ia80f) |
| FANUC | R-1000iA/130F | 675.0 | 130.0 | 2.230 | 130/110/120/170/170/250 | J4/J5 800 N m / 71 kg m2, J6 360 N m / 38 kg m2 | 130.0; A5 moment | A6 inertia 0.61 | A6 inertia 0.57 | R-30iB Plus, not read | no: ROS-I URDF of the /80F (same frame) kinematics only; no motor data | https://fanuc.co.jp/en/product/catalog/pdf/robot/RR-1000iA(E)-07b.pdf ; https://github.com/ros-industrial/fanuc (noetic-devel) fanuc_r1000ia_support (r1000ia80f) |
| FANUC | R-2000iC/125L | 1115.0 | 125.0 | 3.100 | 130/115/125/180/180/260 | J4/J5 710 N m / 72 kg m2, J6 355 N m / 40 kg m2 | 125.0; A5 moment | A6 inertia 0.58 | A6 inertia 0.54 | R-30iB Plus, not read | no: ROS-I URDF kinematics only; no motor data | https://fanuc.co.jp/en/product/catalog/pdf/robot/RR-2000iC(E)-09a.pdf ; https://github.com/ros-industrial/fanuc (noetic-devel) fanuc_r2000ic_support |
| ABB | IRB 5710-90/2.7 | 830.0 | 90.0 | 2.700 | 140/125/140/300/250/360 | wrist torque 318 N m (90 kg at 200 mm); load inertia not on the data sheet | 73.1; ABB wrist torque | wrist torque 0.94 | wrist torque 0.76 | OmniCore V250XT, 80.0 | no: no URDF, no motor data | https://carolinamotioncontrols.com/content/abb-robotics/IRB-5710/ABB-IRB-5710-Datasheet.pdf ; https://carolinamotioncontrols.com/content/abb-robotics/V250XT/ABB-OmniCore-V250XT-Datasheet.pdf |
| ABB | IRB 5710-70/2.7 LID | 885.0 | 70.0 | 2.700 | 140/125/140/300/250/360 | wrist torque 340 N m (70 kg at 200 mm); load inertia not on the data sheet | 59.9; ABB wrist torque | wrist torque 1.14 | wrist torque 0.92 | OmniCore V250XT, 80.0 | no: no URDF, no motor data | https://carolinamotioncontrols.com/content/abb-robotics/IRB-5710/ABB-IRB-5710-Datasheet.pdf ; https://carolinamotioncontrols.com/content/abb-robotics/V250XT/ABB-OmniCore-V250XT-Datasheet.pdf |
| ABB | IRB 5720-125/3.0 | 985.0 | 125.0 | 3.000 | 110/90/110/250/200/250 | wrist torque 573 N m (125 kg at 300 mm); load inertia not on the data sheet | 125.0; ABB wrist torque | payload 0.55 | payload 0.44 | OmniCore V250XT, 80.0 | no: no URDF, no motor data | https://carolinamotioncontrols.com/content/abb-robotics/IRB-5720/ABB-IRB-5720-Datasheet.pdf ; https://carolinamotioncontrols.com/content/abb-robotics/V250XT/ABB-OmniCore-V250XT-Datasheet.pdf |
| Kawasaki | BX100L | 890.0 | 100.0 | 2.597 | 105/130/130/200/160/300 | JT4/JT5 830 N m / 85 kg m2, JT6 441 N m / 45 kg m2 | 100.0; A5 moment | payload 0.68 | payload 0.55 | F02, 25.0 | no: khi_robot has no BX model; no motor data | https://kawasakirobotics.com/uploads/sites/2/2022/01/BX100L-C_F-E.pdf ; https://kawasakirobotics.com/uploads/sites/2/2022/01/F0x-E-1-1.pdf ; https://github.com/Kawasaki-Robotics/khi_robot (RS series and duAro only) |
| Kawasaki | BX165L | 890.0 | 165.0 | 2.597 | 120/110/130/170/170/280 | JT4/JT5 952 N m / 99 kg m2, JT6 491 N m / 49.5 kg m2 | 165.0; A5 moment | A6 inertia 0.47 | A6 inertia 0.44 | F02, 25.0 | no: khi_robot has no BX model; no motor data | https://kawasakirobotics.com/uploads/sites/2/2022/01/BX165L-C_F-E.pdf ; https://kawasakirobotics.com/uploads/sites/2/2022/01/F0x-E-1-1.pdf ; https://github.com/Kawasaki-Robotics/khi_robot (RS series and duAro only) |
| Kawasaki | BX130X | 920.0 | 130.0 | 2.991 | 105/90/130/200/160/300 | JT4/JT5 830 N m / 85 kg m2, JT6 441 N m / 45 kg m2 | 130.0; A5 moment | payload 0.53 | A6 inertia 0.48 | F02, 25.0 | no: khi_robot has no BX model; no motor data | https://kawasakirobotics.com/uploads/sites/2/2022/01/BX130X-C_F-E.pdf ; https://kawasakirobotics.com/uploads/sites/2/2022/01/F0x-E-1-1.pdf ; https://github.com/Kawasaki-Robotics/khi_robot (RS series and duAro only) |
| Comau | NJ-60-2.2 | 645.0 | 60.0 | 2.258 | not read | A4/A5 221 N m, A6 118 N m; inertia not in the catalogue | 46.6; A5 moment | A5 moment 1.47 | A5 moment 1.19 | C5G, not read | no: no URDF, no motor data | https://www.comau.com/wp-content/uploads/2025/07/Comau_Robotics_CompactCatalogue2025_EN.pdf |
| Comau | NJ-110-3.0 | 1070.0 | 110.0 | 2.980 | 110/110/110/190/190/230 | A4/A5 638 N m, A6 291 N m; inertia not in the catalogue | 110.0; A5 moment | payload 0.62 | payload 0.50 | C5G, not read | no: no URDF, no motor data | https://www.comau.com/wp-content/uploads/2025/07/Comau_Robotics_CompactCatalogue2025_EN.pdf |
| Comau | NJ-130-2.6 | 1050.0 | 130.0 | 2.616 | 110/110/110/190/190/230 | A4/A5 638 N m, A6 314 N m; inertia not in the catalogue | 130.0; A5 moment | payload 0.53 | payload 0.42 | C5G, not read | no: no URDF, no motor data | https://www.comau.com/wp-content/uploads/2025/07/Comau_Robotics_CompactCatalogue2025_EN.pdf |
| Stäubli | TX2-200 | 980.0 | 170.0 | 2.209 | 160/160/165/260/360/450 | inertia A5 50, A6 20 kg m2 (run 392) | no moment published | A6 inertia 1.17 | A6 inertia 1.08 | CS9, not read | no: no URDF, no motor data | https://www.staubli.com/content/dam/robotics/products/robots/tx2/TX2-200-datasheet-EN.pdf |

What it shows:

- **Too weak:** KR 50 R2500 (payload 1.09 even with the light gripper), Yaskawa GP50 and GP88 (A6
  inertia 2.0-2.1), Comau NJ-60-2.2 (A5 moment 1.2-1.5) and Stäubli TX2-200 (A6 1.1).
- **Not lighter than the KR 210 (1,077 kg):** KR 120 R2700-2 (the same castings), KR 150 R3100-2,
  GP180-120, R-2000iC/125L, NJ-110-3.0.
- **Lighter and strong enough:**
  - KR 70 R2100 (536 kg);
  - GP110 (660);
  - R-1000iA/100F and /130F (665/675);
  - IRB 5710-90/2.7 (830) and -70/2.7 LID (885);
  - BX100L/BX165L (890) and BX130X (920);
  - IRB 5720-125/3.0 and NJ-130-2.6 (985-1,050).
- **URDF with masses and motor torques:** only KUKA's arms have one (kroshu). The ROS-Industrial
  URDFs of the GP110, GP180-120 and FANUC arms carry geometry, and for Yaskawa efforts, but no link
  masses. Their effort source is not stated.
- **Run 237 closed "a lighter catalog arm for joint speed" for the old cell.** The moves were
  torque-bound, at 3.4x their speed floor, and no lighter arm's `$DYN_DAT` is public. The speed
  floor below repeats that finding: no candidate's joint speeds bind any K move (0.000 s for all).
  That is why this study adds a torque-scaled estimate for the arms that publish torques.

## R2: reach from K's bases, and seconds

**Reach.** Each take and set pose in both K plans was put through the repository's KR 210
kinematics (`models/arm.xml`). That gives the flange and tool axis of each pose. Each candidate's
wrist centre was then placed at its own A5-to-flange distance back along that axis. Reach use is
the wrist's distance from the shoulder over L2 + L3. It counts as infinite when the wrist is
inside the folded limit |L2 − L3| + 0.05 m. The limit of 0.95 is ours, from runs 390 and 392. Where
the geometry is published, these figures come from the arm's URDF:

- kroshu for KUKA;
- ROS-Industrial `motoman` for the GP110 and GP180-120;
- `fanuc` for the R-2000iC/125L and the R-1000iA, from the /80F on the same frame.

The other arms use the KR 210's shoulder and L2:L3 over their own published reach (ours).

<!-- points -->
K's takes and sets (both arms, both plans; 306 and 306 poses): flange radius from the base axis 1.027-1.730 m at 0.119-0.402 m above the base (takes), 2.300-2.300 m at 1.104-1.254 m (sets).

<!-- reach -->
| Arm | Model of its geometry | Reach use at K's bases, take / set (limit 0.95) | Base needed, pallets where they are: toward the tube, height m | Base needed, pallets moved with the base (R5) |
|---|---|---|---|---|
| KR 210 R2700-2 (today) | models/arm.xml (the repository's) = kroshu URDF | 0.55 / 0.90 | today's | today's |
| KR 120 R2700-2 (KR QUANTEC) | published URDF | 0.55 / 0.90 | today's | today's |
| KR 150 R3100-2 (KR QUANTEC) | published URDF | 0.47 / 0.77 | today's | today's |
| KR 70 R2100 (KR IONTEC) | published URDF | 0.75 / 1.19 | none within 1.0 m / ±0.6 m | +0.325, +0.550 |
| GP110 | published URDF | 0.67 / 1.14 | +0.200, +0.550 | +0.200, +0.550 |
| GP180-120 | published URDF | 0.47 / 0.77 | today's | today's |
| R-1000iA/100F | published URDF | 0.67 / 1.16 | +0.225, +0.525 | +0.225, +0.525 |
| R-1000iA/130F | published URDF | 0.67 / 1.16 | +0.225, +0.525 | +0.225, +0.525 |
| R-2000iC/125L | published URDF | inf / 0.76 | +0.000, +0.250 | +0.000, +0.250 |
| IRB 5710-90/2.7 | ours: the KR 210's shoulder, its L2:L3 over the published reach | 0.55 / 0.90 | today's | today's |
| IRB 5710-70/2.7 LID | ours: the KR 210's shoulder, its L2:L3 over the published reach | 0.55 / 0.90 | today's | today's |
| IRB 5720-125/3.0 | ours: the KR 210's shoulder, its L2:L3 over the published reach | 0.49 / 0.80 | today's | today's |
| BX100L | ours: the KR 210's shoulder, its L2:L3 over the published reach | 0.58 / 0.94 | today's | today's |
| BX165L | ours: the KR 210's shoulder, its L2:L3 over the published reach | 0.58 / 0.94 | today's | today's |
| BX130X | ours: the KR 210's shoulder, its L2:L3 over the published reach | 0.49 / 0.80 | today's | today's |
| NJ-110-3.0 | ours: the KR 210's shoulder, its L2:L3 over the published reach | 0.49 / 0.80 | today's | today's |
| NJ-130-2.6 | ours: the KR 210's shoulder, its L2:L3 over the published reach | 0.57 / 0.93 | today's | today's |

**Seconds.** Every module-arm move, approach and retreat in both plans is grouped into the cycle
that ends with each set. Two estimates are made, as in run 392:

- **Speed-scaled:** the planned time × the candidate's joint-speed bound over the KR 210's, on the
  same joint path. This assumes the candidate is as torque-bound as the KR 210.
- **Speed floor:** extra time only where the candidate's bound exceeds the planned time.

A stop's bracket:

- **Upper:** both arms' added seconds in series on the chain.
- **Lower:** only what exceeds each arm's own idle in that cycle.
- **A quicker arm:** from all of its saving down to none of it.

The steady stop is K's README's: bay 2, stop 4 at 9, 25.46 s.

<!-- seconds -->
| Arm | Steady stop: planned moves a / b, s | Added a / b, speed-scaled, s | Idle a / b, s | **Steady stop, speed-scaled bracket, s** | Steady stop, speed floor, s | **Mix, speed-scaled, s a module** | Mix, speed floor, s a module |
|---|---|---|---|---|---|---|---|
| KR 210 R2700-2 (today) | 11.20 / 10.74 | 0.00 / 0.00 | 5.15 / 5.52 | **+0.00 to +0.00** | +0.00 to +0.00 | **+0.000 to +0.000** | +0.000 to +0.000 |
| KR 120 R2700-2 (KR QUANTEC) | 11.20 / 10.74 | -0.31 / -0.00 | 5.15 / 5.52 | **-0.31 to +0.00** | +0.00 to +0.00 | **-0.094 to +0.009** | +0.000 to +0.000 |
| KR 150 R3100-2 (KR QUANTEC) | 11.20 / 10.74 | 0.41 / 0.83 | 5.15 / 5.52 | **+0.00 to +1.23** | +0.00 to +0.00 | **+0.000 to +0.725** | +0.000 to +0.000 |
| KR 70 R2100 (KR IONTEC) | 11.20 / 10.74 | -3.09 / -3.30 | 5.15 / 5.52 | **-6.38 to +0.00** | +0.00 to +0.00 | **-3.204 to +0.000** | +0.000 to +0.000 |
| GP110 | 11.20 / 10.74 | -0.67 / -1.08 | 5.15 / 5.52 | **-1.75 to +0.00** | +0.00 to +0.00 | **-0.936 to +0.000** | +0.000 to +0.000 |
| GP180-120 | 11.20 / 10.74 | -0.46 / -0.43 | 5.15 / 5.52 | **-0.89 to +0.00** | +0.00 to +0.00 | **-0.482 to +0.000** | +0.000 to +0.000 |
| R-1000iA/100F | 11.20 / 10.74 | -0.14 / -0.51 | 5.15 / 5.52 | **-0.66 to +0.00** | +0.00 to +0.00 | **-0.401 to +0.000** | +0.000 to +0.000 |
| R-1000iA/130F | 11.20 / 10.74 | -0.14 / -0.51 | 5.15 / 5.52 | **-0.66 to +0.00** | +0.00 to +0.00 | **-0.401 to +0.000** | +0.000 to +0.000 |
| R-2000iC/125L | 11.20 / 10.74 | -0.54 / -0.73 | 5.15 / 5.52 | **-1.26 to +0.00** | +0.00 to +0.00 | **-0.682 to +0.000** | +0.000 to +0.000 |
| IRB 5710-90/2.7 | 11.20 / 10.74 | -2.52 / -2.00 | 5.15 / 5.52 | **-4.52 to +0.00** | +0.00 to +0.00 | **-2.050 to +0.000** | +0.000 to +0.000 |
| IRB 5710-70/2.7 LID | 11.20 / 10.74 | -2.52 / -2.00 | 5.15 / 5.52 | **-4.52 to +0.00** | +0.00 to +0.00 | **-2.050 to +0.000** | +0.000 to +0.000 |
| IRB 5720-125/3.0 | 11.20 / 10.74 | -0.16 / 0.44 | 5.15 / 5.52 | **+0.00 to +0.44** | +0.00 to +0.00 | **+0.000 to +0.471** | +0.000 to +0.000 |
| BX100L | 11.20 / 10.74 | -0.09 / 0.88 | 5.15 / 5.52 | **+0.00 to +0.88** | +0.00 to +0.00 | **-0.000 to +0.432** | +0.000 to +0.000 |
| BX165L | 11.20 / 10.74 | -0.03 / -0.09 | 5.15 / 5.52 | **-0.11 to +0.00** | +0.00 to +0.00 | **-0.124 to +0.009** | +0.000 to +0.000 |
| BX130X | 11.20 / 10.74 | 0.21 / 1.18 | 5.15 / 5.52 | **+0.00 to +1.40** | +0.00 to +0.00 | **+0.000 to +0.790** | +0.000 to +0.000 |
| NJ-110-3.0 | 11.20 / 10.74 | 0.18 / 0.40 | 5.15 / 5.52 | **+0.00 to +0.59** | +0.00 to +0.00 | **+0.000 to +0.438** | +0.000 to +0.000 |
| NJ-130-2.6 | 11.20 / 10.74 | 0.18 / 0.40 | 5.15 / 5.52 | **+0.00 to +0.59** | +0.00 to +0.00 | **+0.000 to +0.438** | +0.000 to +0.000 |

<!-- torque -->
| Arm, load | Per joint A1-A6 at its pose for K's set, base as R2 (ours): inertia beyond it kg m2 / gravity N m / torque limit N m | **Steady stop, torque-scaled bracket, s** | **Mix, torque-scaled, s a module** |
|---|---|---|---|
| KR 210 R2700-2 (today), K's gripper | 952 / 0 / 7290; 1006 / 4215 / 8910; 188 / 1104 / 6843; 29 / 3 / 2173; 29 / 10 / 1398; 23 / 0 / 782 | **+0.00 to +0.00** | **+0.000 to +0.000** |
| KR 120 R2700-2 (KR QUANTEC), K's gripper | 1184 / 0 / 7290; 1100 / 4930 / 8910; 233 / 1889 / 7759; 29 / 13 / 2462; 29 / 1 / 1492; 23 / 0 / 908 | **+0.00 to +2.42** | **+0.041 to +1.207** |
| KR 150 R3100-2 (KR QUANTEC), K's gripper | 1180 / 0 / 7290; 1287 / 4909 / 8910; 296 / 2240 / 7539; 29 / 12 / 2431; 29 / 0 / 1461; 23 / 0 / 893 | **+0.00 to +3.07** | **+0.054 to +1.406** |
| KR 70 R2100 (KR IONTEC), K's gripper | 619 / 0 / 5529; 517 / 3136 / 4630; 177 / 1071 / 1783; 27 / 7 / 646; 27 / 1 / 583; 23 / 0 / 339 | **+0.00 to +8.88** | **+0.421 to +3.440** |
| KR 70 R2100 (KR IONTEC), light gripper | 564 / 0 / 5529; 465 / 2894 / 4630; 153 / 945 / 1783; 23 / 7 / 646; 23 / 1 / 583; 22 / 0 / 339 | **+0.00 to +4.18** | **+0.032 to +1.294** |
| KR 210 R2700-2 (today), light gripper | 878 / 0 / 7290; 931 / 3949 / 8910; 165 / 939 / 6843; 25 / 3 / 2173; 25 / 10 / 1398; 22 / 0 / 782 | **-1.01 to +0.00** | **-0.453 to +0.000** |

How to read the torque table:

- **Torque-scaled (ours):** each move's planned time × the ratio of the two arms' bang-bang floors,
  max over joints of 2√(|Δq|·I/τ_free).
  - I is everything beyond the joint plus the load, at the arm's own pose for K's set with the tool
    down.
  - τ_free is 0.87 of the motor's limit less gravity at that pose.
  - Only arms with link masses can be scaled this way: KUKA's.
- **The KR 70 with K's gripper can break the gate (+3.44 s).** With the light gripper the worst
  case is +1.29 of K's 2.42 s. A2 and A3 bind: gravity leaves the KR 70 little torque at the set.
- **The two estimates disagree in sign for the KR 70.** Only a plan with its own torques settles
  it.

<!-- gate -->
K's mix 15.58 s a module leaves 2.42 s under the 18.0 s gate over 51 modules (3 bays of 9 and 3 of 8).

## R5: if the pallets or the bases move

The pallet's place is ours to choose. Moving it in with the arm's base keeps the take where it is
relative to the arm. Then only the set and the base height decide.

<!-- r5 -->
| Arm | Pallets and base moved toward the tube by, m | Least height change of the base that reaches every take and set, m | Reach use take / set there | Its foot's edge to the rivet arm's below it, m (ours; KR 210 today 0.308) |
|---|---|---|---|---|
| KR 70 R2100 (KR IONTEC) | 0.0 | none within ±0.6 | — | 0.385 |
| KR 70 R2100 (KR IONTEC) | 0.1 | none within ±0.6 | — | 0.285 |
| KR 70 R2100 (KR IONTEC) | 0.2 | none within ±0.6 | — | 0.185 |
| KR 70 R2100 (KR IONTEC) | 0.3 | none within ±0.6 | — | 0.085 |
| KR 70 R2100 (KR IONTEC) | 0.4 | +0.275 | 0.81 / 0.95 | -0.015 |
| KR 70 R2100 (KR IONTEC) | 0.5 | +0.025 | 0.75 / 0.95 | -0.115 |
| GP110 | 0.0 | none within ±0.6 | — | 0.385 |
| GP110 | 0.1 | none within ±0.6 | — | 0.285 |
| GP110 | 0.2 | +0.550 | 0.81 / 0.95 | 0.185 |
| GP110 | 0.3 | +0.225 | 0.72 / 0.95 | 0.085 |
| GP110 | 0.4 | +0.025 | 0.67 / 0.95 | -0.015 |
| GP110 | 0.5 | +0.000 | 0.67 / 0.91 | -0.115 |
| R-1000iA/100F | 0.0 | none within ±0.6 | — | 0.385 |
| R-1000iA/100F | 0.1 | none within ±0.6 | — | 0.285 |
| R-1000iA/100F | 0.2 | none within ±0.6 | — | 0.185 |
| R-1000iA/100F | 0.3 | +0.300 | 0.73 / 0.95 | 0.085 |
| R-1000iA/100F | 0.4 | +0.100 | 0.68 / 0.95 | -0.015 |
| R-1000iA/100F | 0.5 | +0.000 | 0.67 / 0.93 | -0.115 |
| R-1000iA/130F | 0.0 | none within ±0.6 | — | 0.385 |
| R-1000iA/130F | 0.1 | none within ±0.6 | — | 0.285 |
| R-1000iA/130F | 0.2 | none within ±0.6 | — | 0.185 |
| R-1000iA/130F | 0.3 | +0.300 | 0.73 / 0.95 | 0.085 |
| R-1000iA/130F | 0.4 | +0.100 | 0.68 / 0.95 | -0.015 |
| R-1000iA/130F | 0.5 | +0.000 | 0.67 / 0.93 | -0.115 |

<!-- pallet -->
K's pallets stand at |x| 4.45 m; with a 1.15 m deep pallet (ours) their inner face is at 3.875 m, 0.516 m outside the platform's edge (3.359 m: lane 1.841 m, skid 2.438 m), so they may come in by up to 0.466 m and keep 50 mm (C16).

- **The 2.2 m arms need about 0.3-0.5 m of base move toward the tube, with the pallets.** These are
  the GP110, R-1000iA and KR 70.
- **The rivet arms then bind.** K's KR 20s stand 1.40 m out beneath each module place. A module
  arm moved more than ~0.33 m in (0.6 m foot, ours) meets their feet.
- **The KR 70 needs about 0.33 m in and 0.55 m up.** It cannot use the lower pedestal it was
  hoped for.
- **The GP110 and R-1000iA could stand on today's pedestal height** with 0.5 m in, if the rivet
  arms moved. Neither publishes dynamics.
- **The long-reach arms reach from K's bases as they are.** These are the IRB 5710, IRB 5720, the
  BX family and the NJ-130-2.6. None of them is lower.

## R3: what each changes besides seconds

Each row puts the arm on both of K's module places, at the base R2 (or R5) needs. It then re-sizes
the module pedestals, the skids and every other pedestal on the platform with `skid.py`. The
calculation does this twice:

- **Upper bound:** with the KR 210's planned look-to-set moment change (6.58 kN m from K's wrench
  data).
- **Lower bound:** with that change scaled by the arm's static moment (321's lever rule, ours).

The moment and cross-talk columns use that scale against run 349's 0.28 mm, which a KR 210 move puts
on a rivet tool at 100 MN/m³. The stowed column is the elbow in K's stow pose (A2 −140, A3 150) for
the arm's own shoulder and L2, plus the base's height change.

<!-- check -->
skid.py on line K today (K's own wrench data, 381's allowables, pad 100): module pedestals 685 / 685 kg (rows.csv 780, 344's rule); skid a 1968.5 kg, skid b 1923.5 kg; the KR 210's look-to-set moment change 6.58 kN m.

<!-- r3 -->
| Arm (K's 36 kg gripper unless named) | Base: toward the tube, height m | Arm + controller + pendant + cables, kg a platform | Module pedestal kg (skid.py), KR 210's moment / scaled | Skid and other pedestals, change kg | **Each platform, change kg** | Moment into the skid at the set, x KR 210 (ours) | Rivet-tool cross-talk, mm (KR 210 0.28) | Elbow in K's stow pose above today's base height, m (KR 210 1.38; its highest joint 1.50 by models/arm.xml) |
|---|---|---|---|---|---|---|---|---|
| KR 120 R2700-2 (KR QUANTEC) | +0.000, +0.000 | 1202.0 | 685 / 685 | +0.0 / +0.0 | **-8 to -8** | 0.99 | 0.28 | 1.38 (+0.00) |
| KR 150 R3100-2 (KR QUANTEC) | +0.000, +0.000 | 1238.6 | 780 / 780 | -1.3 / +135.9 | **+122 to +259** | 1.17 | 0.33 | 1.51 (+0.13) |
| KR 70 R2100 (KR IONTEC) | +0.325, +0.550 | 584.1 | 655 / 450 | -90.9 / -221.1 | **-747 to -1082** | 0.47 | 0.13 | 1.70 (+0.31) |
| GP110 | +0.200, +0.550 | 771.1 | 655 / 555 | +31.0 / -207.0 | **-438 to -776** | 0.57 | 0.16 | 1.65 (+0.27) |
| GP180-120 | +0.000, +0.000 | 1201.1 | 605 / 605 | -1.3 / +29.7 | **-90 to -59** | 1.14 | 0.32 | 1.39 (+0.00) |
| R-1000iA/100F | +0.225, +0.525 | 776.1 | 650 / 550 | +31.0 / -207.0 | **-438 to -776** | 0.57 | 0.16 | 1.53 (+0.15) |
| R-1000iA/130F | +0.225, +0.525 | 786.1 | 650 / 550 | +31.0 / -207.0 | **-428 to -766** | 0.58 | 0.16 | 1.53 (+0.15) |
| R-2000iC/125L | +0.000, +0.250 | 1226.1 | 870 / 870 | +29.7 / +234.9 | **+231 to +436** | 1.18 | 0.33 | 1.61 (+0.23) |
| IRB 5710-90/2.7 | +0.000, +0.000 | 951.1 | 510 / 510 | +0.1 / -136.6 | **-434 to -571** | 0.82 | 0.23 | 1.38 (-0.00) |
| IRB 5710-70/2.7 LID | +0.000, +0.000 | 1006.1 | 510 / 510 | +0.1 / -136.6 | **-379 to -516** | 0.86 | 0.24 | 1.38 (-0.00) |
| IRB 5720-125/3.0 | +0.000, +0.000 | 1106.1 | 780 / 780 | -22.4 / -1.3 | **-31 to -10** | 1.04 | 0.29 | 1.48 (+0.09) |
| BX100L | +0.000, +0.000 | 956.1 | 685 / 665 | -30.5 / -136.7 | **-284 to -411** | 0.83 | 0.23 | 1.35 (-0.03) |
| BX165L | +0.000, +0.000 | 956.1 | 685 / 665 | -30.5 / -136.7 | **-284 to -411** | 0.83 | 0.23 | 1.35 (-0.03) |
| BX130X | +0.000, +0.000 | 986.1 | 780 / 780 | -22.4 / -31.7 | **-151 to -161** | 0.98 | 0.27 | 1.47 (+0.09) |
| NJ-110-3.0 | +0.000, +0.000 | 1181.1 | 780 / 780 | -31.7 / +29.7 | **+34 to +96** | 1.10 | 0.31 | 1.47 (+0.09) |
| NJ-130-2.6 | +0.000, +0.000 | 1161.1 | 665 / 665 | +0.0 / -11.1 | **-69 to -80** | 0.95 | 0.27 | 1.36 (-0.03) |
| KR 70 R2100 (KR IONTEC) + light gripper | +0.325, +0.550 | 584.1 | 655 / 450 | -90.9 / -224.1 | **-761 to -1099** | 0.43 | 0.12 | 1.70 (+0.31) |
| IRB 5710-90/2.7 + light gripper | +0.000, +0.000 | 951.1 | 510 / 510 | +0.1 / -105.4 | **-448 to -584** | 0.78 | 0.22 | 1.38 (-0.00) |
| IRB 5710-70/2.7 LID + light gripper | +0.000, +0.000 | 1006.1 | 510 / 510 | +0.1 / -136.6 | **-393 to -529** | 0.82 | 0.23 | 1.38 (-0.00) |
| KR 210 + light gripper | +0.000, +0.000 | 1210.1 | 685 / 685 | +0.0 / -21.1 | **-14 to -35** | 0.96 | 0.27 | 1.38 (+0.00) |

<!-- kr70 -->
KR 70 R2100, one module + K's 36 kg gripper: 68.4 kg = 0.98 of 70; A5 static 314 N m = 0.54 of its 583 N m effort; A6 23.4 kg m2 about the flange axis: 15 rad/s2 at 339 N m (KR 210: 33 rad/s2 at 782 N m with K's load).
KR 70 R2100, one module + light gripper: 54.7 kg = 0.78 of 70; A5 static 255 N m = 0.44 of its 583 N m effort; A6 21.6 kg m2 about the flange axis: 16 rad/s2 at 339 N m (KR 210: 33 rad/s2 at 782 N m with K's load).

<!-- stow70 -->
KR 70 R2100 on the base R2 needs (+0.550 m up): elbow 1.70 m above today's base height in K's stow pose (A2 -140), 1.28 m with A2 at -170 (its range ends at -175): the KR 210's is 1.38 m (its highest joint 1.50 m).

What each changes:

- **Mass:** the arms under 900 kg save 280-1,100 kg a platform. K is at 7,824 kg for both platforms
  against 13,608 each, so mass buys nothing the gate needs.
- **Pedestal:** none gets lower or goes away.
  - The arms that reach from today's bases keep today's 1.2 m. skid.py sizes their pedestals at
    510-780 kg, against the KR 210's 685.
  - The arms that do not reach need 0.25-0.55 m more.
  - No arm can stand on the skid itself. Run 331's held module met the arm's own links there, and
    K's sets are 1.1-1.25 m above the base.
- **Moment and cross-talk:** the arms under 900 kg put 0.43-0.86 of the KR 210's moment into the
  skid, and 0.12-0.24 mm on a rivet tool against its ±1.40 mm float. This is a real cut, but K's float
  already absorbs the KR 210's 0.28 mm.
- **Stowing:**
  - The arms at today's base stow between 0.03 m below and 0.09 m above the KR 210's elbow height.
  - A raised base raises the stow, unless the stow pose lays the upper arm back. The KR 70 can:
    1.28 m against 1.38 m.
  - K's stow envelope across (0.014 m spare) is not changed by a smaller arm at the same base.
- **Simpler:** a KR C5 without the dualcab for the KR 70 (22 kg against 92), and a 0.6 m foot. The
  pallets move 0.3-0.5 m in, which is ours to choose.

## Tightest margins

| Margin | Value | Limit | Belongs to |
|---|---|---|---|
| KR 70 reach use at K's sets, base +0.325 in / +0.55 up | 0.95 | 0.95 (ours) | the conditional KR 70 option |
| KR 70 foot to the rivet arm's at that base | 0.060 m | 0.050 m (C16) | the conditional KR 70 option |
| KR 70 + light gripper, seconds over the mix | −3.20 to +1.29 s a module | 2.42 s under the gate | the conditional KR 70 option |
| KR 70 payload with K's gripper | 0.98 | 1.00 | why the KR 70 needs the light gripper |
| IRB 5710-90/2.7 wrist torque with K's gripper | 0.94 | 1.00 | the ungated long-reach option |

## Assumptions (ours) and what was not surveyed

- **Reach rule:** reach use ≤ 0.95 of L2 + L3, and ≥ 0.05 m beyond the fold. Arms without published
  geometry get the KR 210's shoulder and L2:L3.
- **Seconds:**
  - Speed-scaled maps the KR 210's joint paths onto the candidate's joint speeds.
  - Torque-scaled uses one pose (the set, tool down) per arm, and transverse load inertia as the
    mean of Ix and Iy.
  - Every added module-arm second may lie on the stop's chain (the upper bound).
- **Footprints:** square, 0.754 m for large arms and 0.60 m for the rest (run 392). KR 20 foot
  0.4305 m (skid.py).
- **Pallet:** 1.15 m deep across its stack.
- **Static moment:** the scale uses 321's lever rule. Cross-talk is scaled linearly from 349's.
- **Controllers not read:** FANUC's, Comau's and Stäubli's are taken as 70 kg.
- **Not surveyed:**
  - Nachi and Hyundai;
  - FANUC M-710iC/70 and M-900;
  - ABB IRB 6700 (> 1,100 kg) and IRB 4600-60/2.05 (60 kg, 2.05 m);
  - Stäubli TX200L;
  - 4-axis palletisers. They cannot tilt a module from the pallet's edge to flat (392).
- **ABB load inertias:** ABB's product specification (3HAC075188-001), which holds them, was not
  reachable (HTTP 403).
