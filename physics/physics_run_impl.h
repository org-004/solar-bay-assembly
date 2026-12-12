// The inside of PhysicsRun (physics/physics_run.h): its state and the
// helpers physics/physics_run.cc and physics/physics_pair.cc share. Moved out
// of physics_run.cc by run 369, when the run of a pair gripper's two modules
// (physics/physics_pair.cc) needed the same state and physics_run.cc stood at
// its 1,000 lines. Private to the physics_run library.

#ifndef PHYSICS_PHYSICS_RUN_IMPL_H_
#define PHYSICS_PHYSICS_RUN_IMPL_H_

#include <algorithm>
#include <deque>
#include <map>
#include <memory>
#include <numbers>
#include <optional>
#include <set>
#include <string>
#include <utility>
#include <vector>

#include <Eigen/Core>
#include <mujoco/mujoco.h>

#include "arm/arm.h"
#include "arm/arm_follower.h"
#include "arm/suction.h"
#include "core/mj_handles.h"
#include "layout/layout.h"
#include "layout/layout_check.h"
#include "layout/layout_leg_spline.h"
#include "layout/layout_model.h"
#include "layout/layout_player.h"
#include "layout/layout_scene.h"
#include "physics/grip_limit.h"
#include "physics/physics_frames.h"
#include "physics/physics_record.h"
#include "physics/physics_run.h"

namespace cell::layout {
namespace run_internal {

inline constexpr double kRadToDeg = 180.0 / std::numbers::pi;
inline constexpr double kTouchM =
    1e-6;  // A pair near by design closer than this is into each other.

std::string Fmt(const char* format, ...);
Frame BodyFrame(const mjData& d, int body);
// Puts free body `body` at body `at`'s pose and welds it to `tool` there,
// with the anchor at site `tip`, as arm/suction.cc binds its weld.
void PlaceAndWeld(mjModel* m, mjData* d, int body, int at, int tool, int tip, int weld);
// The weld of PlaceAndWeld, `body` held to `tool` where it is now.
void WeldWhereItIs(mjModel* m, mjData* d, int body, int tool, int tip, int weld);
inline double Clamp(double v, double lo, double hi) { return std::max(lo, std::min(hi, v)); }
// Widens `into` by f: the larger errors and torques, the smaller clearance.
void Widen(PhysicsFigures* into, const PhysicsFigures& f);

}  // namespace run_internal

// A pair gripper's run (run 369, physics/physics_pair.cc; layout/layout_pair.h):
// frame 1's module is "carried_module", frame 2's "pair_module" (layout/
// layout_model.h, pair_take), each gripped at its frame's centre on the
// tool's face and held by its own weld; frame 2's weld closes by the tool's
// open_m after its take's retreat; both are let go together at the end of the
// second set's hold.
struct PairRun {
  const Tool* tool = nullptr;     // The arm's pair tool; nullptr: no pair.
  bool both = false;              // The run carries both modules of a stop.
  const BayStep* take = nullptr;  // Frame 2's take.
  const BayStep* set = nullptr;   // The pair's second set (the hold).
  int module = -1;                // Frame 2's module.
  double grip_t = 0.0;            // End of frame 2's take work.
  double close_t = 0.0;           // End of frame 2's take retreat: the frame closes.
  bool gripped = false;
  int tool_body = -1;                                  // The physics arm's tool mount.
  int frame1_weld = -1;                                // "suction": frame 1's.
  int body = -1;                                       // "pair_module".
  int hold_weld = -1, grip_weld = -1;                  // "pair_hold", "pair_suction".
  Eigen::Vector3d open_pos = Eigen::Vector3d::Zero();  // Frame 2's weld, as gripped.
  double grip_offset_mm = 0.0;                         // Frame 2's centre to its glass at the grip.
  // In the checker's model: frame 2's held module, closed and spread, and
  // its body and geoms on the bay.
  int scene_closed_body = -1, scene_open_body = -1;
  int scene_set_body = -1;
  std::vector<int> scene_set_geoms;
};

// The seconds frame 2 takes to close by open_m (ours, an assumption: a
// pneumatic slide's stroke of 40 mm), on a smooth profile from the plan's
// instant of closing (HeldAfter, layout/layout_pair.h).
inline constexpr double kPairCloseS = 0.4;

using run_internal::BodyFrame;
using run_internal::Clamp;
using run_internal::Fmt;
using run_internal::kRadToDeg;
using run_internal::kTouchM;
using run_internal::PlaceAndWeld;
using run_internal::Widen;

struct PhysicsRun::Impl {
  const Layout* layout = nullptr;
  const Plan* plan = nullptr;
  // The layout of the steps' stage (run 204): the tube, the bay built so far
  // and the rover at that stage's place, which the physics model is built
  // from; and that place's offset from the first stage's, where the
  // checker's scene (the first stage's) has them.
  Layout stage_layout;
  Eigen::Vector3d stage_offset = Eigen::Vector3d::Zero();
  PhysicsOptions options;
  PhysicsResult result;

  // The checker's world: its report, scene, player and a data to measure in.
  const CheckReport* report_ = nullptr;  // The world's (shared).
  const LayoutScene* scene = nullptr;
  std::unique_ptr<PlanPlayer> player;
  DataPtr measure;
  // GripFrictionNeeded for the run's cups (physics/grip_limit.h, task 473).
  std::unique_ptr<GripLimit> grip_limit;
  // InstantDistances' answers, its lists kept from sample to sample (task 473).
  std::unique_ptr<InstantMeasurer> distances;
  int arm = -1;      // Index of the module arm.
  std::string tool;  // On its flange through the two steps.

  // The physics world.
  ModelPtr model;
  DataPtr data;
  LayoutHandles handles;  // Of the physics model.
  std::optional<Arm> follower_arm;
  std::unique_ptr<ArmFollower> follower;
  std::optional<Suction> suction;
  int track_motor = -1;
  double track_lag = 0.0;
  int module_body = -1;  // The free module, in the physics model.
  // A rail set (options.rail >= 0): the free rail, its weld, and the part
  // the arm carries ("module" or "rail") and the body that is it.
  bool rail_mode = false;
  int rail_body = -1;
  int rail_weld = -1;
  int held_rail_body = -1, tool_body = -1;  // The weld's ends at the rail's grip.
  std::string part = "module";
  int carried_body = -1;
  int pallet_weld = -1;
  int work_site = -1;  // The tool's working point, in the physics model.

  // In the checker's model.
  int scene_held_body = -1;          // The held module's body.
  int scene_set_body = -1;           // The module's (or rail's) body in the bay.
  std::vector<int> scene_set_geoms;  // Its geoms.
  int scene_work_site = -1;

  // Plan time.
  double start = 0.0, end = 0.0, grip_t = 0.0, release_t = 0.0;
  bool following = false, gripped = false, released = false;
  bool ended = false, failed = false;
  long tick = 0;
  long sample_every = 1;
  long settle_ticks = 0, hold_ticks = 0, run_ticks = 0;

  // Figures by segment index of the module arm.
  std::map<int, PhysicsFigures> by_segment;
  std::vector<double> torque_limit;  // Six joints, then the track.
  Eigen::VectorXd acceleration, torque;

  double PlanAt(long k) const {
    const double tau = static_cast<double>(k) * options.timestep;
    const double hold = static_cast<double>(hold_ticks) * options.timestep;
    return Clamp(start + (tau - hold), start, end);
  }

  // The plan's configuration of the module arm at plan time t, clamped to
  // the two steps, its legs on the smooth reference (task 228,
  // layout/layout_leg_spline.h).
  std::unique_ptr<SmoothReference> reference;
  Config ConfigOf(double t) const { return reference->At(Clamp(t, start, end)); }

  // Angles, speeds and accelerations of the seven axes at plan time t.
  void Sample(double t, Eigen::VectorXd* q, Eigen::VectorXd* v, Eigen::VectorXd* a) const {
    const Config c0 = ConfigOf(t - kDifference);
    const Config c1 = ConfigOf(t);
    const Config c2 = ConfigOf(t + kDifference);
    q->resize(7);
    v->resize(7);
    a->resize(7);
    for (int j = 0; j < 7; ++j) {
      (*q)[j] = c1[j];
      (*v)[j] = (c2[j] - c0[j]) / (2.0 * kDifference);
      (*a)[j] = (c2[j] - 2.0 * c1[j] + c0[j]) / (kDifference * kDifference);
    }
  }

  // Turns the module on its pallet and the arm's base by the options'
  // disturbance (physics/physics_run.h); "" or why not.
  std::string Disturb();
  // With options.rail_round or rail_along_m (task 428): the rail just welded
  // to the gripper turned in its grip so that at the release it is turned
  // about the tube's axis and shifted along it by them (the station's hold
  // against its hole, physics/rail_hold.h); the arm keeps the plan's angles.
  void TurnHeldRail();
  bool rail_turned = false;  // By TurnHeldRail: the turn, as a move of
  Frame turn_from, turn_to;  // turn_from to turn_to (MoveGeoms).
  void Fail(const std::string& why) {
    if (!failed) result.error = why;
    failed = true;
    ended = true;
  }

  // Every other arm where the plan has it at plan time t, at rest.
  void PoseOthers(double t) {
    for (int i = 0; i < static_cast<int>(handles.arms.size()); ++i) {
      if (i == arm) continue;
      const ArmHandle& h = handles.arms[i];
      const ArmAt other = player->ArmAtTime(t, i);  // At(t).arms[i] (task 473).
      for (int j = 0; j < 6; ++j) {
        data->qpos[h.qpos[j]] = other.config[j];
        data->qvel[h.dof[j]] = 0.0;
      }
      if (h.track_qpos >= 0) {
        data->qpos[h.track_qpos] = other.config[6];
        data->qvel[h.track_dof] = 0.0;
      }
    }
  }

  // The track's command at plan time t, with the arm's planned
  // accelerations in the feedforward.
  void DriveTrack(double t, bool moving) {
    if (track_motor < 0) return;  // A fixed base (a line's arm, run 291).
    const ArmHandle& h = handles.arms[arm];
    Eigen::VectorXd q, v, a;
    Sample(t, &q, &v, &a);
    if (!moving) {
      v.setZero();
      a.setZero();
    }
    acceleration.setZero(model->nv);
    torque.setZero(model->nv);
    for (int j = 0; j < 6; ++j) acceleration[h.dof[j]] = a[j];
    acceleration[h.track_dof] = a[6];
    mj_mulM(model.get(), data.get(), torque.data(), acceleration.data());
    const double kp = model->actuator_gainprm[mjNGAIN * track_motor];
    data->ctrl[track_motor] =
        q[6] + track_lag * v[6] + (torque[h.track_dof] + data->qfrc_bias[h.track_dof]) / kp;
    follower->SetCarrier({{h.track_dof, a[6]}});
  }

  // The checker's figures at plan time t: in physics, then in the plan.
  void Measure(double t, PhysicsFigures* f) {
    WorldAt w = player->At(t);
    const std::string name = layout->arms[arm].name;
    // A pair in a working zone (C16, layout/layout_parts.h) counts with its
    // relief, as the checker holds it: the figure is held against
    // clearance_m. Without work_clearance_m there is none.
    const double relief = ZoneRelief(layout->margins);
    auto least = [&](const std::vector<Closest>& all, std::string* pair) {
      double best = kSceneFar;
      for (const Closest& c : all) {
        if (c.arm != name && c.other_arm != name) continue;
        // A pair near by design touching within kTouchM is touching, not into each
        // other: a released rail settling on its tube meets the open jaws by < 0.5 um (291, 303).
        if (c.by_design && c.distance > -std::max(kTouchM, options.touch_m)) continue;
        const double d = c.zone ? c.distance + relief : c.distance;
        if (d < best) {
          best = d;
          if (pair != nullptr) {
            *pair = c.a + " to " + c.b +
                    (c.by_design ? " (near by design, but into each other)" : "") +
                    (c.zone ? " (in a working zone, with its relief)" : "");
          }
        }
      }
      return best;
    };
    // The plan's world; its kinematics stay in `measure` for the frames.
    if (!distances) distances = std::make_unique<InstantMeasurer>(*scene, *player, true);
    const std::vector<Closest> planned = distances->Measure(w, measure.get());
    f->plan_clearance_m = least(planned, nullptr);
    // After a rail set's release the plan's held rail is the magazine's
    // next one, and the carried rail is on the tube.
    const bool held = w.arms[arm].held == part && (!rail_mode || t < release_t);
    Frame planned_frame, physics_frame;
    if (held) {
      planned_frame = BodyFrame(*measure, scene_held_body);
      physics_frame = BodyFrame(*data, carried_body);
    } else {
      planned_frame = SiteFrame(*measure, scene_work_site);
      physics_frame = SiteFrame(*data, work_site);
    }
    const bool pair_held = PairHeld(w);
    const auto [mm, deg] = pair_held            ? PairFrameError(w)
                           : held && !rail_mode ? ModuleError(planned_frame, physics_frame)
                                                : FrameError(planned_frame, physics_frame);
    f->frame_error_mm = mm;
    f->frame_error_deg = deg;
    f->frame_is_module = held || pair_held;
    // The physics world: the arm at its measured joints and track, the
    // module where the physics has it.
    const ArmHandle& h = handles.arms[arm];
    for (int j = 0; j < 6; ++j) w.arms[arm].config[j] = data->qpos[h.qpos[j]];
    if (h.track_qpos >= 0) w.arms[arm].config[6] = data->qpos[h.track_qpos];
    const Frame module = BodyFrame(*data, carried_body);
    const Built built = player->BuiltAt(w);
    const std::vector<int>& on = rail_mode ? built.rails : built.modules;
    const bool set =
        std::find(on.begin(), on.end(), rail_mode ? result.rail : result.module) != on.end();
    const LayoutHandles& H = scene->handles();
    // The bay's geoms are then moved by the stage's offset
    // (InstantDistances), so a set part goes where physics has it less that.
    Frame module_in_scene = module;
    module_in_scene.p -= w.stage_offset;
    auto adjust = [&](mjData* d) {
      if (held) {
        MoveGeoms(d, H.arms[arm].held_geoms.at(part), BodyFrame(*d, scene_held_body), module);
        // A rail the station turned against its hole (task 428), held while
        // the plan has it on the tube already (rails_held): the bay's rail
        // goes where the held one is, as it does once let go.
        if (set && rail_turned)
          MoveGeoms(d, scene_set_geoms, BodyFrame(*d, scene_set_body), module_in_scene);
      } else if (set) {
        MoveGeoms(d, scene_set_geoms, BodyFrame(*d, scene_set_body), module_in_scene);
      }
      // The tool turned with its rail from the grip, as the wrist would turn
      // it (the arm's change of posture is left out: TurnHeldRail).
      if (rail_turned && t >= grip_t)
        MoveGeoms(d, H.arms[arm].tool_geoms.at(tool), turn_from, turn_to);
      PairAdjust(w, d);
    };
    std::string pair;
    const std::vector<Closest> physics = distances->Measure(w, measure.get(), adjust);
    f->clearance_m = least(physics, &pair);
    f->clearance_pair = pair;
    SeatFigures(physics, name, relief, std::max(kTouchM, options.touch_m), f);  // Task 476.
    f->clearance_t = t;
  }

  PhysicsFigures& SegmentAt(double t) {
    const int index = player->ArmAtTime(t, arm).segment;
    auto it = by_segment.find(index);
    if (it == by_segment.end()) {
      PhysicsFigures f;
      const Segment& s = plan->arms[arm].segments[index];
      f.step = s.step;
      f.kind = s.kind;
      f.t0 = s.t0;
      f.t1 = s.t1;
      it = by_segment.emplace(index, f).first;
    }
    return it->second;
  }

  bool StepOnce();
  PhysicsStep RecordStep(const PhysicsFigures& f) const;
  PhysicsResult FinishRail();

  // A pair gripper (physics/physics_pair.cc). `take` and `set` are the run's
  // module take and the set after it; with a pair, frame 2's take and the
  // pair's second set are found, and *last is the set the run ends with.
  // An error text, or "".
  PairRun pair;
  std::string PlanPair(const Layout& layout, const BayStep& take, const BayStep& set,
                       const BayStep** last);
  // After the model is loaded: the second free module, its welds and its
  // rails' contacts (into *rails). An error text, or "".
  std::string ModelPair(mjModel* m, std::set<int>* rails);
  // The grips at a frame's centre, the frame's close, every tick before the
  // step; false on a failed grip (Fail called).
  bool TickPair(double t);
  // The share of frame 2's close made at plan time t, 0 to 1.
  double PairClosed(double t) const;
  // The release of both frames.
  void ReleasePair();
  // The plan's held part of a pair and the physics: the frame error over
  // both modules, and the checker's geoms moved where physics has them.
  bool PairHeld(const WorldAt& w) const;
  std::pair<double, double> PairFrameError(const WorldAt& w) const;
  void PairAdjust(const WorldAt& w, mjData* d) const;
  // The set-down of a module against its designed place.
  SetDown SetDownOf(int scene_set, int physics_body) const;
  // With SBA_BASE_WRENCH set to a file, a KR 210's wrench on its base at
  // plan time t, appended in run 349's line format (B and W lines of
  // docs/rover-cell-rivet-crosstalk/base_wrench.cc), from physics: the
  // state now, constraint forces (the welded modules) included.
  void AppendBaseWrench(double t);
  bool wrench_base_printed = false;
  // With SBA_HELD_LOADS set to a file, the held module's motion and the
  // grip's loads (task 442, physics/physics_held.cc): every tick while a
  // module hangs in the suction weld, a line at every sample. Reads the
  // state only: the run is the same with or without the file.
  void HeldLoads(bool sample);
  struct HeldPeak {
    double shear = 0.0, pull = -1e300, press = 1e300, peel = 0.0, twist = 0.0, accel = 0.0;
  } held_peak;
  // The figures, the set-downs and the record of a pair's two modules.
  PhysicsResult FinishPair();
  // Wind and the grip (task 419, physics/physics_wind.cc): the wind's force
  // on the run's modules, put in xfrc_applied before each step; the load on
  // each held module's cups after it ([0] the run's module, frame 1's; [1] a
  // pair's second).
  struct GripLoad {
    int body = -1, weld = -1;
    long window = 1;
    long ticks = 0;  // Ticks held in free air (task 471: the limit every 4th).
    std::deque<Eigen::Matrix<double, 6, 1>> recent;
    Eigen::Matrix<double, 6, 1> sum = Eigen::Matrix<double, 6, 1>::Zero();
    PhysicsTake::Grip figures;
  };
  std::vector<GripLoad> grips;
  void ApplyWind();
  void MeasureGrips(double t);
  PhysicsTake::Grip GripOf(int which) const {
    return which < static_cast<int>(grips.size()) ? grips[which].figures : PhysicsTake::Grip{};
  }
};

}  // namespace cell::layout

#endif  // PHYSICS_PHYSICS_RUN_IMPL_H_
