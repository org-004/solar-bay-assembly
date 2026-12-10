// The whole cell's mass in transit on a scorecard (task 329; layout/scorecard.md,
// "The whole cell's mass in transit").
//
// Since 2026-12-09 (the owner, directives/objectives.md) the mass in transit
// is a gate, not a measure to lower: each platform with all it carries at
// most 10,700 kg, each on its own 20 ft truck (run 413: a tandem low-deck
// rollback, its drive tandem binds; task 409). Everything is counted (skids,
// arms, pedestals, tools, feeders, controllers, cabling, sensors, power),
// each mass with its basis. The masses are data, not code:
// rover_cell/mass/rows.csv (CELL_MASS overrides the path), one row an item:
//
//   layouts    the layouts the row belongs to, space-separated names; an
//              8-module twin <name>_m8 is the same cell and takes <name>'s rows
//   platform   "a" or "b"
//   category, item, qty (an integer > 0), unit_kg (> 0)
//   basis      published (a maker's or a code's figure), derived (computed
//              from published inputs by a stated rule), ours (an estimate)
//   source, url, sizing   where the figure comes from and how it was sized
//
// A layout with rows is scored on them (ApplyCellMass): mass_in_transit_kg is
// their total, a figure beside the gates (rank "beside", better "gate");
// beside it transit_load_a_kg and transit_load_b_kg, the platforms' totals;
// assumed_kg (P1) the kilograms whose basis is not published, split beside it
// into assumed_kg_derived and assumed_kg_ours; robotics_in_transit_kg the
// figure counted before (the checker's transport row less infed parts). The
// gates transit_load_a_kg and transit_load_b_kg take the place of the
// mass_in_transit_kg gate; a card with the mix also has the gate s_per_module.
// A layout without rows keeps the robotics-only figure and gate. Their limits
// are rules (layout/gate_rules.json, task 453), never written into a card.

#ifndef LAYOUT_CELL_MASS_H_
#define LAYOUT_CELL_MASS_H_

#include <optional>
#include <string>
#include <vector>

#include "bay/flat_rack.h"
#include "layout/scorecard.h"

namespace cell::layout {

// The gates on seconds a module over the mix (the owner, 2026-12-08) and on
// each platform in transit with all it carries (the owner, 2026-12-09: one
// platform a 20 ft tandem low-deck rollback, whose drive tandem's federal
// 34,000 lb binds at 10,808 kg on a 26 ft deck, run 413; the owner set 10,700)
// are rules of layout/gate_rules.json (task 453); the checker's transport mass
// rows keep flat_rack::kTransitMassLimitKg (bay/flat_rack.h), which
// gate_rules_test holds to the same figure.

// What the robotics-only mass_in_transit_kg gate's figure is of.
inline constexpr char kRoboticsInTransit[] =
    "the robotics in transit: the transport row's parts less infed parts (owner's definition)";

// One row of rover_cell/mass/rows.csv.
struct CellMassRow {
  std::vector<std::string> layouts;
  std::string platform, category, item;
  int qty = 0;
  double unit_kg = 0.0;
  std::string basis, source, url, sizing;
};

// rover_cell/mass/rows.csv, or CELL_MASS when it is set.
std::string CellMassPath();

// Reads the rows. Nothing, with *error naming the line, on a header other than
// the one above, a quoted field left open, a platform other than a/b, a qty or
// unit_kg not positive, a basis other than the three, an empty item or source.
std::optional<std::vector<CellMassRow>> LoadCellMass(const std::string& path,
                                                     std::string* error);

// The rows of one layout (its stem's for an 8-module twin <name>_m8 without
// rows of its own); empty when it has none.
std::vector<CellMassRow> CellMassOf(const std::vector<CellMassRow>& rows,
                                    const std::string& layout);

// Sets the card's whole-cell figures, gates and rows from `rows` (the layout's
// own, CellMassOf) and its mix, as the comment above says; with no rows, the
// robotics-only figure and gate. Idempotent: a card read from its file and
// applied again is the same card.
void ApplyCellMass(Scorecard* card, const std::vector<CellMassRow>& rows);

// The same from CellMassPath(); false, with *error, when the file is bad.
bool ApplyCellMassFile(Scorecard* card, std::string* error);

// The card's rows as ScorecardText prints them: kg by platform and basis,
// then each row. Empty for a card without rows.
std::string CellMassText(const Scorecard& card);

}  // namespace cell::layout

#endif  // LAYOUT_CELL_MASS_H_
