// The tacked stage's plan and figures in the fault count (task 454): what
// physics/fault_tack.cc reads from bay 0's plan and keeps for the record.
// The stage itself is physics/physics_tack.h; TackFaults is in fault_count.h.
#ifndef PHYSICS_FAULT_TACK_H_
#define PHYSICS_FAULT_TACK_H_

#include <string>
#include <vector>

#include "layout/layout.h"
#include "layout/layout_check.h"
#include "layout/layout_model.h"
#include "physics/physics_tack.h"

namespace cell::layout {

// The tacked stage of a module (task 454) as bay 0's plan times it: its
// arm's release (the start of its set's retreat, once the tacks' work has
// ended), the neighbours' set coming down (its approach), and each rivet's
// look (the start of its approach), tip's entry (its work's start) and set
// (its work's end); a rivet set by the release is a tack.
struct TackPlan {
  int module = -1, set_step = 0;
  double release = 0.0, down_t0 = 0.0, down_t1 = 0.0, approach_m = 0.0;
  struct Rivet {
    int hole = -1, step = 0;  // hole 0-3 of the module.
    double look = 0.0, entry = 0.0, set = 0.0;
    bool tack = false;
  };
  std::vector<Rivet> rivets;
};
std::vector<TackPlan> TackPlans(const Layout& layout, const Plan& plan, const CheckReport& report);

// What the count drew at a finish hole before its tacked stage (task 454):
// the joint along the tube (hole row to rail slot, mm) and the rivet's tip
// against its passage (mm, x and y, and its work point's error).
struct TackHoleOutcome {
  double along_mm = 0.0;
  double tip_x = 0.0, tip_y = 0.0, tracking = 0.0;
  bool has_tip = false;
};

// One module's tacked stage in a count, with the draws it was run with.
struct TackFigure {
  int bay = 0, module = -1;
  std::string type;
  double gust = 0.0, mu = 0.0, clamp_n = 0.0, input_side_n = 0.0;
  TackStageResult stage;
};

}  // namespace cell::layout

#endif  // PHYSICS_FAULT_TACK_H_
