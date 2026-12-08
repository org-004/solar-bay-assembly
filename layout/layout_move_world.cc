// MoveWorld (layout/layout_plan.h): one arm's move against the bay and the
// other arms at their wait poses. Moved out of layout_plan.cc (run 303).

#include "layout/layout_plan.h"

namespace cell::layout {

namespace {

ArmPose ToPose(const Config& c) {
  ArmPose p;
  for (int j = 0; j < 6; ++j) p.q[j] = c[j];
  p.track = c[6];
  return p;
}

PairQuery MoveQuery(const LayoutScene& scene, int arm, const std::string& tool,
                    const std::string& held, const Built& built) {
  // The other arms where the data has them (at their wait poses, with
  // their first tools), so that no move passes through an arm that stands
  // at its wait pose.
  ObstacleOptions options;
  options.other_arms = true;
  return PairQuery(scene, arm, scene.Moving(arm, tool, held),
                   scene.Obstacles(arm, tool, built, DesignPairs{}, options));
}

}  // namespace

MoveWorld::MoveWorld(const LayoutScene& scene, int arm, const std::string& tool,
                     const std::string& held, const Built& built,
                     double clearance_m)
    : scene_(scene),
      arm_(arm),
      clearance_m_(clearance_m),
      query_(MoveQuery(scene, arm, tool, held, built)) {}

Nearest MoveWorld::Least(mjData* d, const Config& c, double far) const {
  scene_.SetPose(d, arm_, ToPose(c));
  query_.Place(d);
  return query_.Least(d, far);
}

bool MoveWorld::Free(mjData* d, const Config& c) const {
  scene_.SetPose(d, arm_, ToPose(c));
  query_.Place(d);
  return !query_.Closer(d, clearance_m_);
}

}  // namespace cell::layout
