// Task 486: the sun shrouds on the carriage; see shrouds.h.
#include "field_placement/shrouds.h"

#include <algorithm>
#include <cstdio>

#include "field_placement/placement_model.h"
#include "field_placement/rover_machine.h"

namespace cell::field_placement {
namespace {

struct Lim {
  const char* name;
  ShroudWhen when;
  double x0, x1, y0, y1, z0, z1;
};

// 441's J (shroud.py, `J`): y from the placed end's face at the hand-over,
// z from the carried axis at its near end. The cap, its plates and posts
// stand until the drive-off (after the scene ends) and the far wall stands
// up from the entry to release: in the scene, with the trough, always.
constexpr Lim kJoint[] = {
    {"J floor", ShroudWhen::kAlways, -0.40, 0.65, 0.16, 0.90, -0.62, -0.60},
    {"J aisle wall", ShroudWhen::kAlways, 0.63, 0.65, 0.16, 0.90, -0.60, 0.074},
    {"J end wall -y, aisle half", ShroudWhen::kAlways, 0.120, 0.65, 0.16, 0.18, -0.60, 0.074},
    {"J end wall -y, below the tubes", ShroudWhen::kAlways, -0.40, 0.65, 0.16, 0.18, -0.60, -0.46},
    {"J end wall +y, below the tube", ShroudWhen::kAlways, -0.40, 0.65, 0.88, 0.90, -0.60, -0.112},
    {"J end wall +y, aisle half", ShroudWhen::kAlways, 0.120, 0.65, 0.88, 0.90, -0.112, 0.074},
    {"J far wall", ShroudWhen::kAlways, -0.40, -0.38, 0.16, 0.90, -0.60, 0.074},
    {"J end wall -y, far half", ShroudWhen::kAlways, -0.40, -0.120, 0.16, 0.18, -0.46, 0.074},
    {"J end wall +y, far half", ShroudWhen::kAlways, -0.40, -0.120, 0.88, 0.90, -0.112, 0.074},
    {"J cap", ShroudWhen::kAlways, -0.40, 0.65, -0.179, 0.771, 0.240, 0.260},
    {"J slot plate, far side", ShroudWhen::kAlways, -0.40, -0.38, 0.175, 0.285, 0.074, 0.240},
    {"J slot plate, aisle side", ShroudWhen::kAlways, 0.63, 0.65, 0.175, 0.285, 0.074, 0.240},
    {"J cap post, far side", ShroudWhen::kAlways, -0.20, -0.14, 0.185, 0.265, -0.60, 0.240},
    {"J cap post, aisle side", ShroudWhen::kAlways, 0.14, 0.20, 0.185, 0.265, -0.60, 0.240},
    {"J skirt -y (P1)", ShroudWhen::kSkirt, -0.40, 0.65, -0.179, -0.169, 0.010, 0.240},
    {"J skirt far side (P1)", ShroudWhen::kSkirt, -0.40, -0.39, -0.179, 0.30, 0.010, 0.240},
    {"J skirt aisle side (P1)", ShroudWhen::kSkirt, 0.64, 0.65, -0.179, 0.30, 0.010, 0.240},
    {"J floor tray (P1)", ShroudWhen::kSkirt, -0.40, 0.65, -0.12, 0.16, -0.62, -0.60},
    {"J tray side, far (P1)", ShroudWhen::kSkirt, -0.40, -0.38, -0.12, 0.16, -0.60, 0.010},
    {"J tray side, aisle (P1)", ShroudWhen::kSkirt, 0.63, 0.65, -0.12, 0.16, -0.60, 0.010},
    {"J tray's end wall (P1)", ShroudWhen::kSkirt, -0.40, 0.65, -0.12, -0.10, -0.60, -0.372},
};
// 441's F (shroud.py, `far_parts`): y from the far point (over saddle B once
// seated), z from the carried axis there.
constexpr Lim kFar[] = {
    {"F aisle wall", ShroudWhen::kAlways, 0.38, 0.40, -0.25, 0.25, -0.075, 0.080},
    {"F far wall", ShroudWhen::kAlways, -0.65, -0.63, -0.25, 0.25, -0.075, 0.080},
    {"F floor ledge, far side", ShroudWhen::kAlways, -0.65, -0.185, -0.25, 0.25, -0.075, -0.055},
    {"F floor ledge, aisle side", ShroudWhen::kAlways, 0.185, 0.40, -0.25, 0.25, -0.075, -0.055},
    {"F roof rail, far side", ShroudWhen::kAlways, -0.65, -0.61, -0.25, 0.25, 0.080, 0.088},
    {"F roof rail, aisle side", ShroudWhen::kAlways, 0.36, 0.40, -0.25, 0.25, 0.080, 0.088},
    {"F boom and slide rail", ShroudWhen::kAlways, 0.42, 0.50, -2.6, 1.10, -0.10, -0.02},
};

// The carried axis at the near end and at the far point over the carriage,
// as 441's frames have them at the hand-over (215 kN/m; the overhangs'
// droop): its mounting heights. A bay 441 did not run: the axis (0).
double NearAxisZ(const BayFigures& bay) {
  return bay.modules == 9 ? -0.0101 : bay.modules == 8 ? 0.0059 : 0.0;
}
double FarAxisZ(const BayFigures& bay) {
  return bay.modules == 9 ? -0.0078 : bay.modules == 8 ? -0.0165 : 0.0;
}

}  // namespace

std::vector<ShroudPart> ShroudParts(const BayFigures& bay) {
  std::vector<ShroudPart> out;
  const double near = -bay.SpanCentre() - kShroudGap, zn = NearAxisZ(bay);
  for (const Lim& l : kJoint)
    out.push_back(
        {l.name, 'J', l.when, {l.x0, near + l.y0, zn + l.z0}, {l.x1, near + l.y1, zn + l.z1}});
  const double far = bay.length - bay.SpanCentre() - kSaddleBeforeEnd, zf = FarAxisZ(bay);
  for (const Lim& l : kFar)
    out.push_back(
        {l.name, 'F', l.when, {l.x0, far + l.y0, zf + l.z0}, {l.x1, far + l.y1, zf + l.z1}});
  return out;
}

ShroudMass ShroudMassOf(char shroud, const BayFigures& bay) {
  ShroudMass s;
  s.mass = shroud == 'J' ? Rover().shroud_joint_mass : Rover().shroud_far_mass;
  // Weights: each part's largest face (its sheet or its boom's side).
  std::vector<std::pair<double, ShroudPart>> parts;
  double total = 0;
  for (const ShroudPart& p : ShroudParts(bay)) {
    if (p.shroud != shroud) continue;
    double d[3] = {p.hi.x - p.lo.x, p.hi.y - p.lo.y, p.hi.z - p.lo.z};
    std::sort(d, d + 3);
    parts.push_back({d[1] * d[2], p});
    total += d[1] * d[2];
  }
  for (const auto& [w, p] : parts) {
    const double m = s.mass * w / total;
    const Vec3 c = 0.5 * (p.lo + p.hi), h = 0.5 * (p.hi - p.lo);
    s.centre = s.centre + (m / s.mass) * c;
    // The box's own inertia and its parallel axis about the carriage's origin.
    s.pitch += m * ((h.y * h.y + h.z * h.z) / 3.0 + c.y * c.y + c.z * c.z);
    s.roll += m * ((h.x * h.x + h.z * h.z) / 3.0 + c.x * c.x + c.z * c.z);
    s.yaw += m * ((h.x * h.x + h.y * h.y) / 3.0 + c.x * c.x + c.y * c.y);
  }
  return s;
}

ShroudMass ShroudsMass(const BayFigures& bay) {
  const ShroudMass j = ShroudMassOf('J', bay), f = ShroudMassOf('F', bay);
  ShroudMass s;
  s.mass = j.mass + f.mass;
  s.centre = (1.0 / s.mass) * (j.mass * j.centre + f.mass * f.centre);
  s.pitch = j.pitch + f.pitch;
  s.roll = j.roll + f.roll;
  s.yaw = j.yaw + f.yaw;
  return s;
}

std::string ShroudsXml(const BayFigures& bay) {
  std::string xml;
  for (const char k : {'J', 'F'}) {
    const ShroudMass s = ShroudMassOf(k, bay);
    // About its own centre: the origin's inertia less the parallel axis.
    const Vec3 c = s.centre;
    const double ix = std::max(0.01, s.pitch - s.mass * (c.y * c.y + c.z * c.z));
    const double iy = std::max(0.01, s.roll - s.mass * (c.x * c.x + c.z * c.z));
    const double iz = std::max(0.01, s.yaw - s.mass * (c.x * c.x + c.y * c.y));
    char line[400];
    // gravcomp as the carriages' (the scene compensates the carriage's weight).
    std::snprintf(
        line, sizeof(line),
        "<body name=\"shroud_%c\" pos=\"%.6f %.6f %.6f\" gravcomp=\"1\">\n"
        "<inertial pos=\"0 0 0\" mass=\"%.3f\" diaginertia=\"%.4f %.4f %.4f\"/>\n</body>\n",
        k == 'J' ? 'j' : 'f', c.x, c.y, c.z, s.mass, ix, iy, iz);
    xml += line;
  }
  return xml;
}

}  // namespace cell::field_placement
