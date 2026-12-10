// A layout's shade canopy against a plan (task 430): the least distance over
// the plan from every arm (its links, carriage, the tool on its flange and the
// part it holds) to the canopy's deployed boxes (layout/layout_parts.h,
// Canopy), and the highest point any arm reaches, with the roof's underside
// it must stay under. The verifier (VerifyPlan) holds every pair to
// margins.clearance_m, the canopy's among them; this is the canopy's figure on
// its own, for the canopy's test and for canopy_margins.
#ifndef LAYOUT_LAYOUT_CANOPY_H_
#define LAYOUT_LAYOUT_CANOPY_H_

#include <string>

#include "layout/layout.h"
#include "layout/layout_player.h"
#include "layout/layout_scene.h"

namespace cell::layout {

struct CanopyMargins {
  bool has_canopy = false;
  // The least distance from an arm to a canopy box, and the pair.
  double least_m = kSceneFar;
  std::string least_pair;
  double least_t = 0.0;
  // The roof's underside: the lowest bottom face of a deployed box named
  // "roof", or the canopy's ceiling_m if that is lower.
  double roof_underside_m = 0.0;
  // The highest point of any arm's geoms, anywhere (the ceiling holds over
  // the whole cell): ceiling_m less the least distance to the ceiling's box
  // within 2 m; and which geom.
  double highest_m = -1.0;
  std::string highest_geom;
  double highest_t = 0.0;
  int instants = 0;
};

// Plays the plan at every multiple of sample_s (and its end) and measures.
CanopyMargins CanopyMarginsOf(const LayoutScene& scene, const PlanPlayer& player,
                              double sample_s);

// "" when every arm keeps margins.clearance_m to the canopy and its highest
// point under the roof is at most the roof's underside less clearance_m; else
// what fails. tolerance_m allows for rounding.
std::string CanopyFault(const Layout& layout, const CanopyMargins& m, double tolerance_m = 1e-6);

}  // namespace cell::layout

#endif  // LAYOUT_LAYOUT_CANOPY_H_
