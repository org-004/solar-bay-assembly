# The whole cell's mass in transit

`rows.csv` holds every item a layout carries in transit, one row an item, with its mass, its
basis and its source. The scorecard (`layout/cell_mass.h`) sums a layout's rows into
`mass_in_transit_kg` (the program's P0 measure on 2026-12-08, a gate of 10,700 kg a platform since 2026-12-09), the platforms' loads
`transit_load_a_kg` and `transit_load_b_kg` (each gated at 13,608 kg), and `assumed_kg`, the
kilograms whose basis is not `published` (`assumed_kg_derived` and `assumed_kg_ours` beside it).
Definitions and gates: `layout/scorecard.md`, "The whole cell's mass in transit".

## Columns

| Column | What |
|---|---|
| `layouts` | the layouts the row belongs to, space-separated; a twin `<name>_m8` takes `<name>`'s rows |
| `platform` | `a` or `b` |
| `category`, `item` | what it is |
| `qty`, `unit_kg` | how many, and the mass of one (kg) |
| `basis` | `published` (a maker's or a code's figure, linked), `derived` (computed from published inputs by a stated rule), `ours` (an estimate with its reasoning) |
| `source`, `url`, `sizing` | where the figure comes from, and why this many of this size |

To change a mass, edit its row; to score a new layout, add its name to the rows it shares and
add rows of its own. Then write its cards again (`bazel run //layout:score_layout -- <name>
--refresh`, and its twin's) and `python3 tools/evolution/pages.py write`.

## Where the rows come from (task 329)

- Run 321 (`docs/rover-cell-mass/rows.csv` on branch `org/321-find-what-the-whole-cell`,
  358765c): every row of lines I and J, less two kinds:
  - the diesel generator (1,950 kg): the owner ruled the cell runs on the site's power, so no
    generator or battery bank is carried; the compressor, receiver and dryer stay (the rivet
    tools need air) and so do the distribution cabinets and cabling;
  - the 20 ft flat rack, the W10 skids and the deck sub-frame (3,890 kg a platform): replaced by
    run 325's skid.
- Run 325 (`docs/rover-cell-skids/skid.py` on branch `org/325-find-how-the-skids-should`,
  f2ddc8d): the purpose-built skid of each platform as its items (`category` `skid`): members
  `derived` (AISC section weights, sized by 325's rules), fittings and welds `ours`.
  Skid a 3,204.7 kg, skid b 2,932.6 kg (325 prints 3,204.6: its items rounded to 0.1 kg here).
- Run 344 (`docs/rover-cell-skids/skid.py` on main): K's own skid and pedestal rows (`layouts`
  `rover_cell_line_k` only), sized to the base stiffness the arms need (R1 of
  `docs/rover-cell-skids/README.md`: the tilt that changes during a stop, the pad in series,
  against the tightest tolerance at reach) instead of 325's 0.1 mrad rule, with runners placed on
  the kicker rollers where they serve the arms and an aluminium walkway grating. Skid a 1,936.1 kg
  + pedestals 1,380, skid b 1,891.1 + 1,160, against J's skid and 321's pedestals (a 3,204.7 +
  1,430, b 2,932.6 + 1,130): −2,330.1 kg. I and J keep 325's skid and 321's pedestals.
- Line K (run 319): J's rivet-arm rows with K's four arms (two a platform, bases at 0.45 m, so
  321's 125 kg pedestal), four rivet guns, four GAV HF supply units and four hose packages. No
  new mass or source.
- Line K's services (task 345): K's own rows (I and J keep 321's) for air, power, stands and
  magazines, controllers and cabling, each the lightest item found that does the job for K's
  four guns and ten arms: an Atlas Copco GA 11 VSD+ FF with its dryer (271 kg, sized to four
  GAV HF at a mandrel-suction duty factor of 1.0, 1.82 of 1.95 m³/min) and a 200 l receiver in
  place of the 650 kg compressor, receiver and dryer; KR C5 controllers from KUKA's data sheets
  (controller 22 kg for the KR 20s, dualcab 70 + 22 for the KR 210s, KR C5 micro 9.8 kg for the
  KR 10s); Rittal AX enclosures for the distribution and PLC cabinets; Schmalz ECBPi vacuum
  pumps; Uline pallet stands and Sumner pipe stands for the docks and the tube feed; an 80/20
  frame for the rail magazine; Cablofil trays. The GAV HF supply units stay (one gun a unit;
  the GAV 8000 sets stainless only to 5 mm, the GAV NEO publishes no mass): −1,446.7 kg,
  assumed −1,740.8 kg.
- Task 381 (`docs/rover-cell-skids/skid.py` on main): M's and L's skid and pedestal rows sized
  to 381's allowables: the rivet arms' ±1.4 mm (the float drawing the rivet's tapered tip in)
  and the KR 210's set (±1.40 mm along the tube, its moment's change from the camera's look in
  its plans); L's rivet heads get the XY float (4 x 0.78 kg). M 8,275.1 -> 7,908.0 kg in
  transit, L 10,845.8 -> 10,370.4. M's rows are written by `docs/rover-cell-line-m/rows.py`.

## Totals

| Layout | Whole cell kg | Platform a | Platform b | Robotics only (before) |
|---|---|---|---|---|
| `rover_cell_line_i` (baseline only, never chosen) | 16,838.1 | 8,848.8 | 7,989.3 | 5,692 |
| `rover_cell_line_j` | 19,994.9 | 10,417.2 | 9,577.7 | 10,556 |
| `rover_cell_line_k` | 13,201.7 (16,978.5 before run 344, 14,648.4 before 345) | 6,842.1 | 6,359.6 | 7,824 |

## What the rows do not settle

- I and J carry 325's skid (sized to 0.1 mrad under line J's arms) and 321's pedestals; run
  344's skid would lighten them too (`skid.py --layout rover_cell_line_j`), not taken (task 344
  scores K).
- I's and J's air compressor (450 kg, ours) is sized for eight GAV HF units. K's (task 345) is
  sized for four with Gesipa's mandrel suction running all the time; if Gesipa confirms it
  runs only while a rivet sets, a smaller compressor would do.
- Still `ours` on K's services: the arm-to-cabinet cables, the rivet hose packages, the
  distribution and PLC cabinets' contents, the platforms' cabling, the air filters and the
  magazine's fittings; a weighed set or a vendor quote would source each.
- Rovers (1,500 kg each, ours) are not in the cell's figure: they leave with the bays
  (field placement reports the fleet). Road weight and trucks are in 321's and 325's READMEs.
