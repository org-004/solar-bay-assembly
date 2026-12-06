// Every arm's other steps of bay 0 in physics (run 204): the steps that are
// not a module's take and set nor a rail's take and set (PhysicsRun runs
// those), that is the pin arms' magazine takes, locates, pins and swages, the
// bolt arm's strap bolts and every arm's way back to its wait pose.
//
// The runs. Each arm's segments of those steps are cut into chains: a chain
// runs from a segment that is not a wait with nothing held to the last such
// segment before a wait of at least kChainWait with nothing held, before a
// step of another kind, or before another stage. A wait with nothing held is
// the arm at rest under its brakes (layout/scorecard_torque.h), and through a
// stage transfer every arm waits so; a shorter one is run with the chain. One
// chain is one run in physics, from the plan's state at its start, as
// PhysicsRun runs a take:
//   - the model is the layout of the chain's stage (LayoutOfStage: the tube,
//     the bay built so far and the rover at that stage's place) in the
//     physics state of layout/layout_model.h with the chain's arm as the
//     physics arm: its six position servos of its model file (the KR 210's
//     models/arm.xml, the KR 20's kr20_r1810_2.xml, the KR 10's
//     kr10_r1100_2.xml: the vendor's masses, inertias and torque limits) and
//     its track's servo; the other arms kinematic, written every step;
//   - nothing touches anything: the arm carries no part with geoms. A pin
//     magazine (0.5 kg, ours, layout/layout_check.cc; it has no geoms) is a
//     free body, welded at the tool's working point at the end of the take's
//     work and let go when the plan's arm stops holding it;
//   - hold_s at the chain's first pose, the plan's clock stopped, then the
//     plan's own angles through ArmFollower (its legs on the smooth
//     reference of layout/layout_leg_spline.h since task 228), its track driven as PhysicsRun
//     drives the module arm's;
//   - every tick the joint and track errors and each motor's force over its
//     limit; every sample_s the tool's working point against the plan and
//     the least clearance in physics, the verifier's InstantDistances with
//     the arm at its measured joints (the pairs in a working zone with their
//     relief, as the checker holds them), beside the plan's.
// A step's figures are the widest over its segments in every chain that ran
// some of it.

#ifndef PHYSICS_PHYSICS_ARM_H_
#define PHYSICS_PHYSICS_ARM_H_

#include <map>
#include <string>
#include <utility>
#include <vector>

#include "layout/layout.h"
#include "layout/layout_check.h"
#include "layout/layout_model.h"
#include "layout/layout_player.h"
#include "physics/physics_record.h"
#include "physics/physics_run.h"

namespace cell::layout {

// A wait with nothing held at least this long ends a chain (above).
inline constexpr double kChainWait = 3.0;  // s

// Whether a step of bay 0 is run as a chain: not a module_take, module_set,
// rail_take or rail_set (PhysicsRun's), and of an arm.
bool ChainStepKind(const BayStep& step);

// The plan's seconds of step `number` of arm `arm` (an index into the
// layout's arms) that may count (physics/physics_record.h, "Every arm and
// every stage"), adjacent spans joined.
std::vector<std::pair<double, double>> SpansOfStep(const Plan& plan, const CheckReport& report,
                                                   int arm, int number);

struct ArmChain {
  int arm = -1;                // Index into the layout's arms.
  std::string name;            // The arm's name.
  int stage = 0;               // Index into the layout's stages.
  int first = 0, last = 0;     // Segment indices of the arm, both run.
  double start = 0.0, end = 0.0;  // Plan time.
};

// Bay 0's chains of every arm, in the layout's order of arms and then in
// time. Empty, with *error set, on a fault.
std::vector<ArmChain> BayChains(const Layout& layout, const Plan& plan, const CheckReport& report,
                                std::string* error);

struct ArmChainResult {
  bool ok = false;
  std::string error;
  ArmChain chain;
  std::vector<PhysicsFigures> segments;     // In time order.
  std::map<int, PhysicsFigures> steps;      // By step number: what ran of it.
};

// One chain in physics.
ArmChainResult RunArmChain(const Layout& layout, const Plan& plan, const PhysicsWorld& world,
                           const ModelPaths& paths, const PhysicsOptions& options,
                           const ArmChain& chain);

// The record's arm steps of several chains' results, one per step, the
// figures widened over the chains that ran some of it.
std::vector<PhysicsStep> ArmStepsOf(const Plan& plan, const CheckReport& report,
                                    const Layout& layout, const std::vector<ArmChainResult>& runs);

// The whole bay (run_physics --bay 0, physics/physics_arm_text.cc): the
// takes and rail sets as RunPhysicsTakes runs them, then every chain, their
// records joined as one whose arm_steps are the chains' steps beside the
// rails' takes.
struct PhysicsAllResult {
  PhysicsBayResult bay;               // Its record is the joined one.
  std::vector<ArmChainResult> chains;
};
PhysicsAllResult RunPhysicsAll(const Layout& layout, const Plan& plan, const PhysicsWorld& world,
                               const ModelPaths& paths, const PhysicsOptions& options,
                               const std::vector<int>& takes, const std::vector<int>& rails,
                               const std::vector<ArmChain>& chains, const std::string& command,
                               const std::string& layout_sha256, const std::string& plan_sha256);

// PhysicsBayText, then the arm steps, each arm's worst figures over every
// step run (joint and Cartesian error, least clearance, motors over their
// limits), every step that does not count with why and its plan time, and
// bay 0's seconds that do not count, by kind; the share last.
std::string PhysicsAllText(const PhysicsAllResult& result, const Layout& layout,
                           const Plan& plan, const CheckReport& report);

}  // namespace cell::layout

#endif  // PHYSICS_PHYSICS_ARM_H_
