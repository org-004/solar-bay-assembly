// The bay the rover places (task 181): the 9-module bay gripped at
// hold_3/hold_7, centred between the masts (the owner's decision of
// 2026-12-02, the default), or the 8-module bay gripped at hold_2/hold_6
// (runs 174 and 176), whose centre of gravity sits 0.572 m off the masts'
// midpoint toward hold_6 with overhangs of 1.876 m (plain end) and 3.020 m
// (neck end). Both on the 124 x 3.0 tube.
//
// The figures are bay/bay_hardware.h's (library parts.md), copied here
// because that package is not visible to this one: tube 8.968 kg/m from the
// plain end to the shoulder and the neck 8.523 kg/m over 0.100 m, rails 2.35
// kg (one more than the modules), modules 32.4 kg at a pitch of 1.144 m, the
// first rail 0.160 m from the plain end, hold k (1 .. modules) centred
// between rails k - 1 and k at 1.144 k - 0.412 m from the plain end. The
// mass is spread evenly along the bay (rails and modules are symmetric about
// its middle, run 176), so the CoG is at length / 2 along it and 0.103 m
// above the axis (run 100).
//
// Frames: the scene's bay frame has its origin at the masts' midpoint (the
// carriage), +Y away from the joint. The near end (the one inserted) is at
// -SpanCentre(), the far end at +(length - SpanCentre()). Task 418: the near
// end is the plain end (the default: the plain end over the placed bay's
// neck) or the neck (neck_leads, Nextracker's convention: the neck into the
// placed bay's plain end or the drive's adapter; not the default, see
// field_placement/README.md). The holds
// count from the plain end either way (the cell's bay), so a neck-leading
// 8-module bay gripped at hold_2/hold_6 has its long overhang (3.020 m) and
// its CoG toward the joint. The masts stand at -/+ HoldHalfSpan() (the
// envelope's half-spacing, rover_machine.h), and the bay's own holds must be
// that far apart (Check()).
#ifndef FIELD_PLACEMENT_BAY_FIGURES_H_
#define FIELD_PLACEMENT_BAY_FIGURES_H_

#include <cmath>
#include <optional>
#include <stdexcept>
#include <string>

#include "field_placement/rover_machine.h"

namespace cell::field_placement {

inline constexpr double kModulePitch = 1.144;      // m, module 1.134 + gap 0.010
inline constexpr double kFirstRail = 0.160;        // m, the first rail from the plain end
inline constexpr double kTubeKgPerMetre = 8.968;   // 124 x 3.0
inline constexpr double kNeckKg = 8.523 * 0.100;   // the swaged neck
inline constexpr double kRailKg = 2.35;
inline constexpr double kModuleKg = 32.4;

struct BayFigures {
  int modules = 9;
  int near_hold = 3, far_hold = 7;  // the holds the cradles grip (plain end's first)
  double length = 0;                // m, plain end to the neck's tip
  bool neck_leads = false;          // task 418: the neck is the near end (see Frames)
  // Task 418: the grips counted from the near (leading) end instead of the
  // plain end: the 8-module bay neck first at hold_2/hold_6 from its neck
  // (hold_7/hold_3 from its plain end), its short overhang leading as today.
  // Not the envelope's (its "bays" count from the plain end): a C13 change.
  bool grips_from_lead = false;
  double mass = 0;                  // kg
  double ei = 4.18e5;               // N m^2, 124 x 3.0 (run 099)
  double cg_height = 0.103;         // m over the axis (run 100)
  double roll_inertia_per_m = 13.0; // kg m^2 / m about the axis (modules 2.382 wide, ours)
  // The CoG from the masts' midpoint as the envelope gives it (run 194: minus
  // the bay's masts_midpoint_y, read from its cradles), for a bay made from
  // the envelope's entry; empty for one made from holds alone.
  std::optional<double> envelope_cg_offset;

  static double HoldY(int k) { return kModulePitch * k - 0.412; }
  double MassPerMetre() const { return mass / length; }
  // The CoG from the masts' midpoint, + toward the far end (to the
  // micrometre, so that the 9-module bay's is exactly 0 and its scene
  // computes as before task 181); task 418: + toward the neck end when the
  // plain end leads, toward the plain end when the neck leads.
  double CgOffset() const {
    double toward_neck = 0;
    if (envelope_cg_offset) {
      toward_neck = *envelope_cg_offset;
    } else {
      const double mid = (HoldY(near_hold) + HoldY(far_hold)) / 2.0;
      toward_neck = std::round((length / 2.0 - mid) * 1e6) / 1e6;
    }
    return neck_leads != grips_from_lead ? 0.0 - toward_neck : toward_neck;
  }
  // The masts' midpoint from the near end.
  double SpanCentre() const { return length / 2.0 - CgOffset(); }
  // The near cradle's centre from the near end, the far one's to the far end.
  double NearOverhang() const { return SpanCentre() - HoldHalfSpan(); }
  double FarOverhang() const { return length / 2.0 + CgOffset() - HoldHalfSpan(); }
  // The bay's turning inertia about the masts' midpoint (pitch and yaw).
  double TurnInertia() const { return mass * length * length / 12.0 + mass * CgOffset() * CgOffset(); }
  // The share of the bay's weight on the near and the far mast (statics).
  double NearShare() const { return 0.5 - CgOffset() / (2.0 * HoldHalfSpan()); }
  double FarShare() const { return 1.0 - NearShare(); }
  std::string NearName() const { return std::to_string(near_hold); }
  std::string FarName() const { return std::to_string(far_hold); }
  // Throws when the bay's holds are not the masts' spacing apart, or when
  // the envelope's cradles (envelope_cg_offset) are not at its holds.
  void Check() const {
    const double spacing = HoldY(far_hold) - HoldY(near_hold);
    if (std::abs(spacing - 2.0 * HoldHalfSpan()) > 0.001)
      throw std::runtime_error("bay: hold_" + NearName() + "/hold_" + FarName() +
                               " not the masts' spacing apart");
    const double mid = (HoldY(near_hold) + HoldY(far_hold)) / 2.0;
    if (envelope_cg_offset && std::abs(*envelope_cg_offset - (length / 2.0 - mid)) > 0.001)
      throw std::runtime_error("bay: the envelope's cradles are not at hold_" + NearName() + "/hold_" +
                               FarName() + " of a bay of " + std::to_string(modules) + " modules");
  }
};

// A bay of `modules` gripped at hold_near/hold_far (bay_hardware.h's figures).
inline BayFigures MakeBay(int modules, int near_hold, int far_hold) {
  BayFigures b;
  b.modules = modules;
  b.near_hold = near_hold;
  b.far_hold = far_hold;
  // SectionLength(modules): first rail, `modules` pitches, the last rail's
  // margin (0.060 m) and the neck (0.100 m).
  const double tube = kFirstRail + modules * kModulePitch + 0.060;
  // To the millimetre and the 0.1 kg (10.616 m and 410.3 kg for nine).
  b.length = std::round((tube + 0.100) * 1e3) / 1e3;
  b.mass = std::round((kTubeKgPerMetre * tube + kNeckKg + (modules + 1) * kRailKg + modules * kModuleKg) * 10) / 10;
  return b;
}
// Task 418: the bay with its near end and its grips' count as `as`'s.
inline BayFigures Leading(BayFigures b, const BayFigures& as) {
  b.neck_leads = as.neck_leads;
  b.grips_from_lead = as.grips_from_lead;
  return b;
}
// The bay on main (410.3 kg over 10.616 m, centred) and run 174/176's. The
// 8-module bay's grips and cradles are the envelope's (run 194, "bays": hold_2
// /hold_6, cradles -2.860 / +1.716 m from its centre, so its CoG 0.572 m off
// the masts' midpoint), to the micrometre as before.
inline BayFigures NineModuleBay() { return MakeBay(9, 3, 7); }
inline BayFigures EightModuleBay() {
  const BayGrip& g = EnvelopeBayGrip(8);
  BayFigures b = MakeBay(8, g.near_hold, g.far_hold);
  b.envelope_cg_offset = std::round(-(g.cradle_near + g.cradle_far) / 2.0 * 1e6) / 1e6 + 0.0;
  return b;
}

}  // namespace cell::field_placement

#endif  // FIELD_PLACEMENT_BAY_FIGURES_H_
