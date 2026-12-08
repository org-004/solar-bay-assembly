# The whole cell's mass in transit

`rows.csv` holds every item a layout carries in transit, one row an item, with its mass, its
basis and its source. The scorecard (`layout/cell_mass.h`) sums a layout's rows into
`mass_in_transit_kg` (the program's P0 measure since 2026-12-08), the platforms' loads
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
- Line K (run 319): J's rivet-arm rows with K's four arms (two a platform, bases at 0.45 m, so
  321's 125 kg pedestal), four rivet guns, four GAV HF supply units and four hose packages. No
  new mass or source.

## Totals

| Layout | Whole cell kg | Platform a | Platform b | Robotics only (before) |
|---|---|---|---|---|
| `rover_cell_line_i` (baseline only, never chosen) | 16,838.1 | 8,848.8 | 7,989.3 | 5,692 |
| `rover_cell_line_j` | 19,994.9 | 10,417.2 | 9,577.7 | 10,556 |
| `rover_cell_line_k` | 16,978.5 | 8,919.0 | 8,059.5 | 7,824 |

## What the rows do not settle

- The skid's cross members are sized under line J's arms (325); I and K carry the same skid.
  325's `skid.py --layout` run on K's arms gives skid a 3,062.3 kg and b 2,904.5 kg, 170.4 kg
  less than J's: not taken here (task 329 designs no skid), so K's figure is that much high.
- The air compressor (450 kg, ours) is sized for eight GAV HF units; K has four.
- Rovers (1,500 kg each, ours) are not in the cell's figure: they leave with the bays
  (field placement reports the fleet). Road weight and trucks are in 321's and 325's READMEs.
