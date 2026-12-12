// Forward kinematics of one arm alone: mj_kinematics' steps for the bodies
// that move with one arm (its joints and its carriage's track), their
// inertial frames, geoms and sites, as MuJoCo 4.0.0 takes them, through its
// public functions. Given an mjData whose kinematics are current but for
// that arm's joints and track, ArmPlacer::Place leaves every pose in it as
// mj_kinematics would, to the bit, in a fraction of the time. Used by
// PairQuery (layout/layout_scene.h) and by the checker's IK
// (layout/layout_check.cc), which move one arm many times between whole
// kinematics.

#ifndef LAYOUT_LAYOUT_PLACE_H_
#define LAYOUT_LAYOUT_PLACE_H_

#include <vector>

#include <mujoco/mujoco.h>

namespace cell::layout {

// mj_kinematics1's work for one body and mj_local2GlobalQuat's for one frame
// of a body (mj_kinematics2 uses it for inertial frames, geoms and sites);
// PlaceBody only where Placeable says so (hinges and slides, no mocap, no
// joint position with a signed zero). Parents before children.
void PlaceBody(const mjModel& m, mjData* d, int body);
void PlaceFrame(mjData* d, mjtNum* xpos, mjtNum* xquat, mjtNum* xmat, const mjtNum* pos,
                const mjtNum* quat, int body, mjtByte sameframe);
bool Placeable(const mjModel& m, int body);

// The bodies that move with one arm (`moves`, per body of the model, as
// LayoutScene::MovesWith gives it), their geoms and sites.
class ArmPlacer {
 public:
  ArmPlacer() = default;
  ArmPlacer(const mjModel& m, const std::vector<bool>& moves);
  // Whether Place may stand for mj_kinematics on `d`: every body of the arm
  // placeable and sleeping off.
  bool CanPlace(const mjModel& m, const mjData* d) const;
  // The arm's bodies, then their inertial frames, geoms and sites, parents
  // before children. Only after CanPlace, and only on data whose other
  // poses are current.
  void Place(const mjModel& m, mjData* d) const;
  // Place's bodies and inertial frames and the one site, not the geoms or
  // other sites (the IK's steps between whole placements, run 266).
  void PlaceForSite(const mjModel& m, mjData* d, int site) const;

 private:
  void PlaceBodies(const mjModel& m, mjData* d) const;  // And inertial frames.
  std::vector<int> bodies_;                             // Moving with the arm, in order.
  std::vector<int> geoms_;                              // Their geoms.
  std::vector<int> sites_;                              // Their sites.
  bool partial_ = false;                                // Every body placeable.
};

// mj_comPos's work for what mj_jacSite reads of one site (run 258): the
// subtree_com of the site's tree (the bodies under its root) and the cdof of
// the dofs on the site's chain, by MuJoCo 4.0.0's steps in its order, so
// that mj_jacSite then gives the Jacobian mj_comPos would have, to the bit,
// without the inertias (cinert) and the other trees. Other entries of
// subtree_com, cinert and cdof are left as they were. Falls back to the whole
// mj_comPos where the site's chain has a ball or free joint, the site is on
// the world body, or sleeping is on.
class SiteCom {
 public:
  SiteCom(const mjModel& m, int site);
  void Update(const mjModel& m, mjData* d) const;
  void Whole() { whole_ = true; }  // The whole mj_comPos from now on.

 private:
  bool whole_ = false;
  int root_ = 0;
  std::vector<int> bodies_;  // The root's tree, descending.
  std::vector<int> joints_;  // The chain's joints (hinges and slides).
};

}  // namespace cell::layout

#endif  // LAYOUT_LAYOUT_PLACE_H_
