# A lighter rail arm for line M (task 390)

A paper study, on `main` at f50432f: can a published arm lighter than the KR 20 R1810-2 (255 kg) take,
set and hold line M's 850 mm rail, and what would it save in transit? Nothing here changes a layout,
plan, `rows.csv` or the catalogue. Every table below is printed by
`python3 -I docs/rover-cell-rail-arm/rail_arm.py` (about 15 s) and checked against this page by
`python3 -I docs/rover-cell-rail-arm/rail_arm.py --check docs/rover-cell-rail-arm/README.md`.

**Answer.** **The UR20** (Universal Robots, 64 kg, 20 kg payload, 1.75 m reach) is the only arm in
the survey that does all of this:

- it carries the rail with today's 10 kg gripper;
- it reaches the take and set points from today's bases;
- its torque model has a published route.

It saves **573.6 kg in transit** for the two rail arms:

- the rows drop by 400.6 kg;
- skid a and its pedestals drop by 173.0 kg (pedestals 170 → 85 kg each).

Line M would go from 7,908.0 to about 7,334.4 kg. The seconds are the risk. The UR20's joints are
slower (120/120/150/210/210/210 against 200/175/190/430/430/630 °/s), and in M's plan the rail
arm's return-take-set chain is on the stop's path in the first two stages of each bay. Scaling
those moves by joint speed adds **+0.55 s a module** over the mix, against the 0.61 s that v54 has
under the gate. If the UR20 is as quick as the KR 20 wherever its speeds allow, it adds 0 s. The
line run must plan it with the UR20's own torques before it is taken.

The industrial 7-16 kg arms that would save 350-560 kg do not qualify. The rail's own yaw inertia
(0.288 kg m², about the flange axis when it is set from above) exceeds or nearly exceeds their A6
inertia limits (0.15-0.30 kg m²). None of them has a published route to a torque model. A lighter
gripper does not change that, because the rail alone binds.

## The job, from the plans (R2)

The take and set poses of `rail_arm_0/1` in `rover_cell/plans/rover_cell_line_m{,_m8}.json` were put
through the KR 20's forward kinematics, read from `models/kr20_r1810_2.xml`. These are the farthest
points, flange relative to the base at (-1.30, y, 1.10):

<!-- poses -->
| Point (both rail arms, both bay sizes) | Flange from the base: out, up (m) | Tool axis |
|---|---|---|
| take (magazine), farthest | 1.086, 0.550 | straight down |
| set (on the tube), farthest | 1.300, 0.994 | straight down |

The rail and today's gripper as a load: the rail is 5.12 kg (run 287) and 0.288 kg m² about its
centre (run 289). The gripper is modelled as a box with its centre half way along its length, and
the rail's centre 40 mm below the grip face (ours: the hat is 80 mm high). This model gives 0.346
kg m² against run 289's 0.351, so it is about 1.5 % light:

<!-- load -->
Rail + today's gripper: 15.12 kg, Lz 0.094 m, 0.346 kg m2 about its centre (run 289: 0.351), 0.319 about the flange axis; rail alone 0.288.

## R1: the candidates

Basis:

- **Masses, payloads, wrist limits, reach, repeatability and speeds:** published, from the URL in
  the last column.
- **Cables (15 kg) and pendants:** ours, today's KR 20 row. Pendants are 1.1 kg where the maker's
  figure was not read, 1.8 kg for UR's (published).
- **FANUC speeds:** the catalogue's merged table; FANUC America's page confirms the M-10iD/12's
  wrist figures.
- **Stäubli CS9:** "MP 44 kg" is our reading of the leaflet, which does not say which CS9 each arm
  takes.

Not read:

- the masses of the R-30iB Plus and the F60;
- the KR CYBERTECH nano's load inertia;
- the URs' payload-against-CoG chart.

The UR10e, UR15 and UR20 publish the inputs a torque model needs:

- UR's article "max joint torques" for the UR20 (size 5/5/4/2.5: 738/738/433/107 N m);
- UR's "DH parameters for calculations of kinematics and dynamics", with link masses and centres;
- `Universal_Robots_ROS2_Description` (BSD-3-Clause), with `joint_limits.yaml` efforts, the
  inertias in `physical_parameters.yaml`, and `default_kinematics.yaml`.

The UR15 is not in UR's torque article; its efforts are only in `ur_description`. Of the others:

- KUKA's KR 16 R1610-2 and the AGILUS family are in `kroshu/kuka_robot_descriptions`, but the KR 10
  R1440-2 (nano) is not.
- No other maker publishes motor torques; they publish only wrist limits.

<!-- r1 -->
| Maker | Arm | Mass kg | Payload kg (max) | Wrist limits as published | Reach m | Repeat. mm | Speeds A1-A6 °/s | Controller, kg | Model / torques | Source |
|---|---|---|---|---|---|---|---|---|---|---|
| KUKA | KR 20 R1810-2 (today) | 255.0 | 20.0 (23.9) | rated load inertia 0.36 kg m2 (P KUKA Spez KR CYBERTECH-2, run 289) | 1.813 | ±0.04 | 200/175/190/430/430/630 | KR C5, 22.0 | in the catalogue: URDF (kroshu) + $robcor.dat of KR 16 x1.407 | https://www.quicktimeonline.com/assets/images/pdf/KUKA/KR%2020%20R1810-2.pdf ; https://www.leobotics.fr/wp-content/uploads/2021/05/datasheet-fiche-technique-controlleur-robot-industriel-kuka-kr-c5.pdf |
| KUKA | KR 10 R1440-2 (KR CYBERTECH nano) | 153.0 | 10.0 (14.3) | rated payload 10 kg (max 14.3); load inertia not on the data sheet | 1.440 | ±0.04 | 220/210/270/381/311/472 | KR C5 (or KR C5 micro), 22.0 | no URDF in kroshu/kuka_robot_descriptions; no $robcor.dat published | https://www.hellopro.fr//documentation/pdf_prod/6/1/5/2821779_82fba2226a95fb2fe5f1ed94fd13754a_8992516.pdf ; https://making.com/wp-content/uploads/2024/09/KUKA_6208_brochure.pdf |
| KUKA | KR 10 R1100-2 (KR AGILUS, our nut arm) | 55.0 | 5.0 (11.1) | rated 5 kg; payload curves 6-10.5 kg read by run 332 (10 kg at Lz 0.111 on axis) | 1.101 | ±0.02 | 300/225/330/360/360/433 | KR C5 micro, 9.8 | in the catalogue (URDF + $robcor.dat of KR 10 sixx) | https://hci.rwth-aachen.de/files/200311-KUKA-KR-10-R1100-2-Industrial-Robot-Specs-0000290003_EN.pdf ; https://icdn.tradew.com/file/201606/1569362/pdf/7410931.pdf |
| FANUC | M-10iD/12 | 145.0 | 12.0 (12.0) | J5 26 N m / 0.90 kg m2, J6 11 N m / 0.30 kg m2 | 1.441 | ±0.02 | 260/240/260/430/450/720 | R-30iB Mini Plus, 19.0 | no maker URDF with inertias found by this survey (ROS-I repositories not checked); no motor torques published, wrist limits only | https://www.fanucamerica.com/products/robot/m-10-12-14d ; https://www.fanuc.com/fin/id/product/catalog/RM-10iD(E)-04.pdf ; https://www.fanuc.eu/eu-en/accessory/controller/r-30ib-mini-plus |
| FANUC | M-20iD/25 | 250.0 | 25.0 (25.0) | J5 52 N m / 2.4 kg m2, J6 32 N m / 1.2 kg m2 | 1.831 | ±0.02 | 210/210/265/420/420/720 | R-30iB Plus (mass not read), — | no maker URDF with inertias found by this survey (ROS-I repositories not checked); no motor torques published, wrist limits only | https://www.fanucamerica.com/products/robots/series/m-20/m-20id-25 |
| Yaskawa | GP12 | 150.0 | 12.0 (12.0) | T 22 N m / 0.65 kg m2, B (J5) 22 / 0.65, T (J6) 9.8 N m / 0.17 kg m2 | 1.440 | ±0.02 | 260/230/260/470/470/700 | YRC1000micro, 10.5 | no maker URDF with inertias found by this survey (ROS-I repositories not checked); no motor torques published, wrist limits only | https://www.motoman.com/getmedia/1d6a21d4-3984-46d7-9159-eb08fedb2ac3/GP12.pdf.aspx ; https://www.yaskawaindia.in/admin/uploads/products/Datasheet_YRC1000micro.pdf |
| Yaskawa | GP25 | 250.0 | 25.0 (25.0) | J5 52 N m / 2.3 kg m2, J6 32 N m / 1.2 kg m2 | 1.730 | ±0.02 | 210/210/265/420/420/885 | YRC1000micro, 10.5 | no maker URDF with inertias found by this survey (ROS-I repositories not checked); no motor torques published, wrist limits only | https://www.motoman.com/getmedia/ee9262e6-e35f-4efd-b071-163c2cae822b/GP25.pdf.aspx |
| Yaskawa | GP7 | 34.0 | 7.0 (7.0) | J5 17 N m / 0.5 kg m2, J6 10 N m / 0.2 kg m2 | 0.927 | ±0.01 | 375/315/410/550/550/1000 | YRC1000micro, 10.5 | no maker URDF with inertias found by this survey (ROS-I repositories not checked); no motor torques published, wrist limits only | https://www.motoman.com/getmedia/1a40ce78-99c3-4e43-bbce-b9318263f464/GP7_GP8.pdf.aspx |
| ABB | IRB 1300-12/1.4 | 79.0 | 12.0 (12.0) | A5 23.5 N m / Ja5 0.62 kg m2, A6 9 N m / Ja6 0.20 kg m2 (reference; RobotLoad decides) | 1.400 | RP 0.04 | 280/180/250/500/415/720 | OmniCore C30, 25.0 | no maker URDF with inertias found by this survey (ROS-I repositories not checked); no motor torques published, wrist limits only | https://search.abb.com/library/Download.aspx?DocumentID=3HAC070393-001&LanguageCode=en&DocumentPartId=&Action=Launch ; https://search.abb.com/library/Download.aspx?DocumentID=3HAC065034-001&LanguageCode=en&DocumentPartId=&Action=Launch |
| Stäubli | TX2-90XL | 119.0 | 7.0 (7.0) | J5 1.0 kg m2, J6 0.15 kg m2 (moments not read) | 1.450 | ±0.02 | 330/350/410/540/475/760 | CS9 MP (our reading), 44.0 | no maker URDF with inertias found by this survey (ROS-I repositories not checked); no motor torques published, wrist limits only | https://www.staubli.com/content/dam/robotics/products/robots/tx2/TX2-90-6-axis-product-data-sheet-EN.pdf ; https://www.staubli.com/content/dam/robotics/products/robots/tx2/TX2-robot-range-product-leaflet-EN.pdf |
| Stäubli | TX2-90L | 117.0 | 12.0 (12.0) | J5 1.25 kg m2, J6 0.20 kg m2 (moments not read) | 1.200 | ±0.02 | 345/340/420/540/475/760 | CS9 MP (our reading), 44.0 | no maker URDF with inertias found by this survey (ROS-I repositories not checked); no motor torques published, wrist limits only | https://www.staubli.com/content/dam/robotics/products/robots/tx2/TX2-90-6-axis-product-data-sheet-EN.pdf ; https://www.staubli.com/content/dam/robotics/products/robots/tx2/TX2-robot-range-product-leaflet-EN.pdf |
| Kawasaki | RS010N | 150.0 | 10.0 (10.0) | JT5 22 N m / 0.7 kg m2, JT6 10 N m / 0.2 kg m2 | 1.450 | ±0.03 | 250/250/215/365/380/700 | F60 (mass not read), — | no maker URDF with inertias found by this survey (ROS-I repositories not checked); no motor torques published, wrist limits only | https://kawasakirobotics.com/uploads/sites/2/2022/01/specifications_robots_small-medium-payload-robots_rs_rs010n_en_01_2021.pdf |
| Kawasaki | RS013N | 170.0 | 13.0 (13.0) | JT5 26 N m / 0.9 kg m2, JT6 10 N m / 0.3 kg m2 | 1.460 | ±0.03 | 265/250/265/475/475/730 | F60 (mass not read), — | no maker URDF with inertias found by this survey (ROS-I repositories not checked); no motor torques published, wrist limits only | https://kawasakirobotics.com/uploads/sites/2/2022/01/specifications_robots_small-medium-payload-robots_rs_rs013n_zh-cn_01_2021.pdf |
| Universal Robots | UR10e | 33.3 | 12.5 (12.5) | payload vs CoG chart (not read); peak torques 330/330/150/54/54/54 N m | 1.300 | ±0.05 | 120/120/180/180/180/180 | UR control box, 12.0 | published: DH, link masses and CoMs, peak torques (UR article; ur_description) | https://www.universal-robots.com/manuals/latest/en/datasheets/ur10e/ ; https://github.com/UniversalRobots/Universal_Robots_ROS2_Description (config/<arm>/joint_limits.yaml, default_kinematics.yaml, physical_parameters.yaml) |
| Universal Robots | UR15 | 40.7 | 17.5 (17.5) | 17.5 kg with boundary conditions; peak torques 433/433/204/70/70/70 N m (ur_description) | 1.300 | ±0.05 | 180/180/240/300/300/300 | UR control box, 12.0 | ur_description: DH, link masses, effort limits (not in UR's torque article) | https://www.universal-robots.com/manuals/latest/en/datasheets/ur15/ ; https://github.com/UniversalRobots/Universal_Robots_ROS2_Description (config/<arm>/joint_limits.yaml, default_kinematics.yaml, physical_parameters.yaml) |
| Universal Robots | UR20 | 64.0 | 20.0 (25.0) | 20 kg (25 with boundary conditions); peak torques 738/738/433/107/107/107 N m (UR article, sizes 5/5/4/2.5) | 1.750 | ±0.1 | 120/120/150/210/210/210 | UR control box, 12.0 | published: DH, link masses, CoMs and inertias (UR DH article; ur_description, BSD-3), peak torques (UR article) | https://www.universal-robots.com/manuals/latest/en/datasheets/ur20/ ; https://www.universal-robots.com/articles/ur/robot-care-maintenance/max-joint-torques-ur20/ ; https://github.com/UniversalRobots/Universal_Robots_ROS2_Description (config/<arm>/joint_limits.yaml, default_kinematics.yaml, physical_parameters.yaml) |

## R2: load and reach

What the checks cover:

- **Load:** each published limit against the rail with today's gripper (10 kg, 120 mm), the largest
  gripper at 120 mm, and a light gripper. The light gripper is 1.5 kg and 150 mm: a Robotiq Hand-E
  (1.0 kg, 7 kg payload, 20-185 N, published:
  https://robotiq.com/products/hand-e-adaptive-robot-gripper) with form-fit fingers under the hat's
  flanges and an adapter (0.5 kg, ours).
- **How each maker's limits are applied:**
  - KUKA: rated load inertia about the load's centre, and the payload diagram's Lz;
  - FANUC, Yaskawa, ABB, Kawasaki and Stäubli: A5 moment and inertia about the A5 axis (d6
    behind the flange), and A6 inertia about the flange axis;
  - UR: payload, and wrist 1's static torque against its peak.
- **Reach:** wrist centre (UR: wrist 1's point, from UR's DH) from the shoulder, over the stretched
  arm, at most 0.95 (ours: room off the elbow's singularity). Geometry is published for the KR 20
  and the URs. For the others it is ours: shoulder 0.15 m ahead and 0.45 m up, the rest of the
  published reach.
- **"Base needed":** the least move toward the tube, then the least height change, that brings both
  points under 0.95.

<!-- r2 -->
| Arm | Today's gripper (10 kg, 120 mm): binds, use | Largest gripper at 120 mm, kg | Light gripper (1.5 kg, 150 mm): binds, use | Reach use at today's base, take / set | Base needed (toward tube, height change) m |
|---|---|---|---|---|---|
| KR 20 R1810-2 (today) | inertia (about the load's centre) 0.96 | 14.2 | inertia (about the load's centre) 0.86 | 0.57 / 0.79 | today's (x -1.30, z 1.10) |
| KR 10 R1440-2 (KR CYBERTECH nano) | payload 1.51 | 4.8 | payload 0.66 | 0.73 / 0.95 | +0.00, +0.23 |
| KR 10 R1100-2 (KR AGILUS, our nut arm) | Lz (payload diagram) 99.00 | rail alone too much | payload 1.32 | 1.01 / 1.39 | none within 0.30 m / ±0.60 m |
| M-10iD/12 | payload 1.26 | 3.9 | A6 inertia 0.98 | 0.73 / 0.95 | +0.00, +0.22 |
| M-20iD/25 | payload 0.60 | 19.8 | A5 moment 0.33 | 0.57 / 0.78 | today's (x -1.30, z 1.10) |
| GP12 | A6 inertia 1.87 | rail alone too much | A6 inertia 1.72 | 0.73 / 0.95 | +0.00, +0.23 |
| GP25 | payload 0.60 | 19.8 | A5 inertia 0.33 | 0.61 / 0.83 | today's (x -1.30, z 1.10) |
| GP7 | payload 2.16 | rail alone too much | A5 inertia 1.54 | 1.23 / 1.70 | none within 0.30 m / ±0.60 m |
| IRB 1300-12/1.4 | A6 inertia 1.59 | rail alone too much | A6 inertia 1.46 | 0.76 / 0.95 | +0.00, +0.35 |
| TX2-90XL | payload 2.16 | rail alone too much | A6 inertia 1.95 | 0.72 / 0.95 | +0.00, +0.20 |
| TX2-90L | A6 inertia 1.59 | rail alone too much | A6 inertia 1.46 | 0.95 / 0.95 | +0.16, +0.53 |
| RS010N | A6 inertia 1.59 | rail alone too much | A6 inertia 1.46 | 0.72 / 0.95 | +0.00, +0.20 |
| RS013N | payload 1.16 | 3.9 | A6 inertia 0.98 | 0.72 / 0.95 | +0.00, +0.17 |
| UR10e | payload 1.21 | 7.3 | payload 0.53 | 0.81 / 0.95 | +0.10, +0.58 |
| UR15 | payload 0.86 | 12.3 | payload 0.38 | 0.81 / 0.95 | +0.10, +0.58 |
| UR20 | payload 0.76 | 14.8 | payload 0.33 | 0.64 / 0.91 | today's (x -1.30, z 1.10) |

- **The rail binds the small industrial arms at A6.** Its 0.288 kg m² alone is above the A6 limit
  of the GP12 (0.17), IRB 1300 (0.20), TX2-90L (0.20), TX2-90XL (0.15) and RS010N (0.20). A lighter
  gripper cannot help them. The M-10iD/12 and RS013N (A6 0.30) fit only with the light gripper, at
  98 %, and on a base raised 0.17-0.22 m.
- **The KR 10 R1440-2** carries the rail with the light gripper by payload (66 %). KUKA does not
  print its load inertia, so the check is incomplete, and it too needs a base 0.23 m higher.
- **The UR10e and UR15** need their bases 0.10 m toward the tube (base centre at x -1.20, 0.28 m
  from the lane band) and 0.58 m higher (1.68 m). The pedestal's plate then comes close to the band
  and the stowed height grows. Neither is adoptable without re-checking C16 and the stow envelope.
- **The UR20** reaches both points from today's bases: 0.64 / 0.91 of its stretch. It carries the
  rail with today's 10 kg gripper at 76 % of its 20 kg; the largest gripper it takes at 120 mm is
  14.8 kg. Its static joint torques with the rail held, from UR's published link masses (elbow up,
  tool down):

<!-- ur20 -->
UR20 static torque of peak (today's 10 kg gripper, rail held): set shoulder 0.54, elbow 0.47, wrist 1 0.24; take shoulder 0.42, elbow 0.43, wrist 1 0.24. A6 with the rail: 0.319 kg m2, 336 rad/s2 at 107 N m.

## R3: kilograms

Rows per arm are the scorecard's form: arm, controller, pendant, cables, gripper. Skid a and its
pedestals are re-sized by `docs/rover-cell-skids/skid.py`'s rule (run 381's allowables, pad 100
MN/m³), with the candidate's mass, payload (max), reach and footprint in place of the KR 20's, and
its rows' change in the platform's load. Its bases are raised where R2 needs it.

The rule scales its loads by KUKA's R3300-2 K foundation loads (ours, run 321). UR publishes no
foundation loads for the UR20, so this is a bound by the same rule as today's KR 20 pedestals.
Arms that carry no rail with any gripper named here are left out, as are those whose controller
mass was not read.

<!-- r3kg -->
| Arm (two rail arms) | Arm | Controller | Pendant | Cables | Gripper | Rows, two | Skid a + pedestals | **Saved in transit, kg** |
|---|---|---|---|---|---|---|---|---|
| KR 20 R1810-2 (today) | 255.0 | 22.0 | 1.1 | 15.0 | 10.0 | 606.2 | 2719.7 | **0.0** |
| KR 10 R1440-2 (KR CYBERTECH nano) | 153.0 | 22.0 | 1.1 | 15.0 | 1.5 | 385.2 | 2586.1 | **354.6** |
| M-10iD/12 | 145.0 | 19.0 | 1.1 | 15.0 | 1.5 | 363.2 | 2586.1 | **376.6** |
| GP25 | 250.0 | 10.5 | 1.1 | 15.0 | 10.0 | 573.2 | 2661.3 | **91.4** |
| UR10e | 33.3 | 12.0 | 1.8 | 15.0 | 1.5 | 127.2 | 2547.3 | **651.4** |
| UR15 | 40.7 | 12.0 | 1.8 | 15.0 | 10.0 | 159.0 | 2572.5 | **594.4** |
| UR20 | 64.0 | 12.0 | 1.8 | 15.0 | 10.0 | 205.6 | 2546.7 | **573.6** |

<!-- peds -->
| Arm | Base height, m | Rail-arm pedestal each, kg (skid.py's rule) | Skid a steel, kg |
|---|---|---|---|
| KR 20 R1810-2 (today) | 1.10 | 170 | 1614.7 |
| KR 10 R1440-2 (KR CYBERTECH nano) | 1.33 | 110 | 1601.1 |
| M-10iD/12 | 1.32 | 110 | 1601.1 |
| GP25 | 1.10 | 125 | 1616.3 |
| UR10e | 1.68 | 90 | 1602.3 |
| UR15 | 1.68 | 95 | 1617.5 |
| UR20 | 1.10 | 85 | 1601.7 |

## R3: seconds

Every rail-arm move, approach and retreat of both plans, with its planned time and its joint-speed
bound along its waypoints. The KR 20's joint deltas stand in for the candidate's (ours: both are
6R arms reaching the same points).

The per-cycle table scales each move by the candidate's bound over the KR 20's. That is
pessimistic where the KR 20 is torque-bound: its planned moves are 2.6× their speed bound.

<!-- r3s -->
| Arm | Speed bound a cycle, mean / worst s | Speed-scaled motion a cycle, worst s | Added a stop, worst s | Of it between the clamp and the set, worst s | Least idle left a stop, s (today 7.47) |
|---|---|---|---|---|---|
| KR 20 R1810-2 (today) | 2.37 / 2.62 | 7.31 | +0.00 | +0.00 | 7.47 |
| KR 10 R1440-2 (KR CYBERTECH nano) | 2.04 / 2.22 | 6.17 | -0.61 | -0.21 | 8.53 |
| KR 10 R1100-2 (KR AGILUS, our nut arm) | 1.60 / 1.84 | 5.10 | -1.79 | -0.66 | 9.52 |
| M-10iD/12 | 1.80 / 1.98 | 5.52 | -1.26 | -0.45 | 9.14 |
| M-20iD/25 | 2.11 / 2.29 | 6.38 | -0.44 | -0.13 | 8.34 |
| GP12 | 1.80 / 1.98 | 5.53 | -1.25 | -0.45 | 9.14 |
| GP25 | 2.11 / 2.29 | 6.38 | -0.44 | -0.13 | 8.34 |
| GP7 | 1.23 / 1.34 | 3.74 | -2.51 | -0.92 | 10.81 |
| IRB 1300-12/1.4 | 1.76 / 1.96 | 5.47 | -1.42 | -0.52 | 9.19 |
| TX2-90XL | 1.36 / 1.47 | 4.10 | -2.18 | -0.79 | 10.47 |
| TX2-90L | 1.31 / 1.42 | 3.97 | -2.31 | -0.83 | 10.60 |
| RS010N | 1.98 / 2.24 | 6.23 | -1.01 | -0.25 | 8.48 |
| RS013N | 1.76 / 1.94 | 5.42 | -1.34 | -0.48 | 9.24 |
| UR10e | 3.75 / 4.23 | 11.61 | +4.30 | +1.21 | 3.17 |
| UR15 | 2.46 / 2.68 | 7.43 | +0.35 | +0.17 | 7.31 |
| UR20 | 3.71 / 4.02 | 11.21 | +3.90 | +1.24 | 3.57 |

Rail cycles in the plans: 57; planned motion a cycle 6.27 s mean, 7.31 worst (KR 20).

The task's idle figure (7.47 s) does not absorb all of this. In M's plan, stage 1 of each bay ends
when the first rail's strap bolt does: clamp, move to set, set, bolt, then the index. In stage 2,
`rail_arm_0` goes straight from its return into the next take, and its bolt ends 0.43-0.71 s before
the index.

The chain walk below replays each rail arm's segments in order:

- each move adds its speed-scaled extra time;
- a wait for the tube absorbs it, but a hold for a bolt does not;
- what reaches a set delays its bolt;
- the stage lengthens by whatever exceeds the bolt's slack to the next index.

<!-- chain -->
| Arm | Stops lengthened over the mix (3 bays of 9 + 3 of 8), s | Worst stage, s | **Added a module, s, speed-scaled** (gate margin 0.61) | Added a module, s, speed floor only |
|---|---|---|---|---|
| KR 20 R1810-2 (today) | +0.00 | +0.00 | **+0.000** | +0.000 |
| KR 10 R1440-2 (KR CYBERTECH nano) | +0.00 | +0.00 | **+0.000** | +0.000 |
| M-10iD/12 | +0.00 | +0.00 | **+0.000** | +0.000 |
| RS013N | +0.00 | +0.00 | **+0.000** | +0.000 |
| UR10e | +31.25 | +4.28 | **+0.613** | +0.000 |
| UR15 | +0.00 | +0.00 | **+0.000** | +0.000 |
| UR20 | +27.92 | +3.91 | **+0.547** | +0.000 |

## R4: recommendation for a later line run

**Take the UR20 for `rail_arm_0/1`, if its planned seconds hold.** The lever is open: it saves
≥ 100 kg and has a route to a torque model.

| What | Value |
|---|---|
| Arm | Universal Robots UR20 (64 kg without cable, 20 kg rated / 25 kg with boundary conditions, 1,750 mm, ±0.1 mm, speeds 120/120/150/210/210/210 °/s, ±360° every joint, footprint Ø245 mm, IP65) |
| Controller | UR control box 12 kg (IP44: needs a cover outdoors, or the OEM box), teach pendant 1.8 kg |
| Gripper | today's 10 kg, 120 mm rail gripper (76 % of 20 kg); the 1.5 kg Hand-E-based one saves a further 17 kg if it holds the rail while the strap is torqued (untested) |
| Base | today's: (-1.30, 0.856, 1.10) and (-1.30, 2.0, 1.10), yaw as today; pedestal by `skid.py` 85 kg each (KR 20: 170) |
| Expected kg | −573.6 kg in transit (rows −400.6, skid a + pedestals −173.0): line M 7,908.0 → ~7,334.4 |
| Expected s | 0 to +0.55 s a module over the mix (speed floor / speed-scaled), on v54's 17.39 s (0.61 under the gate) |
| Planner | catalogue entry `ur20` in `arm/arm_catalog.h`: payload 20.0, reach 1.750, mass 64.0, joints ±360°, speeds as above, source UR20 data sheet (Nov 2026) |
| Physics | model file from `Universal_Robots_ROS2_Description` (BSD-3-Clause: `urdf/ur.urdf.xacro` with `config/ur20/*.yaml`) converted to MJCF, as the KR 20's was from kroshu's URDF; torque limits 738/738/433/107/107/107 N m (UR article "max joint torques" for the UR20, and `joint_limits.yaml`); a gate fraction for UR's motors set by the line run |
| Checks the line run must make | plan both bay sizes with the UR20 and its TOPP; the physics gate; C16 at the take (the UR20's elbow over the magazine); UR's mounting rule for the pedestal (not read); stowing (folded height on a 1.10 m base); UR's payload-against-CoG chart for 15.1 kg at Lz 0.094 m (not read) |

If the planned UR20 costs more than the gate allows, the next choice is to give the rail arm room
on the chain before swapping. The candidates are:

- a take ahead in stage 2: the return-to-wait move before each take is what puts stage 2 on the
  chain;
- the UR15 (faster: +0.00 s here) on a base 0.58 m higher and 0.10 m inward, if the lane band
  can give the room.

No other arm in the survey qualifies: the 7-16 kg industrial arms bind at A6 on the rail itself and
publish no torques, and the 25 kg ones (GP25 250 kg, M-20iD/25 250 kg) save under 100 kg.

## Tightest margins

| Margin | Value | Limit | Belongs to |
|---|---|---|---|
| Seconds a module, UR20 speed-scaled | +0.547 s | 0.61 s under the gate (v54, itself not yet physics-feasible: run 385) | the recommendation |
| UR20 reach at the set | 0.91 of stretch | 0.95 (ours) | rail set on the tube from today's base |
| M-10iD/12 / RS013N A6 inertia with the light gripper | 0.98 | 1.00 | the next-best industrial arms |

## Assumptions (ours)

- The rail's centre lies 40 mm below the grip face, and the gripper is a box.
- The reach limit is 0.95 of the stretched arm.
- Geometry for arms without a published model: shoulder 0.15 m ahead and 0.45 m up.
- Cables are 15 kg an arm for every candidate. UR's single 6 m cable is likely lighter, so the
  UR20's saving is understated by up to about 20 kg for the two arms.
- The KR 20's joint paths stand in for the candidate's.
- Seconds are bracketed by a speed-scaled estimate and a speed floor. Neither is a planned figure.
