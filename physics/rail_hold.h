// The rail station's hold on a rail as its strap is tightened (task 428),
// against the error of its tube's locating hole.
//
// A hole off the tube's top line by an arc c (round the tube, + towards the
// rail's +x) turns a rail whose tab sits in it by c / R about the tube's
// axis, and the rail's top, where the module's pins are, moves across by
// 2 c (R the tube's radius, 62 mm; the top 124 mm above the axis; task 424,
// docs/rover-cell-tube-holes/). Two ways to hold the rail:
//   kFollow  the rail follows its hole: its tab set at the hole's centre as
//            the rail look sees it (424's P1; the station before task 428);
//   kLevel   the rail look senses the rail's roll and the hole, and the arm
//            holds the rail level and at its nominal place while the strap
//            is tightened, as long as its tab stays inside the hole's play
//            less `keep` (what the rail look's own error may still take);
//            a hole beyond that turns (moves) the rail by the excess only
//            (424's P2).
// The play of a tab w wide and 2.5 thick (task 510) in the round hole of 14 is
// sqrt(7^2 - 1.25^2) - w / 2 across the tube and sqrt(7^2 - (w / 2)^2) - 1.25
// along it: 0.887 / 2.356 mm for the 12 mm tab, 1.887 / 3.649 for 10 mm.

#ifndef PHYSICS_RAIL_HOLD_H_
#define PHYSICS_RAIL_HOLD_H_

#include <string>

#include "bay/bay_hardware.h"

namespace cell::layout {

enum class RailHoldPolicy { kFollow, kLevel };

// "follow" or "level"; false for anything else.
bool ParseRailHold(const std::string& text, RailHoldPolicy* policy);
std::string RailHoldName(RailHoldPolicy policy);

struct RailHoldRule {
  RailHoldPolicy policy = RailHoldPolicy::kLevel;
  // The tab's width across the tube: the rail's (10 mm since task 489, which
  // kept 12 mm as `count_faults --tab 12`).
  double tab_mm = bay::kTabWidth * 1e3;
  double keep_mm = 0.34;         // Of the play kept for the rail look's own error.
  double PlayAcrossMm() const;   // The tab's play in its hole, across the tube.
  double PlayAlongMm() const;    // And along it.
  double PlayRoundDeg() const;   // Across, as a turn round the tube.
};

// Where the station releases a rail, against its designed place: its turn
// about the tube's axis (rad, + carries its top towards +x) and its shift
// along the tube (mm).
struct RailHold {
  double round_rad = 0.0;
  double along_mm = 0.0;
};

// The hold of a rail whose hole is off by `hole_round_mm` (arc at the tube's
// top) and `hole_along_mm`.
RailHold HoldRail(const RailHoldRule& rule, double hole_round_mm, double hole_along_mm);

// Whether a rail released turned by `round_deg` about the tube's axis keeps
// the rule's hold for its hole within `tolerance_deg`; *why says by how much
// when it does not.
bool ReleasedAsHeld(const RailHoldRule& rule, double hole_round_mm, double round_deg,
                    double tolerance_deg, std::string* why);

// How far a released rail may settle from its hold in roll and still be
// held to the rule: a tenth of 427's 0.5 deg (task 428: held by its strap,
// line P's rails come to rest within 0.001 deg of their hold in physics).
inline constexpr double kRailHoldToleranceDeg = 0.05;

}  // namespace cell::layout

#endif  // PHYSICS_RAIL_HOLD_H_
