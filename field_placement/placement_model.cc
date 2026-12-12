// The placement scene as MuJoCo XML; see placement_model.h.
#include "field_placement/placement_model.h"

#include <algorithm>
#include <array>
#include <atomic>
#include <cmath>
#include <cstdarg>
#include <cstdio>
#include <string>
#include <vector>

#include "field_placement/joint_model.h"
#include "field_placement/placement_math.h"
#include "field_placement/placement_visual.h"
#include "field_placement/row_drive.h"
#include "field_placement/shrouds.h"

namespace cell::field_placement {
namespace {

constexpr double kGravity = 9.81;
constexpr double kStructuralZeta = 0.02;  // bay bending (ours)
// The cradles' axes' moving masses (ours; axis 0, the drive, is the wheels).
constexpr double kCarriageMass[kAxes] = {kWheelMass, 50, 50, 10, 10, 10};
// Everything above the tyres: the body, the masts' tops, the carriage, the bay.
// Task 486: the shrouds on the carriage (zero when off), cached a thread.
std::atomic<bool> g_shrouds{true};
ShroudMass CarriedShrouds(const BayFigures& bay) {
  if (!g_shrouds.load()) return {};
  thread_local std::vector<std::pair<std::array<double, 3>, ShroudMass>> cache;
  const std::array<double, 3> key{bay.length, bay.CgOffset(), static_cast<double>(bay.modules)};
  for (const auto& [k, v] : cache)
    if (k == key) return v;
  cache.push_back({key, ShroudsMass(bay)});
  return cache.back().second;
}
double AboveTyres(const BayFigures& bay) {
  double m = Rover().mass + kMastTopMass + bay.mass + CarriedShrouds(bay).mass;
  for (int a = 1; a < kAxes; ++a) m += kCarriageMass[a];
  return m;
}

std::string Fmt(const char* format, ...) {
  va_list args;
  va_start(args, format);
  va_list copy;
  va_copy(copy, args);
  const int n = std::vsnprintf(nullptr, 0, format, copy);
  va_end(copy);
  std::vector<char> buffer(static_cast<size_t>(n) + 1);
  std::vsnprintf(buffer.data(), buffer.size(), format, args);
  va_end(args);
  return std::string(buffer.data(), static_cast<size_t>(n));
}

std::string QuatText(const Mat3& m) {
  const auto q = ToQuat(m);
  return Fmt("%.12f %.12f %.12f %.12f", q[0], q[1], q[2], q[3]);
}

// A link of a bay: mass and inertia of `length` metres whose centre is at
// local y = centre, the CG 0.103 m above the axis.
std::string LinkInertial(const BayFigures& bay, double centre, double length) {
  const double m = bay.MassPerMetre() * length;
  const double bend = m * length * length / 12.0;
  const double roll = bay.roll_inertia_per_m * length;
  return Fmt("<inertial pos=\"0 %.6f %.4f\" mass=\"%.4f\" diaginertia=\"%.4f %.4f %.4f\"/>\n",
             centre, bay.cg_height, m, bend, roll, bend + roll);
}

// Pitch and yaw hinges with the bending spring of `span` metres of tube.
std::string BendHinges(const BayFigures& bay, const std::string& name, double span) {
  const double k = bay.ei / span;
  const double omega = 2.0 * 3.14159265358979 * 6.4;
  const double c = 2.0 * kStructuralZeta * k / omega;
  return Fmt(
      "<joint name=\"%s_p\" type=\"hinge\" axis=\"1 0 0\" stiffness=\"%.1f\" damping=\"%.2f\"/>\n"
      "<joint name=\"%s_w\" type=\"hinge\" axis=\"0 0 1\" stiffness=\"%.1f\" damping=\"%.2f\"/>\n",
      name.c_str(), k, c, name.c_str(), k, c);
}

// Run 117: an axial element of the chain, a slide along the tube with EA
// over `length` and zeta kAxialZeta on the element's `mass`.
std::string AxialSlide(const std::string& name, double length, double mass) {
  const double k = kTubeEA / length;
  return Fmt(
      "<joint name=\"%s\" type=\"slide\" axis=\"0 1 0\" stiffness=\"%.1f\" "
      "damping=\"%.2f\"/>\n",
      name.c_str(), k, 2.0 * kAxialZeta * std::sqrt(k * mass));
}

std::string Tube(const std::string& name, double y0, double y1) {
  return Fmt(
      "<geom name=\"%s\" type=\"cylinder\" size=\"%.4f %.5f\" pos=\"0 %.5f 0\" "
      "zaxis=\"0 1 0\" mass=\"0\" contype=\"8\" conaffinity=\"4\" friction=\"0.3 0.005 0.0001\" "
      "solref=\"0.002 1\"/>\n",
      name.c_str(), kTubeRadius, (y1 - y0) / 2.0, (y0 + y1) / 2.0);
}

// A 90 deg V-block whose seat holds a tube's axis at `seat` (world).
// Task 414: a pile's plumb along the row (lean about X), across it (about Y)
// and its twist (about Z) turn the saddle about its seat (rad; zero: the
// saddle as before, the same text).
std::string Saddle(const std::string& name, Vec3 seat, double lean_along = 0,
                   double lean_across = 0, double twist = 0) {
  std::string xml = Fmt("<site name=\"%s\" pos=\"%.6f %.6f %.6f\" size=\"0.01\"/>\n", name.c_str(),
                        seat.x, seat.y, seat.z);
  const double s = std::sqrt(0.5);
  const bool turned = lean_along != 0 || lean_across != 0 || twist != 0;
  const Mat3 rot = Rz(twist) * Ry(lean_across) * Rx(lean_along);
  for (int side = -1; side <= 1; side += 2) {
    // Contact point and the face's inward normal and upward direction.
    const Vec3 contact = seat + Vec3{side * kTubeRadius * s, 0, -kTubeRadius * s};
    const Vec3 normal{-side * s, 0, s};
    const Vec3 up{side * s, 0, s};
    const Vec3 centre = contact + 0.05 * up - 0.005 * normal;
    if (turned) {
      const Vec3 c = seat + rot * (centre - seat), x = rot * up, y = rot * Vec3{0, 1, 0};
      xml +=
          Fmt("<geom name=\"%s_%s\" type=\"box\" size=\"0.1 0.15 0.005\" pos=\"%.6f %.6f %.6f\" "
              "xyaxes=\"%.6f %.6f %.6f %.6f %.6f %.6f\" contype=\"4\" conaffinity=\"8\" "
              "friction=\"0.3 0.005 0.0001\" solref=\"0.002 1\" rgba=\"0.5 0.5 0.5 1\"/>\n",
              name.c_str(), side < 0 ? "l" : "r", c.x, c.y, c.z, x.x, x.y, x.z, y.x, y.y, y.z);
      continue;
    }
    // Box axes: x along `up`, y along the row, z = x cross y = -normal.
    xml +=
        Fmt("<geom name=\"%s_%s\" type=\"box\" size=\"0.1 0.15 0.005\" pos=\"%.6f %.6f %.6f\" "
            "xyaxes=\"%.6f 0 %.6f 0 1 0\" contype=\"4\" conaffinity=\"8\" "
            "friction=\"0.3 0.005 0.0001\" solref=\"0.002 1\" rgba=\"0.5 0.5 0.5 1\"/>\n",
            name.c_str(), side < 0 ? "l" : "r", centre.x, centre.y, centre.z, up.x, up.z);
  }
  return xml;
}

}  // namespace

bool ShroudsOnCarriage() { return g_shrouds.load(); }
void SetShroudsOnCarriage(bool on) { g_shrouds.store(on); }

AxisServo ServoOf(int axis, const BayFigures& bay) {
  const double l = HoldHalfSpan();
  const double lever = 2.0 * l * l;           // two cradles at +-l
  const double bay_turn = bay.TurnInertia();  // task 181: about the masts' midpoint
  const ShroudMass sh = CarriedShrouds(bay);  // task 486: the shrouds the carriage carries
  switch (axis) {
    case 0:
      return {4e6, 6e4, kDriveForce, AboveTyres(bay) + kWheelMass};
    case 1:
      return {4e6, 6e4, 6000, bay.mass + 130 + sh.mass};
    case 2:
      return {4e6, 6e4, 6000, bay.mass + 80 + sh.mass};
    case 3:
      return {4e6 * lever, 6e4 * lever, 3000 * 2 * l, bay_turn + sh.yaw};
    case 4:
      return {4e6 * lever, 6e4 * lever, 3000 * 2 * l, bay_turn + sh.pitch};
    default:
      return {2e5, 4e3, 1500, bay.roll_inertia_per_m * bay.length + bay.mass * 0.0106 + sh.roll};
  }
}

double DriveAccel(const BayFigures& bay) {
  return std::min(Rover().accel_travel, 0.5 * kDriveForce / ServoOf(0, bay).inertia);
}

double HeldAlongMass(const BayFigures& bay) { return AboveTyres(bay) - Rover().mass; }

Vec3 GroundGravity(const ModelSettings& settings) {
  // The ground z = a x + b y in a level frame (a the cross slope, rising to
  // +X; b the grade, rising to +Y, so -grade): its normal n, the row's
  // direction ey on it, ex = ey x n; up (0, 0, 1) in that frame.
  if (settings.cross == 0 && settings.grade == 0)
    return {0, 0, -kGravity};  // flat: as before, bit for bit
  const double a = settings.cross, b = -settings.grade;
  const double nn = std::sqrt(1 + a * a + b * b), yn = std::sqrt(1 + b * b);
  const Vec3 n{-a / nn, -b / nn, 1 / nn}, ey{0, 1 / yn, b / yn};
  const Vec3 ex{ey.y * n.z - ey.z * n.y, ey.z * n.x - ey.x * n.z, ey.x * n.y - ey.y * n.x};
  return {-kGravity * ex.z, -kGravity * ey.z, -kGravity * n.z};
}

double DriveGradeForce(const ModelSettings& settings) {
  // The mass that gravity loads: the drive's whole mass but the cradles'
  // carriages, which the scene compensates (gravcomp; 130 kg, 187 N on 15 %:
  // counted, it left the entry's braking short and the rover 41 mm past its
  // stop, 9 modules, draw 47).
  const double mass = Rover().mass + kMastTopMass + settings.bay.mass + kWheelMass;
  return -mass * GroundGravity(settings).y;  // what holds it still
}

int EntryHeading(const ModelSettings& settings) {
  if (settings.heading != 0) return settings.heading > 0 ? 1 : -1;
  return settings.bay.NearOverhang() > settings.bay.FarOverhang() + 1e-6 ? -1 : 1;
}

double ArrivalGripHeight(const Draw& draw, const ModelSettings& settings) {
  // Task 181: the far (neck) end's reach from the masts' midpoint.
  const BayFigures& bay = settings.bay;
  return settings.pile_top + kSeatAboveTop + kArrivalRise +
         std::max(0.0, -std::sin(draw.pitch) * (bay.length / 2.0 + bay.CgOffset()));
}

std::string PlacementXml(const Draw& draw, const ModelSettings& settings) {
  const BayFigures& bay = settings.bay;
  bay.Check();
  const double bay_length = bay.length;
  const double mass_per_metre = bay.MassPerMetre();
  // Task 254: plumb piles on sloped ground (ModelSettings::grade, cross).
  const Vec3 gravity = GroundGravity(settings);
  const double seat_z = (settings.pile_top + kSeatAboveTop) * -gravity.z / kGravity;
  const double c = settings.clearance;
  const double w = settings.lead_in;
  std::string xml =
      "<mujoco model=\"placement\">\n" +
      Fmt("<option timestep=\"%.6f\" integrator=\"implicitfast\" cone=\"elliptic\" gravity=\"%.9f %.9f %.9f\"/>\n",
          settings.axial_chain ? settings.timestep : 0.0005, gravity.x, gravity.y, gravity.z) +
      "<compiler angle=\"radian\" autolimits=\"true\"/>\n"
      "<size memory=\"20M\"/>\n" +
      (settings.visual ? VisualHeadXml() : "") + "<asset>" + NeckAssetXml("leadin", c, w) +
      (settings.visual ? VisualAssetXml() : "") + "</asset>\n<worldbody>\n";
  // Task 189: what only the picture needs (placement_visual.h), at `origin`
  // metres from a bay's plain end, its part in [lo, hi).
  auto shown = [&](double tube_end, bool neck, double origin, double lo, double hi) {
    return settings.visual ? BayVisualXml(bay, tube_end, neck, origin, lo, hi) : std::string();
  };

  // Saddles. Task 418: the new bay's far end (pile B 0.5 m before it) stands
  // kNeckLength nearer when its neck leads (seated, the neck is in the
  // placed end, whose mouth is at Y = 0); the next bay's pile one spacing
  // beyond pile B unless this is the row's last bay (a C16 obstacle).
  const double far_end = bay_length - (bay.neck_leads ? kNeckLength : 0.0);
  const Vec3 seat_a{draw.pile_a_x, -kSaddleBeforeEnd + draw.pile_a_y, seat_z + draw.pile_a_z};
  const Vec3 seat_b{draw.pile_b_x, far_end - kSaddleBeforeEnd + draw.pile_b_y,
                    seat_z + draw.pile_b_z};
  xml += (settings.on_drive ? std::string()
                            : Saddle("saddle_a", seat_a, draw.pile_a_lean_along,
                                     draw.pile_a_lean_across, draw.pile_a_twist)) +
         Saddle("saddle_b", seat_b, draw.pile_b_lean_along, draw.pile_b_lean_across,
                draw.pile_b_twist);
  if (!settings.row_end)
    xml += Fmt("<site name=\"pile_c\" pos=\"0 %.6f %.6f\" size=\"0.01\"/>\n",
               seat_b.y - draw.pile_b_y + bay_length, seat_z);
  if (settings.visual) xml += WorldVisualXml(seat_a, seat_b, kSeatAboveTop);
  // Task 418: the first bay beside the drive goes onto its adapter (row_drive.h), not a placed bay.
  if (settings.on_drive) xml += DriveXml(draw, settings, seat_z);

  // The placed bay: straight from its plain end through saddle A's seat.
  // Task 254: a crest (or a dip) at pile A drops (raises) the plain end.
  const double crest_slope = std::tan(settings.crest_deg * 3.14159265358979 / 180.0);
  const double crest = crest_slope * (bay_length - kSaddleBeforeEnd);
  if (settings.on_drive) {
  } else if (settings.row_support) {
    // Task 305: the row's support. The previous bay's neck end, 0.5 m from
    // its own pile (prev_x, prev_z) to the joint, hinged on that pile; the
    // rest of the previous bay (a span of the pile spacing, pinned at its far
    // pile) is the hinge's spring, 3EI/S, whose zero is the span's end slope
    // under its own weight, wS^3/(24EI) up, on the chord from its far pile
    // (on the ground's line behind pile A, no error) to this one. The placed
    // bay's plain end is joined to it at the joint (ModelSettings::joint_k).
    const double s_prev = bay_length;  // pile spacing: one pile a bay
    const Vec3 pile{draw.prev_x, -bay_length - kSaddleBeforeEnd,
                    seat_z + draw.prev_z - crest_slope * bay_length};
    const Vec3 line = seat_a - pile;
    const double yaw = -std::atan2(line.x, line.y);
    const double pitch = std::atan2(line.z, std::hypot(line.x, line.y));
    const double prev_chord = std::atan2(draw.prev_z + crest_slope * s_prev, s_prev);
    const double sag = bay.MassPerMetre() * -gravity.z * s_prev * s_prev * s_prev / (24.0 * bay.ei);
    xml += Fmt("<body name=\"prev_end\" pos=\"%.6f %.6f %.6f\" quat=\"%s\">\n", pile.x, pile.y,
               pile.z, QuatText(Rz(yaw) * Rx(pitch) * Ry(draw.neck_roll)).c_str());
    xml += Fmt(
        "<joint name=\"prev_pile_p\" type=\"hinge\" axis=\"1 0 0\" stiffness=\"%.1f\" springref=\"%.9f\" "
        "damping=\"2000\"/>\n<joint name=\"prev_pile_w\" type=\"hinge\" axis=\"0 0 1\" damping=\"2000\"/>\n",
        3.0 * bay.ei / s_prev, prev_chord - pitch + sag);
    xml += LinkInertial(bay, kSaddleBeforeEnd / 2.0, kSaddleBeforeEnd);
    // At the joint the chain's bending hinge (EI over half the neck end and
    // half the first link, as BendHinges) in series with the joint's spring.
    const double k_bend = bay.ei / ((kSaddleBeforeEnd + (bay_length - 1.0) / kPlacedLinks) / 2.0);
    const double k_joint =
        settings.joint_k > 0 ? 1.0 / (1.0 / k_bend + 1.0 / settings.joint_k) : k_bend;
    xml += Fmt("<body name=\"placed0\" pos=\"0 %.6f 0\">\n", kSaddleBeforeEnd);
    xml += Fmt(
        "<joint name=\"row_joint_p\" type=\"hinge\" axis=\"1 0 0\" stiffness=\"%.1f\" damping=\"2000\"/>\n",
        k_joint);
  } else {
    const Vec3 plain{draw.prev_x, -bay_length, seat_z + draw.prev_z - crest};
    const Vec3 line = seat_a - plain;
    const double yaw = -std::atan2(line.x, line.y);
    const double pitch = std::atan2(line.z, std::hypot(line.x, line.y));
    const Mat3 placed_rot = Rz(yaw) * Rx(pitch) * Ry(draw.neck_roll);
    // Pinned (k = 0) to clamped: k = u/(1-u) * 3EI/L (u = end_fixity < 1).
    const double u = std::fmin(draw.end_fixity, 0.98);
    const double k_end = u / (1.0 - u) * 3.0 * bay.ei / (bay_length - kSaddleBeforeEnd);
    xml += Fmt("<body name=\"placed0\" pos=\"%.6f %.6f %.6f\" quat=\"%s\">\n", plain.x, plain.y,
               plain.z, QuatText(placed_rot).c_str());
    xml +=
        Fmt("<joint name=\"placed_end_p\" type=\"hinge\" axis=\"1 0 0\" stiffness=\"%.1f\" "
            "damping=\"2000\"/>\n<joint name=\"placed_end_w\" type=\"hinge\" axis=\"0 0 1\" "
            "damping=\"2000\"/>\n",
            k_end);
  }
  const double first = (bay_length - 1.0) / kPlacedLinks;
  const bool chain = settings.axial_chain;
  for (int i = 0; i < kPlacedLinks && !settings.on_drive; ++i) {
    if (i > 0) {
      xml += Fmt("<body name=\"placed%d\" pos=\"0 %.6f 0\">\n", i, first);
      xml += BendHinges(bay, Fmt("placed%d", i), first);
    }
    if (chain) xml += AxialSlide(Fmt("placed%d_axial", i), first, mass_per_metre * first);
    xml += LinkInertial(bay, first / 2.0, first);
    xml += shown(bay_length, false, i * first, i * first, (i + 1) * first);
  }
  // Last link, 1.0 m: saddle A 0.5 m from its end, then the neck (task 418:
  // or, when the new bay's neck leads, the placed bay's plain end, its face
  // at the link's end and its bore open toward the new bay).
  if (!settings.on_drive) {
    xml += Fmt("<body name=\"placed_end\" pos=\"0 %.6f 0\">\n", first);
    xml += BendHinges(bay, "placed_last", (first + 1.0) / 2.0);
    if (chain) {
      xml += AxialSlide("placed_axial", 1.0, mass_per_metre * 1.0);
    } else {
      // The placed bay's axial compliance: EA from its plain end to the joint.
      const double k = kTubeEA / (bay_length - 0.5);
      xml +=
          Fmt("<joint name=\"placed_axial\" type=\"slide\" axis=\"0 1 0\" stiffness=\"%.1f\" "
              "damping=\"%.1f\"/>\n",
              k, 2.0 * kAxialZeta * std::sqrt(k * mass_per_metre));
    }
    xml += LinkInertial(bay, 0.5, 1.0);
    xml += shown(bay_length, false, bay_length - 1.0, bay_length - 1.0, bay_length);
    xml += Tube("placed_tube", 0.2, 0.8);
    if (bay.neck_leads) {
      xml += "<body name=\"placed_plain\" pos=\"0 1.0 0\" quat=\"0 0 0 1\">\n" +
             BoreGeomsXml("bore", 0.0, "contype=\"2\" conaffinity=\"1\"") +
             "<site name=\"end_face\" pos=\"0 0 0\" size=\"0.005\"/>\n</body>\n";
      xml += "<site name=\"target\" pos=\"0 1.0 0\" size=\"0.005\"/>\n";
    } else {
      xml += NeckGeomsXml("placed", 1.0, c, w, "leadin", "contype=\"1\" conaffinity=\"2\"");
      xml += "<site name=\"shoulder\" pos=\"0 1.0 0\" size=\"0.005\"/>\n";
      xml += Fmt("<site name=\"neck_tip\" pos=\"0 %.4f 0\" size=\"0.005\"/>\n", 1.0 + kNeckLength);
      xml += Fmt("<site name=\"target\" pos=\"0 %.4f 0\" size=\"0.005\"/>\n", 1.0 + kNeckLength);
    }
    xml += "</body>\n";
    for (int i = 0; i < kPlacedLinks; ++i) xml += "</body>\n";
    if (settings.row_support) xml += "</body>\n";  // task 305: the previous bay's end
  }

  // The rover (see the header): the bay's centre over its origin.
  const RoverMachine& rover = Rover();
  const double l = HoldHalfSpan();
  const Mat3 rover_rot = Rz(draw.heading) * Rx(draw.pitch);
  // Task 181: the rover's centre (the masts' midpoint) over the bay's span
  // centre, SpanCentre() from its plain end.
  // Task 418: the placed end's leading point (its neck's tip, or the mouth
  // of its bore when the new bay's neck leads) is the gap's origin.
  const double centre_y =
      (bay.neck_leads ? 0.0 : kNeckLength) + kArrivalGap + bay.SpanCentre() +
      (settings.on_drive && settings.sense_mouth ? draw.pile_a_y : 0.0);  // task 464, R5
  const double grip_h = ArrivalGripHeight(draw, settings);
  // Task 236: the stop counts the rover's pitch (its inclinometer's): a pitch
  // p leans the grip, grip_h up, by grip_h sin p along the row (toward the
  // placed neck when p > 0: up to 34 mm at 1.1 deg, which 162's gap budget,
  // 0.16 m less the 0.10 m stop error, did not count); the rover stops that
  // much farther back, so that the bay's end is where the stop error puts it.
  const Vec3 rover_pos{
      draw.rover_x,
      centre_y + draw.rover_y + grip_h * std::sin(draw.pitch) * std::cos(draw.heading), 0.0};
  const double above = AboveTyres(bay);
  const double k_tyre = settings.tyre_stiffness, zeta = settings.tyre_zeta;
  const double half_track = rover.track / 2.0, half_base = rover.wheelbase / 2.0;
  const double body_h = rover.height - rover.ground_clearance;
  const double body_cg = rover.ground_clearance + body_h / 2.0;
  const double m_body = rover.mass;
  const double box_pitch = m_body * (rover.length * rover.length + body_h * body_h) / 12.0;
  const double box_roll = m_body * (rover.width * rover.width + body_h * body_h) / 12.0;
  const double box_yaw = m_body * (rover.length * rover.length + rover.width * rover.width) / 12.0;
  const double held = above - m_body;  // the masts' tops, the carriage and the bay
  const double bay_turn = bay.TurnInertia();
  const double held_h = grip_h + bay.cg_height;
  // Inertias about the tyres' ground pivot, for the springs' damping.
  const double i_roll = box_roll + m_body * body_cg * body_cg + held * held_h * held_h +
                        bay.roll_inertia_per_m * bay_length;
  const double i_pitch = box_pitch + m_body * body_cg * body_cg + held * held_h * held_h + bay_turn;
  const double i_yaw = box_yaw + bay_turn;
  struct Spring {
    const char* name;
    const char* type;
    const char* axis;
    double k, inertia;
  };
  const double k_side = 4 * kTyreLateralRatio * k_tyre, k_along = 4 * kTyreAlongRatio * k_tyre;
  const Spring tyres[] = {
      {"tyre_x", "slide", "1 0 0", k_side, above},
      {"tyre_y", "slide", "0 1 0", k_along, above},
      {"tyre_z", "slide", "0 0 1", 4 * k_tyre, above},
      {"tyre_yaw", "hinge", "0 0 1",
       k_side * half_base * half_base + k_along * half_track * half_track, i_yaw},
      {"tyre_roll", "hinge", "0 1 0", 4 * k_tyre * half_track * half_track, i_roll},
      {"tyre_pitch", "hinge", "1 0 0", 4 * k_tyre * half_base * half_base, i_pitch}};
  xml += Fmt("<body name=\"drive\" pos=\"%.6f %.6f 0\" quat=\"%s\">\n", rover_pos.x, rover_pos.y,
             QuatText(rover_rot).c_str());
  // Task 215: the entry's joints about the drive (applied in order: across,
  // along, then the turn about the moved centre).
  if (settings.entry_joints) xml += "<joint name=\"entry_x\" type=\"slide\" axis=\"1 0 0\"/>\n";
  xml += "<joint name=\"car_y\" type=\"slide\" axis=\"0 1 0\"/>\n";
  if (settings.entry_joints) xml += "<joint name=\"entry_yaw\" type=\"hinge\" axis=\"0 0 1\"/>\n";
  xml +=
      Fmt("<inertial pos=\"0 0 0.3\" mass=\"%.1f\" diaginertia=\"10 10 10\"/>\n"
          "<body name=\"rover\">\n",
          kWheelMass);
  if (settings.visual) xml += RoverWheelsXml();
  for (const Spring& sp : tyres) {
    const bool z = std::string(sp.name) == "tyre_z";
    xml +=
        Fmt("<joint name=\"%s\" type=\"%s\" axis=\"%s\" stiffness=\"%.1f\"%s damping=\"%.1f\"/>\n",
            sp.name, sp.type, sp.axis, sp.k,
            z ? Fmt(" springref=\"%.6f\"", above * -gravity.z / sp.k).c_str() : "",
            2 * zeta * std::sqrt(sp.k * sp.inertia));
  }
  xml += Fmt("<inertial pos=\"0 0 %.3f\" mass=\"%.1f\" diaginertia=\"%.0f %.0f %.0f\"/>\n", body_cg,
             m_body, box_pitch, box_roll, box_yaw);
  if (settings.visual) xml += RoverBodyXml();
  // The masts' compliance at the cradles' height (158, 160), then the axes.
  const double k_mast_x = 2 * settings.mast_lateral_k,
               k_mast_yaw = 2 * settings.mast_lateral_k * l * l;
  xml += Fmt("<body name=\"mast\" pos=\"0 0 %.6f\">\n", grip_h);
  xml += Fmt(
      "<joint name=\"mast_x\" type=\"slide\" axis=\"1 0 0\" stiffness=\"%.1f\" damping=\"%.1f\"/>\n"
      "<joint name=\"mast_y\" type=\"slide\" axis=\"0 1 0\" stiffness=\"%.1f\" damping=\"%.1f\"/>\n"
      "<joint name=\"mast_yaw\" type=\"hinge\" axis=\"0 0 1\" stiffness=\"%.1f\" damping=\"%.1f\"/>\n"
      "<inertial pos=\"0 0 0\" mass=\"%.1f\" diaginertia=\"1 1 1\"/>\n",
      k_mast_x, 2 * settings.mast_lateral_zeta * std::sqrt(k_mast_x * held), kMastAlongK,
      2 * kMastZeta * std::sqrt(kMastAlongK * held), k_mast_yaw,
      2 * settings.mast_lateral_zeta * std::sqrt(k_mast_yaw * bay_turn), kMastTopMass);
  const char* names[kAxes] = {"car_y", "car_x", "car_z", "car_yaw", "car_pitch", "car_roll"};
  const char* types[kAxes] = {"slide", "slide", "slide", "hinge", "hinge", "hinge"};
  const char* axes[kAxes] = {"0 1 0", "1 0 0", "0 0 1", "0 0 1", "1 0 0", "0 1 0"};
  for (int a = 1; a < kAxes; ++a) {
    xml +=
        Fmt("<body name=\"%s\" gravcomp=\"1\">\n<joint name=\"%s\" "
            "type=\"%s\" axis=\"%s\" range=\"-1 1\" limited=\"false\"/>\n"
            "<inertial pos=\"0 0 0\" mass=\"%.1f\" diaginertia=\"1 1 1\"/>\n",
            names[a], names[a], types[a], axes[a], kCarriageMass[a]);
  }
  xml += "<site name=\"car_site\" pos=\"0 0 0\" size=\"0.01\"/>\n";
  if (ShroudsOnCarriage()) xml += ShroudsXml(bay);  // task 486
  if (settings.visual) xml += CradlesXml();
  for (int a = 1; a < kAxes; ++a) xml += "</body>\n";
  xml += "</body>\n</body>\n</body>\n";

  // The new bay: its span's frame at the grip's place, then free.
  const Vec3 grip = rover_pos + rover_rot * Vec3{0, 0, grip_h};
  xml += Fmt("<body name=\"bay\" pos=\"%.6f %.6f %.6f\" quat=\"%s\">\n", grip.x, grip.y, grip.z,
             QuatText(rover_rot).c_str());
  xml +=
      "<joint name=\"bay_x\" type=\"slide\" axis=\"1 0 0\"/>\n"
      "<joint name=\"bay_y\" type=\"slide\" axis=\"0 1 0\"/>\n"
      "<joint name=\"bay_z\" type=\"slide\" axis=\"0 0 1\"/>\n"
      "<joint name=\"bay_yaw\" type=\"hinge\" axis=\"0 0 1\"/>\n"
      "<joint name=\"bay_pitch\" type=\"hinge\" axis=\"1 0 0\"/>\n"
      "<joint name=\"bay_roll\" type=\"hinge\" axis=\"0 1 0\"/>\n";
  xml += LinkInertial(bay, 0.0, 2.0 * l);
  // Task 236: the entry's rate gyro at the grip (entry_sway.h), the masts' midpoint.
  if (settings.entry_joints) xml += "<site name=\"grip_imu\" pos=\"0 0 0\" size=\"0.005\"/>\n";
  // The new bay's tube ends at its shoulder, its neck 0.1 m beyond.
  const double span_centre = bay.SpanCentre(), tube_end = bay_length - kNeckLength;
  xml += shown(tube_end, true, span_centre, span_centre - l, span_centre + l);
  for (int side = -1; side <= 1; side += 2) {
    // Task 181: each overhang its own length (1.876 and 3.020 m for the
    // 8-module bay at hold_2/hold_6; 3.020 both for the 9-module bay).
    const double overhang = side < 0 ? bay.NearOverhang() : bay.FarOverhang();
    const double link = overhang / kOverhangLinks;
    const std::string tag = side < 0 ? "near" : "far";
    const int split = chain && side < 0 ? std::max(1, settings.axial_split) : 1;
    int open = 0;  // bodies to close
    for (int i = 0; i < kOverhangLinks; ++i) {
      xml += Fmt("<body name=\"%s%d\" pos=\"0 %.6f 0\">\n", tag.c_str(), i,
                 i == 0 ? side * l : side * link / split);
      ++open;
      // Hencky chain: a link's spring spans one link, the clamp's half of one.
      xml += BendHinges(bay, Fmt("%s%d", tag.c_str(), i), i == 0 ? link / 2.0 : link);
      if (chain) {
        // Run 117: the near link in `split` axial elements (the first here,
        // the rest as bodies on slides alone); the far overhang as one.
        if (side < 0) {
          const double e = link / split;
          for (int j = 0; j < split; ++j) {
            if (j > 0) {
              xml += Fmt("<body name=\"%s%d_%d\" pos=\"0 %.6f 0\">\n", tag.c_str(), i, j, -e);
              ++open;
            }
            xml += AxialSlide(Fmt("near%d_axial%d", i, j), e, mass_per_metre * e);
            xml += LinkInertial(bay, -e / 2.0, e);
            const double u = span_centre - l - (i * split + j) * e;
            xml += shown(tube_end, true, u, u - e, u);
          }
        } else if (i == 0) {
          xml += AxialSlide("far_axial", overhang, mass_per_metre * overhang);
        }
        if (side < 0) continue;
      }
      if (side < 0 && (i == 0 || i == kOverhangLinks - 1)) {
        // The near overhang's axial compliance, EA over its length, as two
        // springs in series: at its root and under its last link (the end's
        // mass that meets the shoulder first).
        const double k = 2.0 * kTubeEA / overhang;
        const double mass = mass_per_metre * (i == 0 ? overhang : link);
        xml +=
            Fmt("<joint name=\"near_axial%s\" type=\"slide\" axis=\"0 1 0\" stiffness=\"%.1f\" "
                "damping=\"%.1f\"/>\n",
                i == 0 ? "" : "_end", k, 2.0 * kAxialZeta * std::sqrt(k * mass));
      }
      xml += LinkInertial(bay, side * link / 2.0, link);
      const double u = span_centre + side * (l + i * link);
      xml += shown(tube_end, true, u, side < 0 ? u - link : u, side < 0 ? u : u + link);
    }
    if (side < 0) {
      const double face =
          -link / split;  // the end face (task 418: or the neck's tip), in the last body
      if (bay.neck_leads) {
        xml += Fmt("<body name=\"near_neck\" pos=\"0 %.6f 0\" quat=\"0 0 0 1\">\n", face) +
               NeckGeomsXml("carried", -kNeckLength, c, w, "leadin",
                            "contype=\"1\" conaffinity=\"2\"") +
               Fmt("<site name=\"shoulder\" pos=\"0 %.4f 0\" size=\"0.005\"/>\n", -kNeckLength) +
               "<site name=\"neck_tip\" pos=\"0 0 0\" size=\"0.005\"/>\n</body>\n";
      } else {
        xml += BoreGeomsXml("bore", face, "contype=\"2\" conaffinity=\"1\"");
        xml += Fmt("<site name=\"end_face\" pos=\"0 %.6f 0\" size=\"0.005\"/>\n", face);
      }
      xml += Fmt("<site name=\"lead\" pos=\"0 %.6f 0\" size=\"0.005\"/>\n", face);
    } else {
      const double local = overhang - kSaddleBeforeEnd - 3 * link;
      xml += Tube("far_tube", 0.0, link);
      xml += Fmt("<site name=\"far_point\" pos=\"0 %.6f 0\" size=\"0.005\"/>\n", local);
    }
    for (int i = 0; i < open; ++i) xml += "</body>\n";
  }
  xml += "</body>\n</worldbody>\n";

  xml += Fmt("<equality>\n<weld name=\"clamp\" body1=\"car_roll\" body2=\"bay\" "
             "solref=\"%g 1\"/>\n",
             settings.clamp_solref) +
         "<joint name=\"roll_lock\" joint1=\"bay_roll\" active=\"false\"/>\n</equality>\n";
  xml += "<actuator>\n";
  for (int a = 0; a < kAxes; ++a) {
    const AxisServo s = ServoOf(a, bay);
    // Task 254: the drive holds the grade beyond its kDriveForce (DriveGradeForce).
    const double centre = a == 0 ? DriveGradeForce(settings) : 0.0;
    xml +=
        Fmt("<general name=\"a%d\" joint=\"%s\" gainprm=\"%.1f\" biastype=\"affine\" "
            "biasprm=\"0 %.1f %.1f\" forcerange=\"%.1f %.1f\"/>\n",
            a, names[a], s.kp, -s.kp, -s.kv, centre - s.force_limit, centre + s.force_limit);
  }
  if (settings.entry_joints) {
    // Task 215: a6 across, a7 yaw (the drive's inertia about its centre is 10 kg m^2).
    xml +=
        Fmt("<general name=\"a6\" joint=\"entry_x\" gainprm=\"%.1f\" biastype=\"affine\" "
            "biasprm=\"0 %.1f %.1f\"/>\n"
            "<general name=\"a7\" joint=\"entry_yaw\" gainprm=\"%.1f\" biastype=\"affine\" "
            "biasprm=\"0 %.1f %.1f\"/>\n",
            kEntryWheelK, -kEntryWheelK, -2 * std::sqrt(kEntryWheelK * kWheelMass), kEntryWheelK,
            -kEntryWheelK, -2 * std::sqrt(kEntryWheelK * 10.0));
  }
  // Task 418: what the controller senses, the placed end's leading point
  // (its neck's tip, or its bore's centre at the mouth: centre, axis and the
  // rivet holes' roll) in the frame of the new bay's (its plain end's face,
  // or its neck's tip), both frames along their own tubes.
  xml +=
      "</actuator>\n<sensor>\n"
      "<framepos name=\"neck_pos\" objtype=\"site\" objname=\"target\" reftype=\"site\" "
      "refname=\"lead\"/>\n"
      "<framequat name=\"neck_quat\" objtype=\"site\" objname=\"target\" reftype=\"site\" "
      "refname=\"lead\"/>\n"
      "<framepos name=\"saddle_pos\" objtype=\"site\" objname=\"saddle_b\" reftype=\"site\" "
      "refname=\"far_point\"/>\n";
  for (int a = 0; a < kAxes; ++a)
    xml += Fmt("<jointpos name=\"q%d\" joint=\"%s\"/>\n", a, names[a]);
  for (int a = 0; a < kAxes; ++a)
    xml += Fmt("<jointvel name=\"v%d\" joint=\"%s\"/>\n", a, names[a]);
  xml +=
      "<jointpos name=\"rover_pitch\" joint=\"tyre_pitch\"/>\n"
      "<jointpos name=\"rover_roll\" joint=\"tyre_roll\"/>\n"
      "<jointpos name=\"mast_y_q\" joint=\"mast_y\"/>\n"
      "<jointvel name=\"mast_y_v\" joint=\"mast_y\"/>\n"
      "<framelinacc name=\"car_acc\" objtype=\"site\" objname=\"car_site\"/>\n";
  for (int a = 0; a < kAxes; ++a)
    xml += Fmt("<actuatorfrc name=\"f%d\" actuator=\"a%d\"/>\n", a, a);
  if (settings.entry_joints)
    xml +=
        "<gyro name=\"grip_gyro\" site=\"grip_imu\"/>\n<accelerometer name=\"grip_acc\" site=\"grip_imu\"/>\n";
  xml += "</sensor>\n</mujoco>\n";
  return xml;
}

}  // namespace cell::field_placement
