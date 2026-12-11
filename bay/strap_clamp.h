// Task 265: the strap's clamp on a rail, as the force its tightened bolt puts
// on the rail through the strap (bay/shared_rail_physics_test.cc's
// StrapClamp cases; bay/sources.md, "Holding the tube").
//
// The bolt's preload is F = T / (K d): 84 N m on an M12 (d = 12 mm; task 510,
// docs/rover-cell-strap-hold/; 17.6 N m on an M8, 11.0 kN, before) with the
// nut factor K = 0.20 of a zinc-plated steel bolt (Shigley's Mechanical
// Engineering Design, table 8-15) is 35.0 kN, 72% of an 8.8 M12's 48.9 kN
// proof load (ISO 898-1: 580 MPa on 84.3 mm2). The bolt draws the strap's
// two ears together, so each half of the strap leaves the ears at tension F.
// The strap is a band 80 x 3.0 of no stiffness and no mass: from the ears it
// lies on the tube (radius R + t/2 at its mid-thickness) up each side to the
// point where it leaves the tube on the line to its pin, and runs straight
// to the pin in the webs' notches. As the ears close the band slides round
// the tube towards them on both sides, so friction (the capstan, mu the
// scene's 0.61) leaves the tension at each pin T_i = F exp(-mu theta_i),
// theta_i the angle that side wraps. The ears sit where the two halves, of
// equal length, meet; the bolt's play in its 13.0 hole (0.5 either way) moves
// that meeting point along the band by `offset` (shortening the +X half's
// wrap) and the line of the clamp along the tube by the same. Everything is
// computed from the rail's pose at each step: a rail turned or shifted on
// its saddle changes the legs' lines, the wraps and so the two tensions.
// The rail gets T_i at each pin along its leg; the band's pressure on the
// tube acts on the tube, which is held. Left out: the strap's stretch and
// bending, its friction on the tube once the ears stop (the tensions are held
// as they were reached), the ears' own bending, the bolt's thread friction
// and the tool's reaction, and a strap pressed on the tube's sides above its
// equator (the legs leave the tube at or below it in every pose here).

#ifndef BAY_STRAP_CLAMP_H_
#define BAY_STRAP_CLAMP_H_

#include <algorithm>
#include <array>
#include <cmath>

#include <Eigen/Core>

#include "bay/bay_hardware.h"

namespace cell::bay::strap_clamp {

inline constexpr double kNutFactor = 0.20;  // zinc-plated steel, Shigley
inline constexpr double kPreload =
    kStrapBoltTorque / (kNutFactor * kStrapBoltDiameter);  // 35,000 N
// The lowest published single shear of a 1/4 in steel lockbolt: 3,050 lbf,
// HuckBolt C6L carbon steel (the BobTail catalogue's 1/4 in rows are higher).
inline constexpr double kPinShearRating = 3050.0 * 4.448222;  // 13,567 N

// The band's line in a rail's frame: each leg's pin at the webs' lower edge,
// on the strap's mid-thickness.
inline constexpr double kBandRadius = kTubeRadius + kStrapThickness / 2.0;
inline constexpr double kPinZ = kRailTopHeight - kRailDepth;

struct Load {
  std::array<Eigen::Vector3d, 2> point, force;  // world; [0] -X, [1] +X
  std::array<double, 2> tension{}, wrap{};
};

// The clamp's pull on a rail at `pos`, `rot` (its frame in the tube's, the
// tube's axis on Y through the origin), bolt force `f`, the bolt's offset in
// its hole `offset` (m), band friction `mu`.
inline Load PinLoads(const Eigen::Vector3d& pos, const Eigen::Matrix3d& rot,
                     double f, double offset, double mu) {
  Load out;
  const double r = kBandRadius;
  std::array<double, 2> beta{}, leg{};
  for (int i = 0; i < 2; ++i) {
    const double s = i == 0 ? -1.0 : 1.0;
    const Eigen::Vector3d p =
        pos + rot * Eigen::Vector3d(s * kBandRadius, offset, kPinZ);
    out.point[i] = p;
    const double d = std::max(std::hypot(p.x(), p.z()), r * (1.0 + 1e-9));
    const double alpha = std::atan2(p.z(), p.x());
    // The tangent point on the side below the pin.
    beta[i] = alpha + (i == 0 ? 1.0 : -1.0) * std::acos(r / d);
    leg[i] = std::sqrt(d * d - r * r);
  }
  // Wrap from the +X tangent down under the tube to the -X one.
  double total = beta[1] - beta[0];
  while (total <= 0.0) total += 2.0 * 3.14159265358979323846;
  out.wrap[1] = (total + (leg[0] - leg[1] - 2.0 * offset) / r) / 2.0;
  out.wrap[0] = total - out.wrap[1];
  for (int i = 0; i < 2; ++i) {
    out.tension[i] = f * std::exp(-mu * out.wrap[i]);
    const Eigen::Vector3d q(r * std::cos(beta[i]), out.point[i].y(),
                            r * std::sin(beta[i]));
    out.force[i] = out.tension[i] * (q - out.point[i]).normalized();
  }
  return out;
}

}  // namespace cell::bay::strap_clamp

#endif  // BAY_STRAP_CLAMP_H_
