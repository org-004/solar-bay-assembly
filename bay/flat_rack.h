// The 20 ft flat racks the rover cell stands on, the platforms of base
// "rover_lane" (layout/layout_rover.h): two set down side by side, long sides
// adjacent, the lane between them (layout/layout.h, "Two racks").
//
// A flat rack is a container's base without sides, posts or roof: a deep
// steel base with a deck, and two end frames that fold down or come off. In
// the working state the end frames are dropped or taken off and the rack is
// the base alone: nothing but the deck carries anything. The frame: the
// origin on the ground under the middle of the pair, +Y along the racks, +Z
// up, +X across. Metres and kilograms.
//
// The outside is ISO 668's 20 ft (6.058 x 2.438 m), the deck's height and
// the tare are those of published 20 ft flat racks (Hapag-Lloyd's "height
// bottom" 370 mm and tare 2,900 kg), and the members are this project's
// assumption, not a structural calculation. Each rack travels on its own:
// its stow envelope is a 20 ft high cube's outside, 6.058 x 2.438 x 2.896 m
// from the ground, the rack included, and the owner limits what it carries
// in transit to kTransitMassLimitKg, 10,700 kg a platform (since 2026-12-09;
// 13,608 kg, 30,000 lb, before): the robotics as it travels, without parts fed
// in and without the rack itself, counted as layout/scorecard.md counts the
// mass. Where each figure comes from is in
// bay/sources.md, "The 20 ft flat racks this project assumes".
// There is no model file: layout/layout_model.cc draws both racks from Members().

#ifndef BAY_FLAT_RACK_H_
#define BAY_FLAT_RACK_H_

#include <string>
#include <vector>

#include <Eigen/Core>

namespace cell::flat_rack {

struct Box {
  std::string name;
  Eigen::Vector3d centre = Eigen::Vector3d::Zero();
  Eigen::Vector3d half_size = Eigen::Vector3d::Zero();
};

// What one platform may weigh in transit with all it carries: 10,700 kg, the
// owner's gate since 2026-12-09 (directives/objectives.md, Program 1). Its
// basis is run 413 (branch org/413-find-the-truck-that-carries, c47189e,
// docs/transport/two-trucks/, two_trucks.py): each platform travels on its own
// tandem (6x4) low-deck (LCG) rollback, whose 30,000 lb deck rating is
// structural only; the drive tandem's federal 34,000 lb (23 CFR 658.17) binds
// first, at 10,808 kg a platform on a 26 ft deck (12,052 on 30 ft) with the
// platform's centre of mass mid-skid; the owner rounded it down to 10,700
// (33,807 lb on the tandem). Before 2026-12-09 it was 13,608 kg (30,000 lb, the
// deck's rating). The one figure: the checker's transport mass rows, the
// scorecard's mass gates (layout/cell_mass.h kTransitGateKg) and the truck
// check (tools/video/transport.py, task 422) take it from here.
inline constexpr double kTransitMassLimitKg = 10700.0;

// The two 20 ft flat racks. Rack "a" stands on -X,
// its long side at x = -gap / 2, rack "b" on +X, its long side at
// x = gap / 2, both centred on y = 0 at the nominal gap; rack "b" may be
// moved by a shift (x, y), as the checker's variants of the gap do.
namespace twenty {

// The outside of one rack: ISO 668's 20 ft length and width.
inline constexpr double kLength = 6.058;  // along Y
inline constexpr double kWidth = 2.438;   // along X
// The top of the deck above the ground: the "height bottom" of Hapag-Lloyd's
// 20' flatrack.
inline constexpr double kDeckHeight = 0.370;
// The height of the stow envelope, from the ground: a high cube's.
inline constexpr double kHeight = 2.896;

// The members (ours): two side rails the full depth of the base, an end
// sill between them at each end, and the deck between them.
inline constexpr double kSideRailWidth = 0.150;
inline constexpr double kEndSillLength = 0.181;
inline constexpr double kDeckThickness = 0.115;

// Masses, per rack.
inline constexpr double kTareMass = 2900.0;  // Hapag-Lloyd's 20' flatrack.
// What the robotics on one rack may weigh in transit is kTransitMassLimitKg,
// 10,700 kg (the owner, run 413), the one constant for every base.

// The nominal gap between the two racks' long sides.
inline constexpr double kNominalGap = 0.025;

// The footprint of the pair at a gap: half its width across and half its
// length along, about the origin.
inline double PairHalfWidth(double gap) { return gap / 2.0 + kWidth; }
inline constexpr double kPairHalfLength = kLength / 2.0;

// The middle of a rack's footprint on the ground at the nominal gap, rack
// "a" (side < 0) or "b" (side > 0), moved by (shift_x, shift_y).
inline Eigen::Vector2d RackCentre(bool b, double gap = kNominalGap,
                                  double shift_x = 0.0, double shift_y = 0.0) {
  const double x = gap / 2.0 + kWidth / 2.0;
  return b ? Eigen::Vector2d(x + shift_x, shift_y) : Eigen::Vector2d(-x, 0.0);
}

// The stow envelope of a rack and the part of it above the deck, at its
// place.
inline Box TransportEnvelope(bool b, double gap = kNominalGap,
                             double shift_x = 0.0, double shift_y = 0.0) {
  const Eigen::Vector2d c = RackCentre(b, gap, shift_x, shift_y);
  return {std::string("flat_rack_") + (b ? "b" : "a") + "_transport_envelope",
          {c.x(), c.y(), kHeight / 2.0},
          {kWidth / 2.0, kLength / 2.0, kHeight / 2.0}};
}
inline Box CellEnvelope(bool b, double gap = kNominalGap, double shift_x = 0.0,
                        double shift_y = 0.0) {
  const Eigen::Vector2d c = RackCentre(b, gap, shift_x, shift_y);
  return {std::string("flat_rack_") + (b ? "b" : "a") + "_cell_envelope",
          {c.x(), c.y(), (kDeckHeight + kHeight) / 2.0},
          {kWidth / 2.0, kLength / 2.0, (kHeight - kDeckHeight) / 2.0}};
}

// One rack's members at its place, named flat_rack_<a|b>_side_rail_0 and so
// on.
inline std::vector<Box> Members(bool b, double gap = kNominalGap,
                                double shift_x = 0.0, double shift_y = 0.0) {
  const Eigen::Vector2d c = RackCentre(b, gap, shift_x, shift_y);
  const std::string p = std::string("flat_rack_") + (b ? "b" : "a") + "_";
  const double hx = kWidth / 2.0;
  const double hy = kLength / 2.0;
  const double between_x = hx - kSideRailWidth;
  const double between_y = hy - kEndSillLength;
  std::vector<Box> all;
  int side = 0;
  for (double sx : {-1.0, 1.0}) {
    all.push_back({p + "side_rail_" + std::to_string(side++),
                   {c.x() + sx * (hx - kSideRailWidth / 2.0), c.y(),
                    kDeckHeight / 2.0},
                   {kSideRailWidth / 2.0, hy, kDeckHeight / 2.0}});
  }
  for (int e = 0; e < 2; ++e) {
    const double sy = e == 0 ? -1.0 : 1.0;
    all.push_back({p + "end_sill_" + (e == 0 ? "front" : "rear"),
                   {c.x(), c.y() + sy * (hy - kEndSillLength / 2.0),
                    kDeckHeight / 2.0},
                   {between_x, kEndSillLength / 2.0, kDeckHeight / 2.0}});
  }
  all.push_back({p + "deck",
                 {c.x(), c.y(), kDeckHeight - kDeckThickness / 2.0},
                 {between_x, between_y, kDeckThickness / 2.0}});
  return all;
}

}  // namespace twenty

}  // namespace cell::flat_rack

#endif  // BAY_FLAT_RACK_H_
