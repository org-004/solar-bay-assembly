// Purpose: Predict whether a tapered tool can align the slots in a module and its rails
// before the pins go in. Relate placement error and slot tolerances to the available opening,
// required force and risk of lifting the module.

// Each obround slot is a line segment swept by a disc. A pin passes through
// both slots when the gap between segments plus the pin diameter fits within
// the sum of the disc radii. Offsets are in the tube frame, in metres and radians.
#ifndef BAY_LOCATING_H_
#define BAY_LOCATING_H_

#include <algorithm>
#include <cmath>

#include <Eigen/Geometry>

#include "bay/bay_hardware.h"

namespace cell::bay {

// The dimensions the capture arithmetic reads, the constants by default.
// Slots are obrounds: `across` is the size across the tube (X), `along`
// along it (Y).
struct LocatingDims {
  double rail_slot_across = kRailSlotAcrossTube;
  double rail_slot_along = kRailSlotAlongTube;
  double frame_slot_across = kModuleSlotAcrossTube;
  double frame_slot_along = kModuleSlotAlongTube;
  double pin = kPinDiameter;
  double tip = kNoseTipDiameter;
  double nose = kNoseDiameter;
  double taper_length = kNoseTaperLength;
  double clearance = kNoseTipClearance;
  double hole_tolerance_across = kHoleToleranceAcrossTube;
  double hole_tolerance_along = kHoleToleranceAlongTube;
  double friction = kLocateFriction;
};

// A module's placement: its centre's offset from its place, and its yaw.
struct ModulePlacement {
  double dx = 0.0;
  double dy = 0.0;
  double yaw = 0.0;
};

// Hole `hole`'s error for a placement, with its own tolerance taken at
// `sign_across` and `sign_along` (each -1, 0 or +1) of its limits:
// (dx - yaw y + tx, dy + yaw x + ty). The yaw is small (the gate's is 2.6
// mrad), so the turn is taken to first order, as the design has it; the
// second-order terms are under 0.003 mm.
inline Eigen::Vector2d HoleError(const ModulePlacement& p, int hole, int sign_across,
                                 int sign_along, const LocatingDims& d = {}) {
  const Eigen::Vector2d place = HolePlace(hole);
  return {p.dx - p.yaw * place.y() + sign_across * d.hole_tolerance_across,
          p.dy + p.yaw * place.x() + sign_along * d.hole_tolerance_along};
}
inline Eigen::Vector2d HoleError(double dx, double dy, double yaw, int hole, int sign_across,
                                 int sign_along, const LocatingDims& d = {}) {
  return HoleError(ModulePlacement{dx, dy, yaw}, hole, sign_across, sign_along, d);
}

// Half the straight part of each slot's centre line, across and along: the
// rail's (0, 3.2 mm) and the frame's (1.5 mm, 0).
inline Eigen::Vector2d HalfSegment(double across, double along) {
  return across > along ? Eigen::Vector2d((across - along) / 2.0, 0.0)
                        : Eigen::Vector2d(0.0, (along - across) / 2.0);
}
// How far the two slots' centre lines are apart for a hole error (ex, ey):
// sqrt(max(0, |ex| - 1.5)^2 + max(0, |ey| - 3.2)^2) with the constants.
inline Eigen::Vector2d SegmentExcess(double ex, double ey, const LocatingDims& d = {}) {
  const Eigen::Vector2d h = HalfSegment(d.rail_slot_across, d.rail_slot_along) +
                            HalfSegment(d.frame_slot_across, d.frame_slot_along);
  return {std::copysign(std::max(0.0, std::abs(ex) - h.x()), ex),
          std::copysign(std::max(0.0, std::abs(ey) - h.y()), ey)};
}
inline double SegmentGap(double ex, double ey, const LocatingDims& d = {}) {
  return SegmentExcess(ex, ey, d).norm();
}
// The slots' half widths together: 7.05 mm.
inline double HalfWidths(const LocatingDims& d = {}) {
  return (std::min(d.rail_slot_across, d.rail_slot_along) +
          std::min(d.frame_slot_across, d.frame_slot_along)) /
         2.0;
}

// The diameter of the largest round thing that passes through both slots
// at a hole error (ex, ey): min(7.0, 7.1, 7.05 - SegmentGap).
inline double Opening(double ex, double ey, const LocatingDims& d = {}) {
  return std::min({d.rail_slot_across, d.rail_slot_along, d.frame_slot_across, d.frame_slot_along,
                   HalfWidths(d) - SegmentGap(ex, ey, d)});
}

// The least opening the tip enters: tip and clearance, 2.5 mm.
inline double TipNeeds(const LocatingDims& d = {}) { return d.tip + d.clearance; }
inline bool TipEnters(double ex, double ey, const LocatingDims& d = {}) {
  return Opening(ex, ey, d) >= TipNeeds(d);
}

// The largest SegmentGap at which a round thing of diameter `diameter`
// passes: 4.55 mm for the tip, 0.45 for the nose, 0.70 for the pin.
inline double GapFor(double diameter, const LocatingDims& d = {}) {
  return HalfWidths(d) - diameter;
}
// The largest hole error, across alone and along alone, that something of
// `diameter` passes: the capture (6.05, 7.75) for the tip and its
// clearance, what the nose leaves (1.95, 3.65), the pin's play (2.20, 3.90).
inline Eigen::Vector2d ErrorLimitFor(double diameter, const LocatingDims& d = {}) {
  const Eigen::Vector2d h = HalfSegment(d.rail_slot_across, d.rail_slot_along) +
                            HalfSegment(d.frame_slot_across, d.frame_slot_along);
  return h + Eigen::Vector2d::Constant(GapFor(diameter, d));
}
inline Eigen::Vector2d CaptureLimit(const LocatingDims& d = {}) {
  return ErrorLimitFor(TipNeeds(d), d);
}
inline Eigen::Vector2d NoseLeaves(const LocatingDims& d = {}) { return ErrorLimitFor(d.nose, d); }
inline Eigen::Vector2d PinPlay(const LocatingDims& d = {}) { return ErrorLimitFor(d.pin, d); }

// True if the nose fits both slots and is not smaller than the pin, so that
// a hole it leaves is inside the pin's play.
inline bool NoseFits(const LocatingDims& d = {}) {
  return d.nose < std::min({d.rail_slot_across, d.rail_slot_along, d.frame_slot_across,
                            d.frame_slot_along}) &&
         d.nose >= d.pin && d.tip < d.nose;
}

// Where a hole with error (ex, ey) is once the nose is fully in: the
// nearest error at which the nose's full diameter passes both slots (the
// module slides no further than the nose makes it). An error the nose
// already passes is left as it is.
inline Eigen::Vector2d LocatedHole(double ex, double ey, const LocatingDims& d = {}) {
  const Eigen::Vector2d excess = SegmentExcess(ex, ey, d);
  const double gap = excess.norm();
  const double allowed = GapFor(d.nose, d);
  if (gap <= allowed) return {ex, ey};
  const Eigen::Vector2d keep = excess * (allowed / gap);
  return Eigen::Vector2d(ex, ey) - excess + keep;
}
// True if a hole error is inside the pin's play.
inline bool InsidePinPlay(double ex, double ey, const LocatingDims& d = {}) {
  return SegmentGap(ex, ey, d) <= GapFor(d.pin, d) + 1e-12;
}
// How far the module slides at a hole: its error less where it is located.
inline Eigen::Vector2d Slide(double ex, double ey, const LocatingDims& d = {}) {
  return Eigen::Vector2d(ex, ey) - LocatedHole(ex, ey, d);
}

// The corners of what the gate accepts: placements at `offset` in
// directions 0, 360/steps, ... degrees (steps a multiple of 4 has the exact
// axes), yaw +/-`yaw`, and every combination of tolerance signs of each
// hole. A placement inside the disc is never worse: SegmentGap is convex in
// the hole error.
inline constexpr int kRimSteps = 3600;
inline ModulePlacement RimPlacement(double offset, double yaw, int step, int steps = kRimSteps) {
  const double angle = 2.0 * 3.14159265358979323846 * step / steps;
  // The exact axes without rounding.
  double c = std::cos(angle), s = std::sin(angle);
  if (4 * step % steps == 0) {
    const int quarter = (4 * step / steps) % 4;
    c = quarter == 0 ? 1.0 : (quarter == 2 ? -1.0 : 0.0);
    s = quarter == 1 ? 1.0 : (quarter == 3 ? -1.0 : 0.0);
  }
  return {offset * c, offset * s, yaw};
}

// The worst case of one hole over what the gate accepts.
struct GateWorst {
  // The least opening and where it occurs.
  double opening = 1e9;
  ModulePlacement placement;
  double direction_deg = 0.0;  // of the offset, from +X toward +Y
  int hole = 0;
  int sign_across = 0;
  int sign_along = 0;
  Eigen::Vector2d error = Eigen::Vector2d::Zero();
  // The largest hole error across and along, each over all cases.
  double error_across = 0.0;
  double error_along = 0.0;
};
inline GateWorst WorstOverGate(double offset = kGateOffset, double yaw = kGateYaw,
                               const LocatingDims& d = {}, int steps = kRimSteps) {
  GateWorst w;
  for (int step = 0; step < steps; ++step) {
    for (int ys : {1, -1}) {
      const ModulePlacement p = RimPlacement(offset, ys * yaw, step, steps);
      for (int hole = 0; hole < 4; ++hole) {
        for (int sa : {1, -1}) {
          for (int sl : {1, -1}) {
            const Eigen::Vector2d e = HoleError(p, hole, sa, sl, d);
            w.error_across = std::max(w.error_across, std::abs(e.x()));
            w.error_along = std::max(w.error_along, std::abs(e.y()));
            const double o = Opening(e.x(), e.y(), d);
            if (o < w.opening - 1e-12) {
              w.opening = o;
              w.placement = p;
              w.direction_deg = 360.0 * step / steps;
              w.hole = hole;
              w.sign_across = sa;
              w.sign_along = sl;
              w.error = e;
            }
          }
        }
      }
    }
  }
  return w;
}
// True if the tip enters every hole of every placement the gate accepts.
inline bool CapturesGate(double offset = kGateOffset, double yaw = kGateYaw,
                         const LocatingDims& d = {}) {
  return WorstOverGate(offset, yaw, d).opening >= TipNeeds(d);
}

// The capture range in the gate's terms: the largest offset in any
// direction at yaw `yaw`, and the largest yaw at offset `offset`, with the
// hole tolerance against them, for which the tip still enters every hole.
// Found by halving, to well under a micrometre and a microradian.
inline double CaptureOffsetAtYaw(double yaw = kGateYaw, const LocatingDims& d = {},
                                 int steps = kRimSteps) {
  double lo = 0.0, hi = 0.05;
  if (WorstOverGate(lo, yaw, d, steps).opening < TipNeeds(d)) return 0.0;
  for (int i = 0; i < 40; ++i) {
    const double mid = (lo + hi) / 2.0;
    (WorstOverGate(mid, yaw, d, steps).opening >= TipNeeds(d) ? lo : hi) = mid;
  }
  return lo;
}
inline double CaptureYawAtOffset(double offset = kGateOffset, const LocatingDims& d = {},
                                 int steps = kRimSteps) {
  double lo = 0.0, hi = 0.05;
  if (WorstOverGate(offset, lo, d, steps).opening < TipNeeds(d)) return 0.0;
  for (int i = 0; i < 40; ++i) {
    const double mid = (lo + hi) / 2.0;
    (WorstOverGate(offset, mid, d, steps).opening >= TipNeeds(d) ? lo : hi) = mid;
  }
  return lo;
}

// How the module moves when the nose locates a hole on one rail.
enum class LocateMotion {
  // The whole module shifts.
  kShift,
  // The module turns about the middle of its other rail (that rail's
  // friction holds) until the hole's error across is taken up, and shifts
  // along the tube for what is left along.
  kTurn,
};
inline const char* MotionName(LocateMotion m) {
  return m == LocateMotion::kShift ? "shift" : "turn";
}

// The placement after the nose has located hole `hole` (its tolerance
// signs `sign_across`, `sign_along`) by `motion`: that hole's error is then
// LocatedHole of what it was.
inline ModulePlacement AfterLocating(const ModulePlacement& p, int hole, int sign_across,
                                     int sign_along, LocateMotion motion,
                                     const LocatingDims& d = {}) {
  const Eigen::Vector2d e = HoleError(p, hole, sign_across, sign_along, d);
  const Eigen::Vector2d target = LocatedHole(e.x(), e.y(), d);
  if (motion == LocateMotion::kShift) {
    const Eigen::Vector2d s = e - target;
    return {p.dx - s.x(), p.dy - s.y(), p.yaw};
  }
  // The pivot: the module's point over the middle of its other rail, at
  // `rail_y` from the module's centre. Turning by phi about it moves the
  // centre by phi x (rail_y, 0) and a hole at (x, y) by
  // phi x (rail_y - y, x), to first order; phi takes up the hole's error
  // across, and a shift along takes up what is left along.
  const Eigen::Vector2d place = HolePlace(hole);
  const double rail_y = (place.y() < 0.0 ? 1.0 : -1.0) * (kModuleWidth / 2.0 + kModuleGap / 2.0);
  const double phi = (target.x() - e.x()) / (rail_y - place.y());
  const double along_left = target.y() - (e.y() + phi * place.x());
  return {p.dx + phi * rail_y, p.dy + along_left, p.yaw + phi};
}

// The worst of the holes not yet located once hole kLocateOrder[0] has
// been located by `motion`, over what the gate accepts.
struct LaterHoles {
  double error_across = 0.0;
  double error_along = 0.0;
  double opening = 1e9;       // the least
  ModulePlacement placement;  // where the least opening occurs
  int hole = 0;
  bool captured = true;
};
inline LaterHoles LaterHolesAfterFirst(LocateMotion motion, double offset = kGateOffset,
                                       double yaw = kGateYaw, const LocatingDims& d = {},
                                       int steps = kRimSteps) {
  LaterHoles w;
  const int first = kLocateOrder[0];
  for (int step = 0; step < steps; ++step) {
    for (int ys : {1, -1}) {
      const ModulePlacement p = RimPlacement(offset, ys * yaw, step, steps);
      for (int sa : {1, -1}) {
        for (int sl : {1, -1}) {
          const ModulePlacement q = AfterLocating(p, first, sa, sl, motion, d);
          for (int hole = 0; hole < 4; ++hole) {
            if (hole == first) continue;
            for (int ha : {1, -1}) {
              for (int hl : {1, -1}) {
                const Eigen::Vector2d e = HoleError(q, hole, ha, hl, d);
                w.error_across = std::max(w.error_across, std::abs(e.x()));
                w.error_along = std::max(w.error_along, std::abs(e.y()));
                const double o = Opening(e.x(), e.y(), d);
                if (o < w.opening) {
                  w.opening = o;
                  w.placement = p;
                  w.hole = hole;
                }
                if (o < TipNeeds(d)) w.captured = false;
              }
            }
          }
        }
      }
    }
  }
  return w;
}

// The largest slide of the module at hole kLocateOrder[0] over what the
// gate accepts: across, along and in all (not together).
inline Eigen::Vector3d WorstFirstSlide(double offset = kGateOffset, double yaw = kGateYaw,
                                       const LocatingDims& d = {}, int steps = kRimSteps) {
  Eigen::Vector3d w = Eigen::Vector3d::Zero();
  for (int step = 0; step < steps; ++step) {
    for (int ys : {1, -1}) {
      const ModulePlacement p = RimPlacement(offset, ys * yaw, step, steps);
      for (int sa : {1, -1}) {
        for (int sl : {1, -1}) {
          const Eigen::Vector2d e = HoleError(p, kLocateOrder[0], sa, sl, d);
          const Eigen::Vector2d s = Slide(e.x(), e.y(), d);
          w = w.cwiseMax(Eigen::Vector3d(std::abs(s.x()), std::abs(s.y()), s.norm()));
        }
      }
    }
  }
  return w;
}

// The capture takes each rail's slot at its nominal place: the gate's
// offset is measured from the rails as they lie (what the cell senses;
// PlacementTolerance is "in the rails' plane"), so a rail's own play is not
// in a hole's error. If the gate were measured from the tube's nominal
// frame instead, a rail's play along the tube and its yaw (at the holes,
// 200 from the tube's axis) would add to a hole's error along the tube.
inline double RailPlayAlongAtHole() {
  return kRailPlayAlongTube + kRailPlayYaw * kHolePairSpacing / 2.0;
}
// The largest hole error along the tube over what the gate accepts, with
// the rail's play added: what it would be from the tube's nominal frame.
inline double HoleErrorAlongFromTubeFrame(const LocatingDims& d = {}) {
  return WorstOverGate(kGateOffset, kGateYaw, d).error_along + RailPlayAlongAtHole();
}

// The forces, newtons. The module's weight, 32.4 x 9.81.
inline double ModuleWeight() { return kModuleMass * 9.81; }
// The taper's half angle: atan(2.3 / 8.6).
inline double NoseHalfAngle(const LocatingDims& d = {}) {
  return std::atan((d.nose - d.tip) / 2.0 / d.taper_length);
}
// Sliding the whole module on its two rails, and turning it about its other
// rail (half its weight on the rail where it slides).
inline double SlideForce(const LocatingDims& d = {}) { return d.friction * ModuleWeight(); }
inline double TurnForce(const LocatingDims& d = {}) { return SlideForce(d) / 2.0; }
// The taper lifts the frame's edge as it pushes it: lift = push x
// tan(half angle + atan(friction)).
inline double LiftPerPush(const LocatingDims& d = {}) {
  return std::tan(NoseHalfAngle(d) + std::atan(d.friction));
}
// The push across that slides the whole module, the lift taking weight off
// the rails: H = mu W / (1 + mu x LiftPerPush); and that lift.
inline double NosePush(const LocatingDims& d = {}) {
  return SlideForce(d) / (1.0 + d.friction * LiftPerPush(d));
}
inline double NoseLift(const LocatingDims& d = {}) { return NosePush(d) * LiftPerPush(d); }
// The friction (the same on the rails and on the nose's faces) above which
// the nose would lift the frame's edge instead of sliding the module: where
// NoseLift reaches half the module's weight. NoseLift grows with the
// friction, so it is found by halving.
inline double LiftLimitFriction(const LocatingDims& d = {}) {
  LocatingDims t = d;
  double lo = 0.0, hi = 10.0;
  for (int i = 0; i < 60; ++i) {
    t.friction = (lo + hi) / 2.0;
    (NoseLift(t) < ModuleWeight() / 2.0 ? lo : hi) = t.friction;
  }
  return lo;
}
// The thrust along the nose's axis, an upper figure: wedged between the two
// slots, the rail's side is taken to push back as hard as the frame's, so
// the lift twice. Not a computed force.
inline double NoseThrust(const LocatingDims& d = {}) { return 2.0 * NoseLift(d); }

}  // namespace cell::bay

#endif  // BAY_LOCATING_H_
