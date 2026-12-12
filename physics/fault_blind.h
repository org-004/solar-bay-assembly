// The rivet and nut arms without their own looks (task 499): what the tip's
// (the socket's) error is when the rivet look (L3) or the nut look (L4) is
// skipped, from the poses the cell's other looks already give, and the
// stack's table for the count's text.
//
// With its look, a rivet arm sees the passage and what is left is the look's
// residual (the rows entering outcome:rivet_xy). Without it, the arm sets at
// the hole where the module arm put the module (the module look, L2, saw the
// rails; the module arm knows its own aim), so the tip's error against the
// passage carries what the look took out:
//   - the module's set against its aim: physics' set-down and its yaw, the
//     module arm's own rows of set_xy (not the look's kr210_trueness and
//     kr210_fit: the aim is known to the cell, right or wrong);
//   - the hole on the module: module_hole_rows (half a row, along),
//     module_hole_edge (along), module_hole_span (across, blind.csv);
//   - across, the passage's centre: half the hole's offset from its rail's
//     slot (the passage is their overlap);
//   - the rivet arm's own rows of rivet_xy that are not its look's
//     (repeatability, the rivet in its nose, the float's return, compliance,
//     cross-talk);
//   - blind.csv's rows entering outcome:rivet_blind (the two arms'
//     registration and thermal drift, the short move from a taught pose);
//   - a finish hole's move from the release to the tip's entry, as with the
//     look (the tacked stage, physics/fault_tack.cc).
// A nut arm without its look sets at the nut where the rail arm holds the
// rail (it holds it while the strap is tightened): along the tube, the rail
// arm's own rows of rail_xy and physics' rail against its hold; vertically,
// the rail seated on the tube where the rail look (L1) saw the tube's top, so
// the rail look's rows; and blind.csv's rows entering outcome:nut_blind (the
// bolt in its clearance hole, the web's hole, registration, thermal drift),
// with nut_repeatability, the nut arm's own row of nut_xy.

#ifndef PHYSICS_FAULT_BLIND_H_
#define PHYSICS_FAULT_BLIND_H_

#include <map>
#include <set>
#include <string>
#include <utility>
#include <vector>

#include "physics/fault_count.h"
#include "physics/fault_table.h"

namespace cell::layout {

using BlindTerms = std::vector<std::pair<std::string, double>>;

// The look kinds --skip-look takes: "rivet", "nut". Parses "rivet",
// "nut", "rivet,nut" (or "both"); false on anything else.
bool ParseSkipLooks(const std::string& text, std::set<std::string>* out);

// Appends blind.csv's rows (the stacks' own) to the tables read from `dir`.
bool AddBlindRows(const std::string& dir, FaultTables* tables, std::string* error);

// The look's own rows of each outcome: dropped from the stack without it.
bool IsLookRow(const std::string& id);

// One rivet hole as the count has it, for the stack without the look.
struct BlindHole {
  double set_mm[2] = {0.0, 0.0};                  // Physics' set-down: across, along (mm).
  const BlindTerms* set[2] = {nullptr, nullptr};  // set_xy's terms: across, along.
  double yaw_rad = 0.0;                           // Physics' set-down yaw.
  double xh_mm = 0.0, yh_mm = 0.0;  // The hole across and along the tube from the module's centre.
  double row_share = 0.0;           // -0.5 or 0.5: the hole's row's share of module_hole_rows.
  const BlindTerms* rows = nullptr;
  const BlindTerms* edge = nullptr;
  double hole_to_slot_mm = 0.0;  // Across: the frame's hole off its rail's slot.
};

// The rivet tip's error without its look, axis 0 across the tube, 1 along.
BlindTerms RivetBlindTerms(const Draws& draws, int bay,
                           const std::map<std::string, std::string>& rinst, const BlindHole& h,
                           int axis);

// The nut socket's error without its look, axis 0 vertical, 1 along the
// tube; `rail_y_terms` the rail's terms along (RailOutcome::y_terms).
BlindTerms NutBlindTerms(const Draws& draws, int bay,
                         const std::map<std::string, std::string>& inst,
                         const BlindTerms& rail_y_terms, int axis);

// The stack of each skipped look as a table: each row's basis, spread and
// standard deviation, the RSS a kind and axis, and the tightest term.
std::string BlindStackText(const FaultTables& tables, const std::set<std::string>& skip);

}  // namespace cell::layout

#endif  // PHYSICS_FAULT_BLIND_H_
