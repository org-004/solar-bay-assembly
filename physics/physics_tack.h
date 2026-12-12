// The tacked stage of a module in physics (task 454): from the moment its
// module arm lets it go until its last rivet is set, the module is held only
// by its tack rivets, its own weight and friction on its rails.
//
// The model (one MuJoCo model a module, built here; the module's own frame:
// x along its rails, across the tube; y along the tube; z up; the origin at
// the module's designed centre at the rails' top):
//   - the module, a free rigid body of 32.4 kg, standing on four clips, one
//     at each hole (the clip's lower leg props the frame off the rail
//     elsewhere, run 287), each a pad in contact with its rail at the
//     friction of the cheaper slip path (task 443 R2: the clip on the
//     galvanised rail top, mu_ss_galv, or the flange in its stainless clip,
//     mu_al_ss: the lower of the two);
//   - its two rails, each a body that slides up and down only, seated on the
//     tube by its strap's preload (strap_preload): a rail lifts only while
//     an upward force on it exceeds that preload, against the strap's
//     stiffness;
//   - each set rivet (the tacks from the start, a finish rivet from its set)
//     a joint: its body, a cylinder of the rail's, stands in a slot of the
//     module's that leaves it tack_room_along along the tube and
//     tack_room_across across (task 443 R2: the slip before the body bears),
//     and its bulb, a disk of the rail's, sits on the clip: the bulb's
//     contact force is the rivet's pull. A retained clamp (tack_clamp, 0 by
//     default: no maker publishes it) adds friction mu x 2 x clamp at the
//     rivet (443 R2's slip path), as an elastic-plastic friction force;
//   - each finish rivet's capture: from its tip's entry (the end of its
//     approach) to its mandrel's break (the end of its work), the float's
//     side force and the tip's upward force on the flange at its hole;
//   - each mandrel's break, on this module's rails (its own finish rivets and
//     the neighbours' on the rail it shares): an impulse up into the rail at
//     the rivet, a triangle of the break's duration;
//   - the neighbour modules on the two rails (the modules before and after),
//     each a body moved as the plan moves it (down its set's approach, then
//     seated at its own set-down), whose frame touches this module's frame
//     only when their gap closes;
//   - the wind of the module's take (task 419's gust, held steady), as
//     physics/physics_wind.cc puts it on a module.
// The module starts at rest at its set-down from its take's run in physics
// (physics/physics_run.h) at the plan time its arm lets it go.
//
// The figures, sampled every millisecond: each finish hole's lift (its clip
// off its rail, rigid, plus the twist the module's corners would take where
// the rigid body's support asks a pull of an untacked corner: the bilinear
// reactions over the module's twist stiffness, task 443 R3; the support
// averaged over pull_window_s) while its rivet
// is in its hole; its movement in the rails' plane from the rivet's look (the
// start of its approach) to its tip's entry, and from the entry to the
// break; each set rivet's pull (averaged over pull_window_s) and its bearing
// force; the module's slip.
//
// The same input gives the same result, byte for byte: one thread, fixed steps.

#ifndef PHYSICS_PHYSICS_TACK_H_
#define PHYSICS_PHYSICS_TACK_H_

#include <array>
#include <string>
#include <vector>

#include "physics/physics_run.h"

namespace cell::layout {

struct TackStageInput {
  // The module's holes in its own frame (m): x, y. Holes 0, 1 on the rail
  // at -y, 2, 3 at +y.
  std::array<std::array<double, 2>, 4> holes{};
  double rail_y = 0.572;      // Each rail's centre line from the module's centre (m).
  double module_mass = 32.4;  // kg
  double module_length = 2.382, module_width = 1.134, module_gap = 0.010;  // m
  double rail_mass = 5.191;                                                // kg, with its strap
  double rail_length = 0.85;                                               // m
  // The holes whose rivets are set when the arm lets go (the tacks).
  std::array<bool, 4> tack{};
  // Plan times (s). The stage runs from release to end.
  double release = 0.0, end = 0.0;
  struct Finish {
    int hole = -1;
    double look = 0.0;      // Its approach's start: the rivet arm's look.
    double entry = 0.0;     // Its approach's end: the tip in the hole.
    double set = 0.0;       // Its work's end: the mandrel breaks.
    double side_n = 0.0;    // The float's side force on the flange.
    double side_dir = 0.0;  // Its direction in the rails' plane (rad from +x).
    double up_n = 0.0;      // The tip's upward force on the flange.
  };
  std::vector<Finish> finishes;
  struct Break {
    int side = 0;    // The rail: 0 at -y, 1 at +y.
    int hole = -1;   // This module's hole, or -1: a neighbour's rivet.
    double t = 0.0;  // Plan time.
    double impulse_ns = 0.0;
    double duration_s = 0.001;
  };
  std::vector<Break> breaks;  // On this module's rails, ours and the neighbours'.
  struct Neighbour {
    int side = 0;                                           // 0 at -y, 1 at +y.
    double down_t0 = 0.0, down_t1 = 0.0;                    // Its set's approach (plan time).
    double approach_m = 0.0;                                // How high its approach starts.
    double along_mm = 0.0, across_mm = 0.0, yaw_deg = 0.0;  // Its set-down.
  };
  std::vector<Neighbour> neighbours;
  // This module's set-down (physics), from its designed place.
  double along_mm = 0.0, across_mm = 0.0, yaw_deg = 0.0;
  // Friction of each rail's clips (the cheaper slip path), side 0 and 1.
  std::array<double, 2> mu{0.25, 0.25};
  double mu_tip = 0.26;  // The tip on the flange (for the record).
  double clamp_n = 0.0;  // Retained clamp a set rivet.
  double room_along_mm = 3.65, room_across_mm = 1.45;
  double rivet_radius_mm = 3.30;
  double strap_preload_n = 11000.0;
  double strap_stiffness_n_per_mm = 80000.0;
  double twist_n_per_mm = 5.5;  // A corner's lift stiffness by the module's twist.
  PhysicsOptions wind;          // wind_* only.
  double timestep = 1e-4;
  double sample_s = 0.001;
  // A set rivet's pull is held against its pull-out averaged over this (ours,
  // as task 419 averages the cups' loads: the flange and the clip, rigid in
  // this model, spread a break's kick of a millisecond).
  double pull_window_s = 0.02;
  bool trace = false;
};

struct TackHoleFigures {
  int hole = -1;
  bool tack = false;
  double set_t = 0.0;  // Plan time its rivet was set (tacks: release).
  // A finish hole while its rivet is in it (entry to break): the most lift.
  double lift_mm = 0.0, lift_rigid_mm = 0.0, lift_twist_mm = 0.0, lift_t = 0.0;
  // Its movement in the rails' plane (mm): look to entry, as a vector, and
  // the most from the entry to the break.
  double entry_dx_mm = 0.0, entry_dy_mm = 0.0;
  double after_mm = 0.0;
  // From the release to the tip's entry, as a vector (mm).
  double moved_dx_mm = 0.0, moved_dy_mm = 0.0;
  // From the set on: the rivet's most pull and bearing force (N).
  double pull_n = 0.0, pull_t = 0.0, bearing_n = 0.0;
  // The loads it saw.
  double side_n = 0.0, up_n = 0.0, impulse_ns = 0.0;
};

struct TackStageResult {
  bool ok = false;
  std::string error;
  double release = 0.0, end = 0.0;
  std::vector<TackHoleFigures> holes;  // 0-3.
  double slip_mm = 0.0;                // The module's centre in the plane, most.
  double yaw_deg = 0.0;                // Its most turn.
  double rail_lift_mm = 0.0;           // Either rail off its seat, most.
  double neighbour_n = 0.0;            // Most contact force from a neighbour.
  double wind_n = 0.0;                 // The wind's force on the module.
};

TackStageResult RunTackStage(const TackStageInput& in);

// The input as one line of JSON and back (task 454's replay,
// physics/tack_stage_replay.cc: SBA_TACK_DUMP on count_faults writes them).
// With `trace`, RunTackStage prints each millisecond to stderr.
std::string TackInputToJson(const TackStageInput& in);
bool TackInputFromJson(const std::string& line, TackStageInput* in, std::string* error);

}  // namespace cell::layout

#endif  // PHYSICS_PHYSICS_TACK_H_
