// Poses of a run in physics against the plan: a site's pose as the physics
// has it, how far one pose is from another (a module counted either way
// round), moving a part's geoms to where the physics holds it so that they
// are measured as the verifier measures, and taking a rail's mass off the
// arm's copy of it. The run (PhysicsRun) uses these at every take, carry and
// set; nothing here steps the physics or reads a body's pose out of the
// simulation, which the run itself does.

#ifndef SRC_PHYSICS_FRAMES_H_
#define SRC_PHYSICS_FRAMES_H_

#include <string>
#include <utility>
#include <vector>

#include <Eigen/Core>
#include <Eigen/Geometry>

#include "src/mj_handles.h"

namespace cell::layout {

// A rigid pose in the world.
struct Frame {
  Eigen::Vector3d p = Eigen::Vector3d::Zero();
  Eigen::Matrix3d r = Eigen::Matrix3d::Identity();
};

// The world pose of a site in the data (after kinematics).
Frame SiteFrame(const mjData& d, int site);

// The distance and the angle between two frames, in mm and degrees.
std::pair<double, double> FrameError(const Frame& a, const Frame& b);

// The same for a module, whose shape and holes are the same turned half
// round about its normal (src/bay_model.cc: every geom of side a has its
// twin on side b, and the four holes lie symmetric about the centre): a
// module held or set that way round is where the plan has it. The smaller
// of the two errors.
std::pair<double, double> ModuleError(const Frame& a, const Frame& b);

// Moves every geom of `geoms` by the motion that takes body frame `from`
// to `to`, in the data's world poses (after kinematics).
void MoveGeoms(mjData* d, const std::vector<int>& geoms, const Frame& from,
               const Frame& to);

// A rail set's model holds the rail twice: as the arm's held rail, fixed
// to the tool for the checker's figures, and as the free carried_rail. The
// held one is given no mass, so that the arm carries one rail's.
void ZeroHeldRail(mjModel* m, mjData* d, const std::string& body);

// Welds free body `weld`'s body1 to the world at `at`, its anchor at the
// body's origin, by writing the weld's eq_data as src/suction.cc writes a
// weld's (body2 the world), and switches it on. The body is not moved.
void WeldToWorld(mjModel* m, mjData* d, int weld, const Frame& at);

}  // namespace cell::layout

#endif  // SRC_PHYSICS_FRAMES_H_
