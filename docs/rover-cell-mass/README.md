# What the whole rover cell weighs in transit, part by part (run 321)

Study for the rover-cell's P0 measure, **total mass in transit** (the owner, 2026-12-08): every
item of lines I and J on platforms a and b, each with its mass, its basis and how it was sized.
Layouts and scores read at `016337e` (`rover_cell/layouts/rover_cell_line_{i,j}.json`,
`rover_cell/scores/rover_cell_line_{i,j}.json`). Nothing on main changes; run 319's files are not
touched (line J here is still the eight-rivet-arm v51).

**Headline.** Line J (chosen, v51) weighs **23,588 kg** in transit against the 10,556 kg the
scorecard counts today; line I **20,431 kg** against 5,692. Of J's figure 15,732 kg are
published masses, 3,080 kg derived (pedestals, from published foundation loads) and **4,776 kg
rest on `ours`**. The platforms, skids and power the scorecard leaves out are 10,730 kg of J's.
Each platform's load stays under the 13,608 kg limit (J: 7,213 / 8,595 kg). The whole cell
does not fit one legal US truck (80,000 lb gross leaves ~19,390 kg for a platform pair on a
Landoll 440-53'); one platform a truck is legal with 15,228 lb or more to spare.

## Run it

    python3 -I docs/rover-cell-mass/mass_table.py                    # totals
    python3 -I docs/rover-cell-mass/mass_table.py --md               # every table below
    python3 -I docs/rover-cell-mass/mass_table.py --check docs/rover-cell-mass/README.md

`rows.csv` holds the rows (`lines` I, J or IJ; `platform` a/b; `category`; `item`; `qty`;
`unit_kg`; `basis` published / derived / ours; `source`; `url`; `sizing`). The script refuses a
pedestal row whose mass differs from `pedestal.py`'s derivation, and `--check` fails if any
table here differs from what it prints.

## Totals

"Load" is everything on the platform except the platform and its skids (the checker's
`kTransitMassLimitKg`, 13,608 kg). "Counted today" is the scorecard's `mass_in_transit`.

<!-- totals -->
| Line | Platform a kg | Platform b kg | Cell kg | Load a / b vs 13,608 | Published | Derived | Ours | Counted today |
|---|---|---|---|---|---|---|---|---|
| I | 9,534.1 | 10,896.7 | 20,430.8 | 5,644.1 / 7,006.7 | 13,194.8 | 2,060.0 | 5,176.0 | 5,692.0 |
| J | 11,102.5 | 12,485.1 | 23,587.6 | 7,212.5 / 8,595.1 | 15,731.6 | 3,080.0 | 4,776.0 | 10,556.0 |

<!-- categories -->
| Category | Line I kg | Line J kg |
|---|---|---|
| platform | 5,780.0 | 5,780.0 |
| arms | 2,774.0 | 4,814.0 |
| pedestals | 2,060.0 | 3,080.0 |
| power | 2,950.0 | 2,950.0 |
| feeders | 2,160.0 | 2,160.0 |
| skids | 2,000.0 | 2,000.0 |
| controllers | 576.4 | 1,065.2 |
| stands and magazines | 920.0 | 920.0 |
| cabling | 422.0 | 542.0 |
| tools | 98.8 | 162.8 |
| sensors | 89.6 | 113.6 |
| rivet units | 600.0 | 0.0 |

## Readings and sizing rules

- **Basis.** `published`: a maker's figure, with source and link. `derived`: computed here from
  published inputs by a stated rule (`pedestal.py`). `ours`: an estimate with its reasoning.
  "Kilograms on ours" counts `ours` only; `derived` rests on ours where its rule does.
- **Controllers: one cabinet an arm.** KUKA's KR C4 family drives one 6-axis robot a cabinet
  (6 to 9 axes, external axes beside); no maker text lets two robots share one. KR C4 masses are
  read from KUKA's brochure (KR C4 150 kg for the KR 210, smallsize-2 60 kg "low payload" for
  the KR 20, compact 33 kg, the KR 10 data sheet's own controller). The KR 210 data sheet names
  KR C5 or KR C4; the KR C5's mass was not readable from a KUKA document (search extracts of a
  KUKA catalogue say controller 22-25 kg, dualcab 70 kg, triplecab 90 kg): see R4.
- **Rivet feed.** Gesipa's GAV HF supply unit is 270 kg, its gun ~7 kg, one unit a gun joined
  by one hose (GAV brochure 2023, p. 16). **Line I's eight heads get eight units (2,160 kg),
  none counted today.** GAV HF needs 5 bar air, 340 NL/min each for mandrel suction: eight
  units ask ~2.8 m3/min, hence the compressor row (both lines).
- **Nutrunner controller.** One Atlas Copco Power Focus 6000 a QST tool, 11.9 kg.
- **Platform.** The modelled 20 ft flat rack; ZIM publishes 2,890 kg tare (DSV 2,360, ONE
  3,050). Its end frames are "taken off" in the layout; the full tare is kept (a weighing
  settles it). **Skids are ours**: two W10x33 runners and ties, 750 kg a platform, for sliding
  off a tilt bed onto the ground bed; plus a 250 kg sub-frame spreading the pedestals' moments.
- **Power travels with the cell.** "Everything counts" is read as: the cell brings its own
  power (a 100 kVA generator, published 1,950 kg), air and distribution; site power would move
  2,950 kg off the platforms but not out of the logistics.
- **Not counted:** parts (rails in the magazine, tubes, modules, pallets), consumables (fuel,
  rivets), the rovers (below).
- **Platform split** follows each item's `rack` in the layout; cell-level items (generator,
  compressor on b; PLC, tube stand, magazine on a) were put to balance the platforms.

## Rows, line J (chosen, v51)

<!-- rows_J -->
| P | Category | Item | Qty | kg each | kg | Basis | Source / reasoning | Sized |
|---|---|---|---|---|---|---|---|---|
| a | arms | KUKA KR 20 R1810-2: rail arms (rail_arm_0/1) | 2 | 255.0 | 510.0 | published | KUKA data sheet, weight approx. 255 kg [link](https://www.quicktimeonline.com/assets/images/pdf/KUKA/KR%2020%20R1810-2.pdf) | one a station place (layout) |
| a | pedestals | pedestal, rail arms (rail_arm_0/1), base at 1.10 m | 2 | 225.0 | 450.0 | derived | Mk 4052 N m, Fh 3760 N (pedestal.py) [link](https://res.cloudinary.com/reshape-prod/image/upload/v1707151125/products/documents/sheoo7fuf9qfcj8otvid.pdf) | SHS 350x10.0, plates 25 mm; stiffness binds (pedestal.py) |
| a | controllers | KR C4 smallsize-2 cabinet, rail arms (rail_arm_0/1) | 2 | 60.0 | 120.0 | published | KUKA KR C4 brochure, KR C4 smallsize-2 weight 60 kg [link](https://cdn.sigmaequipment.com/files/attachment/KUKA_PB_CONTROLLERS_EN.pdf) | one cabinet an arm: each KR C4 drives one 6-axis robot (6-9 axes max) |
| a | controllers | smartPAD teach pendant, rail arms (rail_arm_0/1) | 2 | 1.1 | 2.2 | published | KUKA KR C4 brochure, smartPAD 1,100 g [link](https://cdn.sigmaequipment.com/files/attachment/KUKA_PB_CONTROLLERS_EN.pdf) | one a controller |
| a | cabling | arm-to-cabinet cables (motor, data), rail arms (rail_arm_0/1) | 2 | 15.0 | 30.0 | ours | KUKA publishes no cable mass; ~10 m of motor and data cable a set | one set an arm |
| a | sensors | 3D camera (Zivid 2+ M60 class), rail arms (rail_arm_0/1) | 2 | 1.0 | 2.0 | published | Zivid 2+ M60, 1,000 g [link](https://www.zivid.com/zivid-2-plus) | one on each arm (the cell senses each take and set) |
| a | sensors | camera mount and cable, rail arms (rail_arm_0/1) | 2 | 2.0 | 4.0 | ours | bracket and 10 m cable | one a camera |
| a | arms | KUKA KR 210 R2700-2: module arm (module_arm_a) | 1 | 1,077.0 | 1,077.0 | published | KUKA data sheet, weight approx. 1077 kg [link](https://teswel.ru/upload/iblock/25d/hi001104md7ig2a0ea13s3ke45u9ovd4.pdf) | one a station place (layout) |
| a | pedestals | pedestal, module arm (module_arm_a), base at 1.20 m | 1 | 730.0 | 730.0 | derived | Mk 44300 N m, Fh 19900 N (pedestal.py) [link](https://res.cloudinary.com/reshape-prod/image/upload/v1707151125/products/documents/sheoo7fuf9qfcj8otvid.pdf) | SHS 550x20.0, plates 40 mm; stiffness binds (pedestal.py) |
| a | controllers | KR C4 cabinet, module arm (module_arm_a) | 1 | 150.0 | 150.0 | published | KUKA KR C4 brochure, KR C4 weight 150 kg [link](https://cdn.sigmaequipment.com/files/attachment/KUKA_PB_CONTROLLERS_EN.pdf) | one cabinet an arm: each KR C4 drives one 6-axis robot (6-9 axes max) |
| a | controllers | smartPAD teach pendant, module arm (module_arm_a) | 1 | 1.1 | 1.1 | published | KUKA KR C4 brochure, smartPAD 1,100 g [link](https://cdn.sigmaequipment.com/files/attachment/KUKA_PB_CONTROLLERS_EN.pdf) | one a controller |
| a | cabling | arm-to-cabinet cables (motor, data), module arm (module_arm_a) | 1 | 40.0 | 40.0 | ours | KUKA publishes no cable mass; ~10 m of motor and data cable a set | one set an arm |
| a | sensors | 3D camera (Zivid 2+ M60 class), module arm (module_arm_a) | 1 | 1.0 | 1.0 | published | Zivid 2+ M60, 1,000 g [link](https://www.zivid.com/zivid-2-plus) | one on each arm (the cell senses each take and set) |
| a | sensors | camera mount and cable, module arm (module_arm_a) | 1 | 2.0 | 2.0 | ours | bracket and 10 m cable | one a camera |
| a | arms | KUKA KR 20 R1810-2: rivet arms (rivet_arm_00/02/10/12) | 4 | 255.0 | 1,020.0 | published | KUKA data sheet, weight approx. 255 kg [link](https://www.quicktimeonline.com/assets/images/pdf/KUKA/KR%2020%20R1810-2.pdf) | one a station place (layout) |
| a | pedestals | pedestal, rivet arms (rivet_arm_00/02/10/12), base at 0.45 m | 4 | 125.0 | 500.0 | derived | Mk 4052 N m, Fh 3760 N (pedestal.py) [link](https://res.cloudinary.com/reshape-prod/image/upload/v1707151125/products/documents/sheoo7fuf9qfcj8otvid.pdf) | SHS 140x5.0, plates 25 mm; stiffness binds (pedestal.py) |
| a | controllers | KR C4 smallsize-2 cabinet, rivet arms (rivet_arm_00/02/10/12) | 4 | 60.0 | 240.0 | published | KUKA KR C4 brochure, KR C4 smallsize-2 weight 60 kg [link](https://cdn.sigmaequipment.com/files/attachment/KUKA_PB_CONTROLLERS_EN.pdf) | one cabinet an arm: each KR C4 drives one 6-axis robot (6-9 axes max) |
| a | controllers | smartPAD teach pendant, rivet arms (rivet_arm_00/02/10/12) | 4 | 1.1 | 4.4 | published | KUKA KR C4 brochure, smartPAD 1,100 g [link](https://cdn.sigmaequipment.com/files/attachment/KUKA_PB_CONTROLLERS_EN.pdf) | one a controller |
| a | cabling | arm-to-cabinet cables (motor, data), rivet arms (rivet_arm_00/02/10/12) | 4 | 15.0 | 60.0 | ours | KUKA publishes no cable mass; ~10 m of motor and data cable a set | one set an arm |
| a | sensors | 3D camera (Zivid 2+ M60 class), rivet arms (rivet_arm_00/02/10/12) | 4 | 1.0 | 4.0 | published | Zivid 2+ M60, 1,000 g [link](https://www.zivid.com/zivid-2-plus) | one on each arm (the cell senses each take and set) |
| a | sensors | camera mount and cable, rivet arms (rivet_arm_00/02/10/12) | 4 | 2.0 | 8.0 | ours | bracket and 10 m cable | one a camera |
| a | tools | rail gripper (rail_arm_0/1) | 2 | 10.0 | 20.0 | ours | scorecard figure (layout) | one an arm |
| a | tools | module vacuum gripper (module_arm_a) | 1 | 36.0 | 36.0 | ours | scorecard figure (layout) | one an arm |
| a | power | vacuum pump for module gripper a | 1 | 25.0 | 25.0 | ours | small electric vacuum pump; none chosen | one a module gripper |
| a | tools | rivet gun GAV HF + mount (rivet_arm_00/02/10/12) | 4 | 8.0 | 32.0 | ours | scorecard 8 kg; gun ~7 kg published (GAV brochure) | one an arm |
| a | feeders | Gesipa GAV HF supply unit (rivet_feed_*) | 4 | 270.0 | 1,080.0 | published | Gesipa GAV brochure 2023, GAV HF Versorgungseinheit 270 kg [link](https://irp.cdn-website.com/0587831a/files/uploaded/GAV_Broschuere_DE_2023.pdf) | one a gun |
| a | cabling | rivet feed and hydraulic hose package | 4 | 12.0 | 48.0 | ours | feed hose, pressure hose, mandrel hose, ~5 m | one a gun |
| a | stands and magazines | rail magazine, two lanes (stocks.rails), empty | 1 | 120.0 | 120.0 | ours | two 0.95 x 0.30 x 0.96 m steel lanes; rails (205 kg of 40) not counted | one for both rail arms |
| a | stands and magazines | module pallet dock (pallet 0, beside platform a) | 1 | 250.0 | 250.0 | ours | steel stand 0.752 m high under a 36-module pallet (~1.3 t), stowed on deck | one a pallet |
| a | stands and magazines | tube feed stand (+Y end), two trestles | 1 | 300.0 | 300.0 | ours | two trestles for 10.6 m tubes, stowed on deck | one a cell |
| a | power | power distribution cabinet (main switch, breakers) | 1 | 150.0 | 150.0 | ours | KR C4 takes 3 x 380-480 V without transformer (published), so no transformer | one a platform |
| a | cabling | cable trays and platform power/data cabling | 1 | 100.0 | 100.0 | ours | trays along the deck, feeders to each cabinet | one a platform |
| a | sensors | lidar (Ouster OS1 class) for calibration | 2 | 0.4 | 0.8 | published | Ouster OS1 rev6 datasheet 396 g [link](https://autonomoustuff.com/-/media/Images/Hexagon/Hexagon-Core/autonomousstuff/pdf/ouster-os1-rev6-datasheet.ashx) | two a platform: each platform sees the other and the rover |
| a | sensors | vision and cell computer, network switch | 1 | 15.0 | 15.0 | ours | industrial PC and switch | one a platform |
| a | sensors | safety laser scanners, e-stops, light curtains | 1 | 20.0 | 20.0 | ours | 4 scanners ~1.5 kg + stations | one set a platform |
| a | controllers | cell PLC and safety controller cabinet | 1 | 60.0 | 60.0 | ours | line sequencing, rover handshake | one a cell |
| a | platform | 20 ft flat rack (the modelled platform), tare | 1 | 2,890.0 | 2,890.0 | published | ZIM 20' flat rack tare 2,890 kg (DSV 2,360, ONE 3,050) [link](https://www.zim.com/help/zim-shipping-containers/flat-rack) | one a platform |
| a | skids | steel skids: two W10x33 runners 6.06 m + 4 cross ties | 1 | 750.0 | 750.0 | ours | 2 x 6.06 m x 49.1 kg/m = 595 kg + 155 kg ties; to slide off a tilt bed and bear on the ground bed | one set a platform |
| a | skids | deck sub-frame under the pedestals | 1 | 250.0 | 250.0 | ours | plates and beams spreading pedestal moments to the rack's side rails | one a platform |
| b | arms | KUKA KR 210 R2700-2: module arm (module_arm_b) | 1 | 1,077.0 | 1,077.0 | published | KUKA data sheet, weight approx. 1077 kg [link](https://teswel.ru/upload/iblock/25d/hi001104md7ig2a0ea13s3ke45u9ovd4.pdf) | one a station place (layout) |
| b | pedestals | pedestal, module arm (module_arm_b), base at 1.20 m | 1 | 730.0 | 730.0 | derived | Mk 44300 N m, Fh 19900 N (pedestal.py) [link](https://res.cloudinary.com/reshape-prod/image/upload/v1707151125/products/documents/sheoo7fuf9qfcj8otvid.pdf) | SHS 550x20.0, plates 40 mm; stiffness binds (pedestal.py) |
| b | controllers | KR C4 cabinet, module arm (module_arm_b) | 1 | 150.0 | 150.0 | published | KUKA KR C4 brochure, KR C4 weight 150 kg [link](https://cdn.sigmaequipment.com/files/attachment/KUKA_PB_CONTROLLERS_EN.pdf) | one cabinet an arm: each KR C4 drives one 6-axis robot (6-9 axes max) |
| b | controllers | smartPAD teach pendant, module arm (module_arm_b) | 1 | 1.1 | 1.1 | published | KUKA KR C4 brochure, smartPAD 1,100 g [link](https://cdn.sigmaequipment.com/files/attachment/KUKA_PB_CONTROLLERS_EN.pdf) | one a controller |
| b | cabling | arm-to-cabinet cables (motor, data), module arm (module_arm_b) | 1 | 40.0 | 40.0 | ours | KUKA publishes no cable mass; ~10 m of motor and data cable a set | one set an arm |
| b | sensors | 3D camera (Zivid 2+ M60 class), module arm (module_arm_b) | 1 | 1.0 | 1.0 | published | Zivid 2+ M60, 1,000 g [link](https://www.zivid.com/zivid-2-plus) | one on each arm (the cell senses each take and set) |
| b | sensors | camera mount and cable, module arm (module_arm_b) | 1 | 2.0 | 2.0 | ours | bracket and 10 m cable | one a camera |
| b | arms | KUKA KR 10 R1100-2: nut arms (nut_arm_0/1) | 2 | 55.0 | 110.0 | published | KUKA data sheet, weight approx. 55 kg [link](https://hci.rwth-aachen.de/files/200311-KUKA-KR-10-R1100-2-Industrial-Robot-Specs-0000290003_EN.pdf) | one a station place (layout) |
| b | pedestals | pedestal, nut arms (nut_arm_0/1), base at 0.85 m | 2 | 75.0 | 150.0 | derived | Mk 698 N m, Fh 891 N (pedestal.py) [link](https://res.cloudinary.com/reshape-prod/image/upload/v1707151125/products/documents/sheoo7fuf9qfcj8otvid.pdf) | SHS 180x6.0, plates 20 mm; stiffness binds (pedestal.py) |
| b | controllers | KR C4 compact cabinet, nut arms (nut_arm_0/1) | 2 | 33.0 | 66.0 | published | KUKA KR C4 brochure, KR C4 compact weight 33 kg [link](https://cdn.sigmaequipment.com/files/attachment/KUKA_PB_CONTROLLERS_EN.pdf) | one cabinet an arm: each KR C4 drives one 6-axis robot (6-9 axes max) |
| b | controllers | smartPAD teach pendant, nut arms (nut_arm_0/1) | 2 | 1.1 | 2.2 | published | KUKA KR C4 brochure, smartPAD 1,100 g [link](https://cdn.sigmaequipment.com/files/attachment/KUKA_PB_CONTROLLERS_EN.pdf) | one a controller |
| b | cabling | arm-to-cabinet cables (motor, data), nut arms (nut_arm_0/1) | 2 | 8.0 | 16.0 | ours | KUKA publishes no cable mass; ~10 m of motor and data cable a set | one set an arm |
| b | sensors | 3D camera (Zivid 2+ M60 class), nut arms (nut_arm_0/1) | 2 | 1.0 | 2.0 | published | Zivid 2+ M60, 1,000 g [link](https://www.zivid.com/zivid-2-plus) | one on each arm (the cell senses each take and set) |
| b | sensors | camera mount and cable, nut arms (nut_arm_0/1) | 2 | 2.0 | 4.0 | ours | bracket and 10 m cable | one a camera |
| b | arms | KUKA KR 20 R1810-2: rivet arms (rivet_arm_01/03/11) | 3 | 255.0 | 765.0 | published | KUKA data sheet, weight approx. 255 kg [link](https://www.quicktimeonline.com/assets/images/pdf/KUKA/KR%2020%20R1810-2.pdf) | one a station place (layout) |
| b | pedestals | pedestal, rivet arms (rivet_arm_01/03/11), base at 0.45 m | 3 | 125.0 | 375.0 | derived | Mk 4052 N m, Fh 3760 N (pedestal.py) [link](https://res.cloudinary.com/reshape-prod/image/upload/v1707151125/products/documents/sheoo7fuf9qfcj8otvid.pdf) | SHS 140x5.0, plates 25 mm; stiffness binds (pedestal.py) |
| b | controllers | KR C4 smallsize-2 cabinet, rivet arms (rivet_arm_01/03/11) | 3 | 60.0 | 180.0 | published | KUKA KR C4 brochure, KR C4 smallsize-2 weight 60 kg [link](https://cdn.sigmaequipment.com/files/attachment/KUKA_PB_CONTROLLERS_EN.pdf) | one cabinet an arm: each KR C4 drives one 6-axis robot (6-9 axes max) |
| b | controllers | smartPAD teach pendant, rivet arms (rivet_arm_01/03/11) | 3 | 1.1 | 3.3 | published | KUKA KR C4 brochure, smartPAD 1,100 g [link](https://cdn.sigmaequipment.com/files/attachment/KUKA_PB_CONTROLLERS_EN.pdf) | one a controller |
| b | cabling | arm-to-cabinet cables (motor, data), rivet arms (rivet_arm_01/03/11) | 3 | 15.0 | 45.0 | ours | KUKA publishes no cable mass; ~10 m of motor and data cable a set | one set an arm |
| b | sensors | 3D camera (Zivid 2+ M60 class), rivet arms (rivet_arm_01/03/11) | 3 | 1.0 | 3.0 | published | Zivid 2+ M60, 1,000 g [link](https://www.zivid.com/zivid-2-plus) | one on each arm (the cell senses each take and set) |
| b | sensors | camera mount and cable, rivet arms (rivet_arm_01/03/11) | 3 | 2.0 | 6.0 | ours | bracket and 10 m cable | one a camera |
| b | arms | KUKA KR 20 R1810-2: rivet arm (rivet_arm_13) | 1 | 255.0 | 255.0 | published | KUKA data sheet, weight approx. 255 kg [link](https://www.quicktimeonline.com/assets/images/pdf/KUKA/KR%2020%20R1810-2.pdf) | one a station place (layout) |
| b | pedestals | pedestal, rivet arm (rivet_arm_13), base at 0.65 m | 1 | 145.0 | 145.0 | derived | Mk 4052 N m, Fh 3760 N (pedestal.py) [link](https://res.cloudinary.com/reshape-prod/image/upload/v1707151125/products/documents/sheoo7fuf9qfcj8otvid.pdf) | SHS 250x8.0, plates 25 mm; stiffness binds (pedestal.py) |
| b | controllers | KR C4 smallsize-2 cabinet, rivet arm (rivet_arm_13) | 1 | 60.0 | 60.0 | published | KUKA KR C4 brochure, KR C4 smallsize-2 weight 60 kg [link](https://cdn.sigmaequipment.com/files/attachment/KUKA_PB_CONTROLLERS_EN.pdf) | one cabinet an arm: each KR C4 drives one 6-axis robot (6-9 axes max) |
| b | controllers | smartPAD teach pendant, rivet arm (rivet_arm_13) | 1 | 1.1 | 1.1 | published | KUKA KR C4 brochure, smartPAD 1,100 g [link](https://cdn.sigmaequipment.com/files/attachment/KUKA_PB_CONTROLLERS_EN.pdf) | one a controller |
| b | cabling | arm-to-cabinet cables (motor, data), rivet arm (rivet_arm_13) | 1 | 15.0 | 15.0 | ours | KUKA publishes no cable mass; ~10 m of motor and data cable a set | one set an arm |
| b | sensors | 3D camera (Zivid 2+ M60 class), rivet arm (rivet_arm_13) | 1 | 1.0 | 1.0 | published | Zivid 2+ M60, 1,000 g [link](https://www.zivid.com/zivid-2-plus) | one on each arm (the cell senses each take and set) |
| b | sensors | camera mount and cable, rivet arm (rivet_arm_13) | 1 | 2.0 | 2.0 | ours | bracket and 10 m cable | one a camera |
| b | tools | module vacuum gripper (module_arm_b) | 1 | 36.0 | 36.0 | ours | scorecard figure (layout) | one an arm |
| b | power | vacuum pump for module gripper b | 1 | 25.0 | 25.0 | ours | small electric vacuum pump; none chosen | one a module gripper |
| b | tools | nutrunner Atlas Copco QST42-20CT (nut_arm_0/1) | 2 | 3.4 | 6.8 | published | Atlas Copco QST42-20CT 3.4 kg (library mechanisms-and-fastening, run 198) | one an arm |
| b | controllers | nutrunner controller Atlas Copco Power Focus 6000 | 2 | 11.9 | 23.8 | published | Power Focus 6000 (8436 1800 02) 11.92 kg [link](https://atlascopco.com/en-ca/itba/products/assembly-solutions/electric-assembly-systems/power-focus-6000-sku8436180002) | one a tool (a PF6000 drives one tool) |
| b | tools | rivet gun GAV HF + mount (rivet_arm_01/03/11/13) | 4 | 8.0 | 32.0 | ours | scorecard 8 kg; gun ~7 kg published (GAV brochure) | one an arm |
| b | feeders | Gesipa GAV HF supply unit (rivet_feed_*) | 4 | 270.0 | 1,080.0 | published | Gesipa GAV brochure 2023, GAV HF Versorgungseinheit 270 kg [link](https://irp.cdn-website.com/0587831a/files/uploaded/GAV_Broschuere_DE_2023.pdf) | one a gun |
| b | cabling | rivet feed and hydraulic hose package | 4 | 12.0 | 48.0 | ours | feed hose, pressure hose, mandrel hose, ~5 m | one a gun |
| b | stands and magazines | module pallet dock (pallet 1, beside platform b) | 1 | 250.0 | 250.0 | ours | as pallet 0's | one a pallet |
| b | power | air compressor, rotary screw ~3 m3/min at 7 bar | 1 | 450.0 | 450.0 | ours | 8 GAV HF x 340 NL/min mandrel suction + 30 NL a rivet (published, GAV brochure) = 2.8 m3/min; 18-22 kW class [link](https://irp.cdn-website.com/0587831a/files/uploaded/GAV_Broschuere_DE_2023.pdf) | one a cell |
| b | power | air receiver 500 l, dryer, filters | 1 | 200.0 | 200.0 | ours | receiver and refrigerant dryer for the compressor | one a cell |
| b | power | diesel generator Atlas Copco QAS 100 (100 kVA), ready to operate | 1 | 1,950.0 | 1,950.0 | published | QAS 100 basic unit, standard frame, 1,950 kg ready to operate [link](https://www.colle.eu/media/4120/atlas-copco-qas100-en.pdf) | one a cell; ~110 kVA connected (14 cabinets, 8 GAV HF <8 A, compressor), diversity 0.6 (ours) |
| b | power | power distribution cabinet (main switch, breakers) | 1 | 150.0 | 150.0 | ours | KR C4 takes 3 x 380-480 V without transformer (published), so no transformer | one a platform |
| b | cabling | cable trays and platform power/data cabling | 1 | 100.0 | 100.0 | ours | trays along the deck, feeders to each cabinet | one a platform |
| b | sensors | lidar (Ouster OS1 class) for calibration | 2 | 0.4 | 0.8 | published | Ouster OS1 rev6 datasheet 396 g [link](https://autonomoustuff.com/-/media/Images/Hexagon/Hexagon-Core/autonomousstuff/pdf/ouster-os1-rev6-datasheet.ashx) | two a platform: each platform sees the other and the rover |
| b | sensors | vision and cell computer, network switch | 1 | 15.0 | 15.0 | ours | industrial PC and switch | one a platform |
| b | sensors | safety laser scanners, e-stops, light curtains | 1 | 20.0 | 20.0 | ours | 4 scanners ~1.5 kg + stations | one set a platform |
| b | platform | 20 ft flat rack (the modelled platform), tare | 1 | 2,890.0 | 2,890.0 | published | ZIM 20' flat rack tare 2,890 kg (DSV 2,360, ONE 3,050) [link](https://www.zim.com/help/zim-shipping-containers/flat-rack) | one a platform |
| b | skids | steel skids: two W10x33 runners 6.06 m + 4 cross ties | 1 | 750.0 | 750.0 | ours | 2 x 6.06 m x 49.1 kg/m = 595 kg + 155 kg ties; to slide off a tilt bed and bear on the ground bed | one set a platform |
| b | skids | deck sub-frame under the pedestals | 1 | 250.0 | 250.0 | ours | plates and beams spreading pedestal moments to the rack's side rails | one a platform |

## Rows, line I (baseline)

<!-- rows_I -->
| P | Category | Item | Qty | kg each | kg | Basis | Source / reasoning | Sized |
|---|---|---|---|---|---|---|---|---|
| a | arms | KUKA KR 20 R1810-2: rail arms (rail_arm_0/1) | 2 | 255.0 | 510.0 | published | KUKA data sheet, weight approx. 255 kg [link](https://www.quicktimeonline.com/assets/images/pdf/KUKA/KR%2020%20R1810-2.pdf) | one a station place (layout) |
| a | pedestals | pedestal, rail arms (rail_arm_0/1), base at 1.10 m | 2 | 225.0 | 450.0 | derived | Mk 4052 N m, Fh 3760 N (pedestal.py) [link](https://res.cloudinary.com/reshape-prod/image/upload/v1707151125/products/documents/sheoo7fuf9qfcj8otvid.pdf) | SHS 350x10.0, plates 25 mm; stiffness binds (pedestal.py) |
| a | controllers | KR C4 smallsize-2 cabinet, rail arms (rail_arm_0/1) | 2 | 60.0 | 120.0 | published | KUKA KR C4 brochure, KR C4 smallsize-2 weight 60 kg [link](https://cdn.sigmaequipment.com/files/attachment/KUKA_PB_CONTROLLERS_EN.pdf) | one cabinet an arm: each KR C4 drives one 6-axis robot (6-9 axes max) |
| a | controllers | smartPAD teach pendant, rail arms (rail_arm_0/1) | 2 | 1.1 | 2.2 | published | KUKA KR C4 brochure, smartPAD 1,100 g [link](https://cdn.sigmaequipment.com/files/attachment/KUKA_PB_CONTROLLERS_EN.pdf) | one a controller |
| a | cabling | arm-to-cabinet cables (motor, data), rail arms (rail_arm_0/1) | 2 | 15.0 | 30.0 | ours | KUKA publishes no cable mass; ~10 m of motor and data cable a set | one set an arm |
| a | sensors | 3D camera (Zivid 2+ M60 class), rail arms (rail_arm_0/1) | 2 | 1.0 | 2.0 | published | Zivid 2+ M60, 1,000 g [link](https://www.zivid.com/zivid-2-plus) | one on each arm (the cell senses each take and set) |
| a | sensors | camera mount and cable, rail arms (rail_arm_0/1) | 2 | 2.0 | 4.0 | ours | bracket and 10 m cable | one a camera |
| a | arms | KUKA KR 210 R2700-2: module arm (module_arm_a) | 1 | 1,077.0 | 1,077.0 | published | KUKA data sheet, weight approx. 1077 kg [link](https://teswel.ru/upload/iblock/25d/hi001104md7ig2a0ea13s3ke45u9ovd4.pdf) | one a station place (layout) |
| a | pedestals | pedestal, module arm (module_arm_a), base at 1.20 m | 1 | 730.0 | 730.0 | derived | Mk 44300 N m, Fh 19900 N (pedestal.py) [link](https://res.cloudinary.com/reshape-prod/image/upload/v1707151125/products/documents/sheoo7fuf9qfcj8otvid.pdf) | SHS 550x20.0, plates 40 mm; stiffness binds (pedestal.py) |
| a | controllers | KR C4 cabinet, module arm (module_arm_a) | 1 | 150.0 | 150.0 | published | KUKA KR C4 brochure, KR C4 weight 150 kg [link](https://cdn.sigmaequipment.com/files/attachment/KUKA_PB_CONTROLLERS_EN.pdf) | one cabinet an arm: each KR C4 drives one 6-axis robot (6-9 axes max) |
| a | controllers | smartPAD teach pendant, module arm (module_arm_a) | 1 | 1.1 | 1.1 | published | KUKA KR C4 brochure, smartPAD 1,100 g [link](https://cdn.sigmaequipment.com/files/attachment/KUKA_PB_CONTROLLERS_EN.pdf) | one a controller |
| a | cabling | arm-to-cabinet cables (motor, data), module arm (module_arm_a) | 1 | 40.0 | 40.0 | ours | KUKA publishes no cable mass; ~10 m of motor and data cable a set | one set an arm |
| a | sensors | 3D camera (Zivid 2+ M60 class), module arm (module_arm_a) | 1 | 1.0 | 1.0 | published | Zivid 2+ M60, 1,000 g [link](https://www.zivid.com/zivid-2-plus) | one on each arm (the cell senses each take and set) |
| a | sensors | camera mount and cable, module arm (module_arm_a) | 1 | 2.0 | 2.0 | ours | bracket and 10 m cable | one a camera |
| a | tools | rail gripper (rail_arm_0/1) | 2 | 10.0 | 20.0 | ours | scorecard figure (layout) | one an arm |
| a | tools | module vacuum gripper (module_arm_a) | 1 | 36.0 | 36.0 | ours | scorecard figure (layout) | one an arm |
| a | power | vacuum pump for module gripper a | 1 | 25.0 | 25.0 | ours | small electric vacuum pump; none chosen | one a module gripper |
| a | rivet units | rivet frame (rivet_frame_0a/1a) | 2 | 90.0 | 180.0 | ours | scorecard envelope (task 284) | one a unit, 2 units a platform |
| a | rivet units | rivet heads, 2 GAV HF guns + carriage (rivet_heads_0a/1a) | 2 | 60.0 | 120.0 | ours | scorecard envelope; guns ~7 kg each published (GAV brochure) | one a unit |
| a | feeders | Gesipa GAV HF supply unit (I's rivet heads, not counted today) | 4 | 270.0 | 1,080.0 | published | Gesipa GAV brochure 2023, GAV HF Versorgungseinheit 270 kg [link](https://irp.cdn-website.com/0587831a/files/uploaded/GAV_Broschuere_DE_2023.pdf) | one a gun (unit and gun joined by one hose): 4 guns on each platform |
| a | cabling | rivet feed and hydraulic hose package | 4 | 12.0 | 48.0 | ours | feed hose, pressure hose, mandrel hose, ~5 m | one a gun |
| a | stands and magazines | rail magazine, two lanes (stocks.rails), empty | 1 | 120.0 | 120.0 | ours | two 0.95 x 0.30 x 0.96 m steel lanes; rails (205 kg of 40) not counted | one for both rail arms |
| a | stands and magazines | module pallet dock (pallet 0, beside platform a) | 1 | 250.0 | 250.0 | ours | steel stand 0.752 m high under a 36-module pallet (~1.3 t), stowed on deck | one a pallet |
| a | stands and magazines | tube feed stand (+Y end), two trestles | 1 | 300.0 | 300.0 | ours | two trestles for 10.6 m tubes, stowed on deck | one a cell |
| a | power | power distribution cabinet (main switch, breakers) | 1 | 150.0 | 150.0 | ours | KR C4 takes 3 x 380-480 V without transformer (published), so no transformer | one a platform |
| a | cabling | cable trays and platform power/data cabling | 1 | 100.0 | 100.0 | ours | trays along the deck, feeders to each cabinet | one a platform |
| a | sensors | lidar (Ouster OS1 class) for calibration | 2 | 0.4 | 0.8 | published | Ouster OS1 rev6 datasheet 396 g [link](https://autonomoustuff.com/-/media/Images/Hexagon/Hexagon-Core/autonomousstuff/pdf/ouster-os1-rev6-datasheet.ashx) | two a platform: each platform sees the other and the rover |
| a | sensors | vision and cell computer, network switch | 1 | 15.0 | 15.0 | ours | industrial PC and switch | one a platform |
| a | sensors | safety laser scanners, e-stops, light curtains | 1 | 20.0 | 20.0 | ours | 4 scanners ~1.5 kg + stations | one set a platform |
| a | controllers | cell PLC and safety controller cabinet | 1 | 60.0 | 60.0 | ours | line sequencing, rover handshake | one a cell |
| a | platform | 20 ft flat rack (the modelled platform), tare | 1 | 2,890.0 | 2,890.0 | published | ZIM 20' flat rack tare 2,890 kg (DSV 2,360, ONE 3,050) [link](https://www.zim.com/help/zim-shipping-containers/flat-rack) | one a platform |
| a | skids | steel skids: two W10x33 runners 6.06 m + 4 cross ties | 1 | 750.0 | 750.0 | ours | 2 x 6.06 m x 49.1 kg/m = 595 kg + 155 kg ties; to slide off a tilt bed and bear on the ground bed | one set a platform |
| a | skids | deck sub-frame under the pedestals | 1 | 250.0 | 250.0 | ours | plates and beams spreading pedestal moments to the rack's side rails | one a platform |
| b | arms | KUKA KR 210 R2700-2: module arm (module_arm_b) | 1 | 1,077.0 | 1,077.0 | published | KUKA data sheet, weight approx. 1077 kg [link](https://teswel.ru/upload/iblock/25d/hi001104md7ig2a0ea13s3ke45u9ovd4.pdf) | one a station place (layout) |
| b | pedestals | pedestal, module arm (module_arm_b), base at 1.20 m | 1 | 730.0 | 730.0 | derived | Mk 44300 N m, Fh 19900 N (pedestal.py) [link](https://res.cloudinary.com/reshape-prod/image/upload/v1707151125/products/documents/sheoo7fuf9qfcj8otvid.pdf) | SHS 550x20.0, plates 40 mm; stiffness binds (pedestal.py) |
| b | controllers | KR C4 cabinet, module arm (module_arm_b) | 1 | 150.0 | 150.0 | published | KUKA KR C4 brochure, KR C4 weight 150 kg [link](https://cdn.sigmaequipment.com/files/attachment/KUKA_PB_CONTROLLERS_EN.pdf) | one cabinet an arm: each KR C4 drives one 6-axis robot (6-9 axes max) |
| b | controllers | smartPAD teach pendant, module arm (module_arm_b) | 1 | 1.1 | 1.1 | published | KUKA KR C4 brochure, smartPAD 1,100 g [link](https://cdn.sigmaequipment.com/files/attachment/KUKA_PB_CONTROLLERS_EN.pdf) | one a controller |
| b | cabling | arm-to-cabinet cables (motor, data), module arm (module_arm_b) | 1 | 40.0 | 40.0 | ours | KUKA publishes no cable mass; ~10 m of motor and data cable a set | one set an arm |
| b | sensors | 3D camera (Zivid 2+ M60 class), module arm (module_arm_b) | 1 | 1.0 | 1.0 | published | Zivid 2+ M60, 1,000 g [link](https://www.zivid.com/zivid-2-plus) | one on each arm (the cell senses each take and set) |
| b | sensors | camera mount and cable, module arm (module_arm_b) | 1 | 2.0 | 2.0 | ours | bracket and 10 m cable | one a camera |
| b | arms | KUKA KR 10 R1100-2: nut arms (nut_arm_0/1) | 2 | 55.0 | 110.0 | published | KUKA data sheet, weight approx. 55 kg [link](https://hci.rwth-aachen.de/files/200311-KUKA-KR-10-R1100-2-Industrial-Robot-Specs-0000290003_EN.pdf) | one a station place (layout) |
| b | pedestals | pedestal, nut arms (nut_arm_0/1), base at 0.85 m | 2 | 75.0 | 150.0 | derived | Mk 698 N m, Fh 891 N (pedestal.py) [link](https://res.cloudinary.com/reshape-prod/image/upload/v1707151125/products/documents/sheoo7fuf9qfcj8otvid.pdf) | SHS 180x6.0, plates 20 mm; stiffness binds (pedestal.py) |
| b | controllers | KR C4 compact cabinet, nut arms (nut_arm_0/1) | 2 | 33.0 | 66.0 | published | KUKA KR C4 brochure, KR C4 compact weight 33 kg [link](https://cdn.sigmaequipment.com/files/attachment/KUKA_PB_CONTROLLERS_EN.pdf) | one cabinet an arm: each KR C4 drives one 6-axis robot (6-9 axes max) |
| b | controllers | smartPAD teach pendant, nut arms (nut_arm_0/1) | 2 | 1.1 | 2.2 | published | KUKA KR C4 brochure, smartPAD 1,100 g [link](https://cdn.sigmaequipment.com/files/attachment/KUKA_PB_CONTROLLERS_EN.pdf) | one a controller |
| b | cabling | arm-to-cabinet cables (motor, data), nut arms (nut_arm_0/1) | 2 | 8.0 | 16.0 | ours | KUKA publishes no cable mass; ~10 m of motor and data cable a set | one set an arm |
| b | sensors | 3D camera (Zivid 2+ M60 class), nut arms (nut_arm_0/1) | 2 | 1.0 | 2.0 | published | Zivid 2+ M60, 1,000 g [link](https://www.zivid.com/zivid-2-plus) | one on each arm (the cell senses each take and set) |
| b | sensors | camera mount and cable, nut arms (nut_arm_0/1) | 2 | 2.0 | 4.0 | ours | bracket and 10 m cable | one a camera |
| b | tools | module vacuum gripper (module_arm_b) | 1 | 36.0 | 36.0 | ours | scorecard figure (layout) | one an arm |
| b | power | vacuum pump for module gripper b | 1 | 25.0 | 25.0 | ours | small electric vacuum pump; none chosen | one a module gripper |
| b | tools | nutrunner Atlas Copco QST42-20CT (nut_arm_0/1) | 2 | 3.4 | 6.8 | published | Atlas Copco QST42-20CT 3.4 kg (library mechanisms-and-fastening, run 198) | one an arm |
| b | controllers | nutrunner controller Atlas Copco Power Focus 6000 | 2 | 11.9 | 23.8 | published | Power Focus 6000 (8436 1800 02) 11.92 kg [link](https://atlascopco.com/en-ca/itba/products/assembly-solutions/electric-assembly-systems/power-focus-6000-sku8436180002) | one a tool (a PF6000 drives one tool) |
| b | rivet units | rivet frame (rivet_frame_0b/1b) | 2 | 90.0 | 180.0 | ours | scorecard envelope (task 284) | one a unit, 2 units a platform |
| b | rivet units | rivet heads, 2 GAV HF guns + carriage (rivet_heads_0b/1b) | 2 | 60.0 | 120.0 | ours | scorecard envelope; guns ~7 kg each published (GAV brochure) | one a unit |
| b | feeders | Gesipa GAV HF supply unit (I's rivet heads, not counted today) | 4 | 270.0 | 1,080.0 | published | Gesipa GAV brochure 2023, GAV HF Versorgungseinheit 270 kg [link](https://irp.cdn-website.com/0587831a/files/uploaded/GAV_Broschuere_DE_2023.pdf) | one a gun (unit and gun joined by one hose): 4 guns on each platform |
| b | cabling | rivet feed and hydraulic hose package | 4 | 12.0 | 48.0 | ours | feed hose, pressure hose, mandrel hose, ~5 m | one a gun |
| b | stands and magazines | module pallet dock (pallet 1, beside platform b) | 1 | 250.0 | 250.0 | ours | as pallet 0's | one a pallet |
| b | power | air compressor, rotary screw ~3 m3/min at 7 bar | 1 | 450.0 | 450.0 | ours | 8 GAV HF x 340 NL/min mandrel suction + 30 NL a rivet (published, GAV brochure) = 2.8 m3/min; 18-22 kW class [link](https://irp.cdn-website.com/0587831a/files/uploaded/GAV_Broschuere_DE_2023.pdf) | one a cell |
| b | power | air receiver 500 l, dryer, filters | 1 | 200.0 | 200.0 | ours | receiver and refrigerant dryer for the compressor | one a cell |
| b | power | diesel generator Atlas Copco QAS 100 (100 kVA), ready to operate | 1 | 1,950.0 | 1,950.0 | published | QAS 100 basic unit, standard frame, 1,950 kg ready to operate [link](https://www.colle.eu/media/4120/atlas-copco-qas100-en.pdf) | one a cell; ~110 kVA connected (14 cabinets, 8 GAV HF <8 A, compressor), diversity 0.6 (ours) |
| b | power | power distribution cabinet (main switch, breakers) | 1 | 150.0 | 150.0 | ours | KR C4 takes 3 x 380-480 V without transformer (published), so no transformer | one a platform |
| b | cabling | cable trays and platform power/data cabling | 1 | 100.0 | 100.0 | ours | trays along the deck, feeders to each cabinet | one a platform |
| b | sensors | lidar (Ouster OS1 class) for calibration | 2 | 0.4 | 0.8 | published | Ouster OS1 rev6 datasheet 396 g [link](https://autonomoustuff.com/-/media/Images/Hexagon/Hexagon-Core/autonomousstuff/pdf/ouster-os1-rev6-datasheet.ashx) | two a platform: each platform sees the other and the rover |
| b | sensors | vision and cell computer, network switch | 1 | 15.0 | 15.0 | ours | industrial PC and switch | one a platform |
| b | sensors | safety laser scanners, e-stops, light curtains | 1 | 20.0 | 20.0 | ours | 4 scanners ~1.5 kg + stations | one set a platform |
| b | platform | 20 ft flat rack (the modelled platform), tare | 1 | 2,890.0 | 2,890.0 | published | ZIM 20' flat rack tare 2,890 kg (DSV 2,360, ONE 3,050) [link](https://www.zim.com/help/zim-shipping-containers/flat-rack) | one a platform |
| b | skids | steel skids: two W10x33 runners 6.06 m + 4 cross ties | 1 | 750.0 | 750.0 | ours | 2 x 6.06 m x 49.1 kg/m = 595 kg + 155 kg ties; to slide off a tilt bed and bear on the ground bed | one set a platform |
| b | skids | deck sub-frame under the pedestals | 1 | 250.0 | 250.0 | ours | plates and beams spreading pedestal moments to the rack's side rails | one a platform |

## Pedestals: derived steel for each arm's tipping moment

Replaces the flat guesses (KR 210 900 kg, KR 20 150, KR 10 60). Inputs: KUKA's foundation
loads for the **KR 210 R3300-2 K** (MA KR QUANTEC-2 K+P V6, 26.01.2024, §4.7.4: F(v max)
25,700 N, F(h max) 19,900 N, M(k max) 44,300 N m; 1,266 kg, 210 kg, 3.3 m), used for the
KR 210 R2700-2 as an upper bound (the same family, heavier and longer; the floor R2700-2's
table was not found). KUKA's tables for the KR 20 R1810-2 and KR 10 R1100-2 were not found;
their loads are scaled from the R3300-2 K's ratios: M(k) by the static lever of the stretched
arm (its mass at a quarter reach plus its maximum payload at full reach, ratio 2.60), F(v) and
F(h) by weight (ours). The pedestal (ours): an S355 square hollow section from the deck
(0.37 m) to the arm's base (the layout's `base_pos` z), wall at least b/35; a top plate one
footprint + 0.10 m square and a base plate the column + 0.30 m, 40 / 25 / 20 mm thick (KR 210 /
20 / 10); four gussets. The lightest standard section meeting **strength** (1.5 x loads,
355 MPa) and **stiffness** (top rotation ≤ 0.1 mrad under M(k max) + F(h max): 0.27 mm at the
KR 210's flange at full reach) is taken. Stiffness binds every column; plates are 66-99 % of
each mass. Loosening the rotation to 0.5 mrad takes the KR 210's to 595 kg; 25 mm plates, 560.

<!-- pedestals -->
| Arm | Base z m | Fv max N | Fh max N | Mk max N m | Column (SHS) | h m | Column kg | Plates + gussets kg | Total kg | Rounded |
|---|---|---|---|---|---|---|---|---|---|---|
| kr210_r2700_2 | 1.20 | 25700 | 19900 | 44300 | 550 x 20.0 mm | 0.75 | 249.6 | 481.6 | 731.2 | 730 |
| kr20_r1810_2 | 1.10 | 4856 | 3760 | 4052 | 350 x 10.0 mm | 0.68 | 72.6 | 152.9 | 225.5 | 225 |
| kr10_r1100_2 | 0.85 | 1151 | 891 | 698 | 180 x 6.0 mm | 0.44 | 14.4 | 62.8 | 77.3 | 75 |
| kr20_r1810_2 | 0.45 | 4856 | 3760 | 4052 | 140 x 5.0 mm | 0.03 | 0.6 | 125.2 | 125.8 | 125 |
| kr20_r1810_2 | 0.65 | 4856 | 3760 | 4052 | 250 x 8.0 mm | 0.23 | 14.0 | 129.3 | 143.3 | 145 |

Line J changes: module 900 → 730, rail 150 → 225, nut 60 → 75, rivet 150 → 125 (145 for
rivet_arm_13): J's pedestals 3,420 → 3,080 kg, I's 2,220 → 2,060.

## Landoll-type tilt-bed delivery (R3)

- **Models (Landoll 440/455 traveling-axle brochure, 10/2025):** 440 rated 40 ton (80,000 lb,
  frame), 455 55 ton; deck rating 50,000 lb in 10 ft (70,000 optional); **6.5° load angle**;
  loaded deck height 37 in; lengths 41, 45, 48, 50 (CA), 53 ft; estimated weight 440-41'
  16,820 lb to 440-53' 19,610 lb (±3 %). The 53 ft model's lower (tilting) deck is 518 in
  (13.16 m) and the 50 ft 482 in by Landoll's line drawing (read through a search extract, not
  opened). Deck width 102 in.
- **Does a 20 ft platform with 13,608 kg aboard fit?** Yes by weight and length: platform +
  skids + sub-frame + 13,608 kg = 17,498 kg (38,577 lb) over 20 ft, under the 50,000 lb-in-10-ft
  deck rating and the 80,000 lb frame; 6.06 m on a 13.16 m deck; 2.438 m wide (legal 2.59).
  **Height is the tight one:** the stow envelope is 2.896 m from the ground with the rack on the
  ground; on a 37 in (0.94 m) deck that is 3.836 m, and **with 0.247 m W10 skids beneath 4.083 m
  against 13 ft 6 in (4.115 m)**, the common eastern limit: 32 mm to spare. Skids recessed into
  the rack's underside, or a lower stow envelope, buy it back. Two platforms fit one 53 ft deck by
  length (12.12 m) but not by weight (below).
- **What the tilt means.** At 6.5° the platform sees 0.11 g along its length while it slides on or
  off, and its tail meets the ground first. US cargo securement (49 CFR 393.102) asks 0.8 g
  forward, 0.5 g rearward, 0.5 g sideways; **securing for the road covers the tilt**. Arms ride in
  their transport pose on their brakes, bolted pedestals; everything else is bolted or strapped,
  secured at 0.8 g in any horizontal direction, seven times the tilt's 0.11 g. Free-standing items tip
  under road loads before the tilt: a GAV HF supply unit (0.4 x 0.4 x 1.0 m, centre ~0.5 m) tips at
  tan⁻¹(0.2/0.5) = 22° static, 0.4 g, so it must be bolted. The deck also tilts during set-down
  with the platform's front still on the trailer: anything hanging (cables, hoses) must be
  stowed so a 6.5° pitch and the tail's ground contact cannot pinch it. The calibration step then
  sees the platforms where the ground bed left them.
- **Road weight, first figure only** (tractor 8,000 kg ours; Landoll 440-53' 19,610 lb published;
  US federal 80,000 lb gross; axle groups 12,000 steer / 34,000 tandem not checked):

<!-- road -->
| Case | Platform gross kg | + trailer + tractor kg | lb | vs 80,000 lb |
|---|---|---|---|---|
| line I platform a | 9,534.1 | 26,429.1 | 58,266 | -21,734 |
| line I platform b | 10,896.7 | 27,791.7 | 61,270 | -18,730 |
| line J platform a | 11,102.5 | 27,997.5 | 61,724 | -18,276 |
| line J platform b | 12,485.1 | 29,380.1 | 64,772 | -15,228 |
| platform at the 13,608 kg limit | 17,498.0 | 34,393.0 | 75,823 | -4,177 |

  Both of J's platforms on one truck: 23,588 + 8,895 + 8,000 = 40,483 kg (89,249 lb), 9,249 lb
  over: two trucks, or an overweight permit, or a cell ≤ ~19,390 kg.

## Five heaviest categories of line J, and lighter choices of the same function (R4)

Hints for the next study, not designs.

| # | Category (J kg) | Lighter choice | Plausible kg | Basis |
|---|---|---|---|---|
| 1 | Platforms 5,780 + skids and sub-frames 2,000 | A purpose-built 20 ft skid deck (the runners are the deck's main members; the end frames are off anyway), or the lightest flat rack published | ~2,000 a platform with skids (from 3,890); DSV's rack 2,360 | ours; published (DSV) |
| 2 | Arms 4,814 | Four rivet arms (run 319): −1,020 kg of arms (−1,870 kg with their pedestals, cabinets, cables and guns, and −1,130 kg of supply units and hoses); module arms ABB IRB 5710-90/2.7 830 kg (library, 237) −494 kg for two; rivet arms KR 10 R1100-2 55 kg each if a 7 kg gun with its hose stays within 11.1 kg and the reach holds | arms ~3,800 with four rivet arms | published masses; reach and payload unverified |
| 3 | Pedestals 3,080 | Thinner plates (25 mm on the KR 210: 560 kg), a looser rotation rule (0.5 mrad: 595), or arms bolted to the deck sub-frame at a lower base where reach allows | ~2,300 | derived |
| 4 | Power and air 2,950 | Site power instead of the on-board generator (moves 1,950 kg off the platform); a 60 kVA unit (QAS 60, 1,805 kg) if a load study allows; no compressor with an electric rivet feed | 1,000-2,800 | published (QAS); ours |
| 5 | Rivet supply units 2,160 | Gesipa GAV 8000 supply unit 100 kg (same brochure), but it sets steel ≤ 6 mm, stainless ≤ 5 mm: our ¼ in stainless bulbing rivet needs a smaller rivet; or four units with four rivet arms | 800-1,080 | published |

Also on the list: KR C5 cabinets (reported 70-90 kg with a 22-25 kg controller against 150 kg
KR C4) and KR C5 micro 9.8 kg for the KR 10s (published).

## Proposed scorecard rows (R5)

Each `mass_in_transit` row gains `platform` ("a" / "b"), `category` (one of: platform, skids,
arms, pedestals, controllers, tools, feeders, rivet units, stands and magazines, cabling,
sensors, power), `qty`, `unit_kg`, `basis` ("published" / "derived" / "ours") and `source`.
Measures: `mass_in_transit_kg` = all rows (the P0 measure); `mass_in_transit_a_kg`,
`mass_in_transit_b_kg`; `transit_load_a_kg`, `transit_load_b_kg` = rows less `platform` and
`skids` (the checker's ≤ 13,608 kg gate moves to these); `mass_in_transit_ours_kg` and
`mass_in_transit_derived_kg` (P1's assumed kilograms). Where rows come from: per arm, the arm
catalogue gains `controller`, `controller_kg`, `pendant_kg`, `cable_kg`; pedestals come from
`pedestal.py`'s rule given `base_pos` z (or stay layout items with `basis: derived`); everything
else (platform, skids, sub-frame, generator, compressor, distribution, sensors, stands, feeders
for unit-mounted guns) becomes layout `items` with `travels_inside`, `rack`, `mass_kg`, `basis`
and `source` as in `rows.csv`. Rows carried today with `component` "items inside" map to their
category by name.

## The rovers, apart

Run 140's rover: body 1,500 kg, masts ~+10 kg each (library `rover.md`); the line runs rovers
back to back. They are not in the totals. Whether they ride on the platforms in transit is the
owner's question: a 5.20 x 1.40 x 0.70 m body does not fit beside the stowed arms on a 6.06 x
2.44 m deck, so they would ride on their own trailer (or under their own power on site).

## What a weighing or a vendor quote would settle

KR C5 cabinet mass and its configuration for each arm (KUKA); foundation loads of the KR 20
R1810-2 and KR 10 R1100-2 (KUKA's specification manuals) and of the floor KR 210 R2700-2;
cable set masses (KUKA); the flat rack's tare without end frames (a weighing); skids, sub-frame
and pedestals (a fabricator's drawing and quote); generator size (a load study) and
compressor (Atlas Copco); grippers (36 kg, 10 kg), pallet docks, tube stand and rail magazine
(drawings); the tractor's tare and whether the Landoll 440 carries a winch for skids (dealer).
