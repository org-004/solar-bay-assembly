// A pallet's dock (task 490): the deck's top hinged along its back edge and
// leaned back by lean_deg (its front, the arm's side, lifted), the stack's
// tops away from the arm, with a plate behind the stack's last module; and
// the dock's stowed form on its platform. Read from a pallet's optional
// "dock" (layout/layout_parts.h, PalletDock); absent, every pallet is as before.
//
// The geometry, in the pallet's frame (layout/layout_parts.h, Pallet): the
// pallet's deck (its stands) keeps its level top at base_height; on it lies
// the tilting top, kDockTopM thick, hinged along its back edge (z =
// base_height) and lifted at the front by a jack, so that it slopes down away
// from the arm. Everything the pallet carries (its modules as places, the
// plate) is placed as on a level deck and then moved by DeckTurn: up by the
// top's thickness and turned about the hinge. The plate (kDockPlateM thick,
// plate_m high from the top's surface) stands kDockPlateGapM behind the last
// module's back. The pallet's stack in physics (physics/pallet_stack.h) is
// the same lean as a turn of gravity: the count holds such a pallet as
// "backstop:<lean_deg>" with the plate's height (physics/fault_pallet.cc).
#ifndef LAYOUT_PALLET_DOCK_H_
#define LAYOUT_PALLET_DOCK_H_

#include <string>

#include <Eigen/Geometry>
#include <nlohmann/json.hpp>

#include "layout/layout_parts.h"

namespace cell::layout {

inline constexpr double kDockTopM = 0.04;         // The tilting top's thickness.
inline constexpr double kDockPlateM = 0.04;       // The plate's thickness.
inline constexpr double kDockPlateGapM = 0.005;   // From the last module's back to the plate.
inline constexpr double kDockDeckMarginM = 0.02;  // As the model's deck (layout_model.cc).

// Reads a pallet's "dock": lean_deg in (0, 30], plate_m in [0, 2], mass_kg,
// rack "a" or "b", stowed boxes, how, basis, source.
PalletDock ReadPalletDock(const nlohmann::json& j, const std::string& path);

// Half the deck's depth along the stack (y), as the model draws it.
double DeckHalfY(const Pallet& p);

// What the pallet carries, from a level deck's place to the dock's (in the
// pallet's frame); the identity without a dock.
Eigen::Isometry3d DeckTurn(const Pallet& p);

// Module j of an upright pallet ("on_long_edge") at its take: the centre of
// its glass face in the layout's frame and the tool's z (onto the glass).
void UprightTake(const Pallet& p, int j, Eigen::Vector3d* pos, Eigen::Vector3d* z);

// The MJCF of the tilting top and the plate, as geoms of class `cls` in the
// frame of a body placed by DeckTurn (level-deck coordinates), named
// <prefix>_top and <prefix>_plate; the mass is the dock's, shared by volume.
std::string DockGeomsXml(const Pallet& p, const std::string& prefix, const std::string& cls);

// The force on the plate of a full stack leaned on it (no wind): the
// modules' weight times the sine of the lean, N; 0 without a plate.
double DockPlateLoadN(const Pallet& p, double module_kg);

}  // namespace cell::layout

#endif  // LAYOUT_PALLET_DOCK_H_
