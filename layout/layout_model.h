// A layout as a MuJoCo model.
//
// BuildLayoutXml writes the model of a layout in a given state: the
// layout's base (body "two_flat_racks_frame", both 20 ft
// racks of bay/flat_rack.h drawn into the model itself, rack "b" at its place
// moved by two_flat_racks.b_shift, with no part file), the bay as far as it is built (bay/bay_model.h, placed where
// the layout's "tube" says), the holder's boxes, every arm from its public
// description with its track, its tools and what it holds as simple shapes
// (a rail an arm holds has its strap hanging open, the rails
// on the tube have theirs closed), every pallet place with the modules still on it, the
// stocks, the other items and the ports' sites. LoadLayoutModel compiles it. The viewer
// (//layout:viewer_layout), the test of the model and the layout checker all use
// this one builder, so what is checked is what is looked at.
//
// States. A LayoutState says how far the bay is built, how many modules are
// left on the first pallet (the other pallets are full), which tool each arm
// has on its flange, what it holds, and where each arm is. The default state
// is the cell waiting with a bare tube in the holder. `stowed` gives the
// transport state instead: only what travels with the cell, each arm at its
// stow pose: the holder if it travels inside, the items that travel inside,
// every stock and every pallet (deck and modules) whose "outside" is false;
// no tube, no port, nothing that stands outside. `everything` is for the
// checker: all ten rails, all nine modules, every module of every pallet,
// every tool of every arm on its flange at once and every part an arm can hold,
// all in one model, so that one compiled model serves every check and the
// checker leaves out what is not there at a step by leaving its geoms out of
// the lists it measures against (LayoutHandles gives the lists).
//
// Distances. Everything that measures in a model made here uses
// mj_geomDistance, and MuJoCo 4.0.0 measures a capsule against a box wrongly
// when the capsule's axis passes through the box (it gives a positive
// distance). LoadLayoutModel therefore turns every capsule that can collide
// into the cylinder that covers it; layout/layout_model.cc gives the figures.
//
// Pallets. Every pallet place of layout.pallets is in the model. The first
// pallet's names are body "pallet", geom "pallet_base" and bodies
// "pallet_module_<j>"; pallet p >= 1 has "pallet<p>", "pallet<p>_base" and
// "pallet<p>_module_<j>".
//
// Ports. Each port has two sites that collide with nothing, in site group 4
// (hidden by default, as the other sites): "port_<name>_zone", a faint box of
// the zone's size at its place, and "port_<name>_frame", at frame_pos turned
// by frame_yaw_deg about z. They are not in the stowed state.
//
// Several arms of one model are allowed: each arm's part file, its asset and
// every name in it carry the arm's name.
//
// Arms keep the joint ranges of their model files; the checker applies the
// datasheet's ranges of arm/arm_catalog.h. An arm on a track has one more
// joint, a slide along the track, before its six.
//
// Physics. A state whose physics_arm names an arm gives the model a run in
// physics needs (physics/physics_run.h), and changes nothing else; with
// physics_arm empty, the default, the text is what it has always been, so
// that every check, plan and scorecard figure stays as it is (the test of
// the model holds both). With physics_arm set:
//   - that arm keeps its model file's motors: for a KUKA the six position
//     servos of its model file (models/arm.xml, kr20_r1810_2.xml,
//     kr10_r1100_2.xml) with their gains, damping ratio and torque limits,
//     and the joints keep that file's armature and damping (the notes in
//     each file give the reasons). Only a KUKA can be the physics arm. Its
//     links keep the vendor's masses and inertias (each file copies them
//     from KUKA's URDF); its tools' boxes carry
//     the tool's mass_kg of the layout file, shared by volume, as always.
//   - its track, if it has one, gets a position servo "<arm>_track_motor"
//     (kTrackKp, kTrackKv, kTrackForce below; ours, argued there).
//   - pallet module carried_take of the first pallet (an index in the order
//     of taking, which must be one of the modules state.pallet_modules
//     leaves there) is not part of its pallet but a free body
//     "carried_module" at the same place, with the same nine geoms and so
//     the module's 32.4 kg (bay/bay_model.h). Two welds, after the stand-in
//     cell's models/suction.xml: "pallet_hold", on, holds it where it
//     stands until it is taken (a weld stands in for the pallet and its
//     neighbours, which a run in physics of the arm does not test), and
//     "suction", off, from the arm's tool body "<arm>_tool_mount" to it,
//     for arm/suction.h's Suction to switch on at the grip.
//   - the keyframe "state" holds the free body's pose after the arms'.
// What touches what, and the timestep, are the run's (physics/physics_run.cc):
// the model leaves MuJoCo's defaults from models/common.xml.
//
// The model needs files beside the layout: models/common.xml,
// the KUKA arms' model files with
// their meshes as each names them, and MuJoCo Menagerie's ur10e.xml with its assets. ModelPaths says where they
// are; FromEnvironment reads MODELS_DIR and UR10E_XML, which the Bazel
// targets set.

#ifndef LAYOUT_LAYOUT_MODEL_H_
#define LAYOUT_LAYOUT_MODEL_H_

#include <array>
#include <map>
#include <string>
#include <vector>

#include <Eigen/Core>
#include <mujoco/mujoco.h>

#include "bay/bay_hardware.h"
#include "layout/layout.h"
#include "core/mj_handles.h"

namespace cell::layout {

struct ModelPaths {
  std::string models_dir;  // The directory that holds common.xml and arm.xml.
  std::string ur10e_xml;   // Menagerie's ur10e.xml; its assets lie beside it.
  static ModelPaths FromEnvironment();
};

struct LayoutState {
  bool stowed = false;
  bool everything = false;
  bool tube = true;                         // A tube lies in the holder.
  int rails = 0;                            // Rails 0 .. rails-1 are on the tube.
  int modules = 0;                          // Modules 0 .. modules-1 are on.
  int pallet_modules = 36;                  // Modules left on the first pallet.
  // For each arm by name; an arm that is not listed has its first tool,
  // holds nothing and stands at its wait pose.
  std::map<std::string, std::string> tool;  // "" for a bare flange.
  std::map<std::string, std::string> held;  // "module", "rail" or "".
  std::map<std::string, std::array<double, 6>> joints_deg;
  std::map<std::string, double> track;
  // Physics (see above): the arm that keeps its motors, "" for none, and
  // the module_take index of the first pallet's module that is free.
  std::string physics_arm;
  int carried_take = -1;
  // With physics_arm set, rail carried_rail (not on the tube) is also a free
  // body "carried_rail" (strap open on the flat racks), at its designed
  // place, with a weld "rail_grip", off, from "<arm>_tool_mount" to it, and
  // its pose after the carried module's in the keyframe (run 074). -1: none.
  int carried_rail = -1;
  // With physics_arm set and carried_box_kg > 0 (run 204: a pin magazine,
  // which has no geoms), a free body "carried_box" of that mass, a sphere
  // that touches nothing, with a weld "box_grip", off, from
  // "<arm>_tool_mount" to it; its pose (at the origin) last in the keyframe.
  double carried_box_kg = 0.0;
  // With physics_arm set and pair_take >= 0 (run 369, a pair gripper's
  // frame 2, layout/layout_pair.h): that module_take's module is a second
  // free body "pair_module" where it stands on its pallet, with welds
  // "pair_hold", on, and "pair_suction", off, from "<arm>_tool_mount" to it,
  // as the carried module's; its pose right after the carried module's in
  // the keyframe.
  int pair_take = -1;
};

// The track servo of a physics arm (ours). The moving mass on the track is
// about 1,950 kg: the carriage, half of the module arm's 1,600 kg track
// (layout/layout_model.cc puts half on the beam, half on the carriage), the
// KUKA's links, 1,077 kg by the vendor's masses, its 36 kg gripper and a
// 32.4 kg module. kTrackKp gives that mass a natural frequency of
// sqrt(7.7e6 / 1950) = 62.8 rad/s, 10 Hz, the order of the arm's own axes,
// and sag under a 1 kN disturbance of 0.13 mm; kTrackKv damps it
// critically (2 sqrt(kp m) = 2.45e5 N s/m). At the 0.5 ms timestep of the
// run, 62.8 rad/s x 0.0005 s = 0.03, far inside the stable range. The
// force limit is twice what the planned accelerations of the track (at
// most 1.5 m/s^2, the layout's figure) need for the whole moving mass,
// 2 x 1950 x 1.5 = 5.85 kN, rounded up: a rack-and-pinion drive of that
// size is ordinary for a gantry of this class.
inline constexpr double kTrackKp = 7.7e6;     // N/m
inline constexpr double kTrackKv = 2.45e5;    // N s/m
inline constexpr double kTrackForce = 6000.0; // N

// A track's force limit, N: its optional force_n (task 255; a maker's drive
// force), else kTrackForce. Its carriage's mass, kg: its optional
// carriage_kg, else half its mass_kg (the rest is the beam's).
inline double TrackForce(const Track& t) { return t.force_n > 0.0 ? t.force_n : kTrackForce; }
inline double CarriageKg(const Track& t) {
  return t.carriage_kg > 0.0 ? t.carriage_kg : t.mass_kg / 2.0;
}

// The model's text, or an empty string with *error set.
std::string BuildLayoutXml(const Layout& layout, const LayoutState& state,
                           const ModelPaths& paths, std::string* error);

// The compiled model, or nullptr with *error set. Its keyframe 0 ("state")
// holds the state's arm poses and track values: start with
// mj_resetDataKeyframe(model, data, 0). qpos0 is the model files' zero pose
// and stays so, because MuJoCo places a joint at qpos - qpos0.
ModelPtr LoadLayoutModel(const Layout& layout, const LayoutState& state,
                         const ModelPaths& paths, std::string* error);

// Where to find one arm in a model made here.
struct ArmHandle {
  std::string name;
  std::array<int, 6> qpos{};   // Addresses in qpos of its six joints.
  std::array<int, 6> dof{};    // Addresses in qvel.
  int track_qpos = -1;         // Of its track's slide, or -1.
  int track_dof = -1;
  int flange_site = -1;        // At the flange, z pointing out.
  // For each tool by name: a site at its working point, with the tool's
  // frame; the geoms of the tool on the flange; the geoms of its box where
  // it waits.
  std::map<std::string, int> work_site;
  std::map<std::string, std::vector<int>> tool_geoms;
  std::map<std::string, std::vector<int>> waiting_tool_geoms;
  // The geoms of what it can hold, by part ("module", "rail"), fixed to the
  // working point of the tool that holds that part. A held
  // rail has its strap open (geoms ..._held_rail_strap_open_neg and _pos,
  // bay/bay_model.h); the rails on the tube have theirs closed.
  std::map<std::string, std::vector<int>> held_geoms;
  std::vector<int> link_geoms;      // The arm's own collision geoms, base included.
  std::vector<int> carriage_geoms;  // Moves along the track.
  std::vector<int> beam_geoms;      // Fixed.
};

// Where to find everything in a model made here. A list is empty when the
// state has none of the thing.
struct LayoutHandles {
  std::vector<ArmHandle> arms;  // In the layout's order.
  std::string base_body;         // "two_flat_racks_frame".
  std::vector<int> base_geoms;   // Both platforms' members.
  std::vector<int> holder_geoms;
  std::vector<int> tube_geoms;
  std::vector<std::vector<int>> rail_geoms;           // [rail], strap included.
  std::vector<std::vector<int>> module_geoms;         // [module]
  std::vector<int> pallet_base_geoms;  // The decks of all pallets, in order.
  // [p]: pallet p's dock (task 490, layout/pallet_dock.h): its leaned top and
  // plate, or, stowed, its stowed boxes; empty without one.
  std::vector<std::vector<int>> pallet_dock_geoms;
  // Indexed as the points of module_take (layout/layout.h, Pallets): module j of
  // pallet p is entry (modules of the pallets before p) + j, j in the order
  // of taking (layout/layout.h, Pallet). An entry is empty when that module has
  // been taken: state.pallet_modules = n leaves j = modules - n .. modules - 1
  // of the first pallet. The list is empty when no pallet module is there.
  std::vector<std::vector<int>> pallet_module_geoms;
  // [p] is the deck and every module present of pallet place p, empty when
  // that pallet is not in the state; the list is empty when no pallet is
  // (stowed, with every pallet outside).
  std::vector<std::vector<int>> pallet_place_geoms;
  std::map<std::string, std::vector<int>> stock_geoms;
  std::map<std::string, std::vector<int>> item_geoms;
  // [part name]: the canopy's geoms (layout/layout_parts.h, Canopy), deployed
  // or, in a stowed model, stowed.
  std::map<std::string, std::vector<int>> canopy_geoms;
  // A mocap body with one see-through cylinder for each free space of
  // bay/sources.md, none of which collides: the checker moves the body
  // to a fastening point, its z along the way the tool travels, and measures
  // from the cylinder. Each cylinder lies behind the point, from z = -length
  // to z = -0.001. Present only in the `everything` state.
  int probe_mocap = -1;          // Index into mocap_pos, or -1.
  int probe_bolt_geom = -1;      // kStrapBoltFreeRadius, kStrapBoltFreeLength.
  int probe_pin_geom = -1;       // kPinFreeRadius, kPinToolLength.
  int probe_locate_below_geom = -1;  // kLocateFreeRadiusBelow, kLocateFreeLengthBelow.
  // Radius kLocateFreeRadiusAbove, from z = +0.004 to
  // z = +0.004 + kLocateFreeHeightAbove: above the flange's top when the
  // body is at the rail's site of a pin.
  int probe_locate_above_geom = -1;
};

LayoutHandles FindHandles(const mjModel& model, const Layout& layout);

// The bay's frame in the layout: where a point of bay/bay_hardware.h is.
Eigen::Vector3d BayPoint(const Layout& layout, const Eigen::Vector3d& in_bay);
// A direction in the bay's frame in the layout's frame (the tube's yaw_rad).
Eigen::Vector3d BayDirection(const Layout& layout, const Eigen::Vector3d& in_bay);

}  // namespace cell::layout

#endif  // LAYOUT_LAYOUT_MODEL_H_
