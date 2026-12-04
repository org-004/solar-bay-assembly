// The placement scene as MuJoCo XML; see placement_model.h.
#include "field_placement/placement_model.h"

#include <algorithm>
#include <cmath>
#include <cstdarg>
#include <cstdio>
#include <string>
#include <vector>

#include "field_placement/joint_model.h"
#include "field_placement/placement_math.h"

namespace cell::field_placement {
namespace {

constexpr double kGravity = 9.81;
constexpr double kMassPerMetre = kBayMass / kBayLength;  // 38.65 kg/m
constexpr double kRollInertiaPerMetre = 13.0;  // nine modules 2.382 wide (ours)
constexpr double kStructuralZeta = 0.02;       // bay bending (ours)
// The cradles' axes' moving masses (ours; axis 0, the drive, is the wheels).
constexpr double kCarriageMass[kAxes] = {kWheelMass, 50, 50, 10, 10, 10};
// Everything above the tyres: the body, the masts' tops, the carriage, the bay.
double AboveTyres() {
  double m = Rover().mass + kMastTopMass + kBayMass;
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
std::string LinkInertial(double centre, double length) {
  const double m = kMassPerMetre * length;
  const double bend = m * length * length / 12.0;
  const double roll = kRollInertiaPerMetre * length;
  return Fmt("<inertial pos=\"0 %.6f %.4f\" mass=\"%.4f\" diaginertia=\"%.4f %.4f %.4f\"/>\n",
             centre, kBayCgHeight, m, bend, roll, bend + roll);
}

// Pitch and yaw hinges with the bending spring of `span` metres of tube.
std::string BendHinges(const std::string& name, double span, double extra_pitch = 0.0) {
  const double k = kBayEI / span;
  const double omega = 2.0 * 3.14159265358979 * 6.4;
  const double c = 2.0 * kStructuralZeta * k / omega;
  return Fmt("<joint name=\"%s_p\" type=\"hinge\" axis=\"1 0 0\" stiffness=\"%.1f\" damping=\"%.2f\"/>\n"
             "<joint name=\"%s_w\" type=\"hinge\" axis=\"0 0 1\" stiffness=\"%.1f\" damping=\"%.2f\"/>\n",
             name.c_str(), k + extra_pitch, c, name.c_str(), k, c);
}

// Run 117: an axial element of the chain, a slide along the tube with EA
// over `length` and zeta kAxialZeta on the element's `mass`.
std::string AxialSlide(const std::string& name, double length, double mass) {
  const double k = kTubeEA / length;
  return Fmt("<joint name=\"%s\" type=\"slide\" axis=\"0 1 0\" stiffness=\"%.1f\" "
             "damping=\"%.2f\"/>\n",
             name.c_str(), k, 2.0 * kAxialZeta * std::sqrt(k * mass));
}

std::string Tube(const std::string& name, double y0, double y1) {
  return Fmt("<geom name=\"%s\" type=\"cylinder\" size=\"%.4f %.5f\" pos=\"0 %.5f 0\" "
             "zaxis=\"0 1 0\" mass=\"0\" contype=\"8\" conaffinity=\"4\" friction=\"0.3 0.005 0.0001\" "
             "solref=\"0.002 1\"/>\n",
             name.c_str(), kTubeRadius, (y1 - y0) / 2.0, (y0 + y1) / 2.0);
}

// A 90 deg V-block whose seat holds a tube's axis at `seat` (world).
std::string Saddle(const std::string& name, Vec3 seat) {
  std::string xml = Fmt("<site name=\"%s\" pos=\"%.6f %.6f %.6f\" size=\"0.01\"/>\n", name.c_str(),
                        seat.x, seat.y, seat.z);
  const double s = std::sqrt(0.5);
  for (int side = -1; side <= 1; side += 2) {
    // Contact point and the face's inward normal and upward direction.
    const Vec3 contact = seat + Vec3{side * kTubeRadius * s, 0, -kTubeRadius * s};
    const Vec3 normal{-side * s, 0, s};
    const Vec3 up{side * s, 0, s};
    const Vec3 centre = contact + 0.05 * up - 0.005 * normal;
    // Box axes: x along `up`, y along the row, z = x cross y = -normal.
    xml += Fmt("<geom name=\"%s_%s\" type=\"box\" size=\"0.1 0.15 0.005\" pos=\"%.6f %.6f %.6f\" "
               "xyaxes=\"%.6f 0 %.6f 0 1 0\" contype=\"4\" conaffinity=\"8\" "
               "friction=\"0.3 0.005 0.0001\" solref=\"0.002 1\" rgba=\"0.5 0.5 0.5 1\"/>\n",
               name.c_str(), side < 0 ? "l" : "r", centre.x, centre.y, centre.z, up.x, up.z);
  }
  return xml;
}

}  // namespace

AxisServo ServoOf(int axis) {
  const double l = HoldHalfSpan();
  const double lever = 2.0 * l * l;  // two cradles at +-l
  const double bay_turn = kBayMass * kBayLength * kBayLength / 12.0;
  switch (axis) {
    case 0: return {4e6, 6e4, kDriveForce, AboveTyres() + kWheelMass};
    case 1: return {4e6, 6e4, 6000, kBayMass + 130};
    case 2: return {4e6, 6e4, 6000, kBayMass + 80};
    case 3:
    case 4: return {4e6 * lever, 6e4 * lever, 3000 * 2 * l, bay_turn};
    default: return {2e5, 4e3, 1500, kRollInertiaPerMetre * kBayLength + kBayMass * 0.0106};
  }
}

double DriveAccel() { return std::min(Rover().accel_travel, 0.5 * kDriveForce / ServoOf(0).inertia); }

double HeldAlongMass() { return AboveTyres() - Rover().mass; }

double ArrivalGripHeight(const Draw& draw, const ModelSettings& settings) {
  return settings.pile_top + kSeatAboveTop + kArrivalRise +
         std::max(0.0, -std::sin(draw.pitch) * kBayLength / 2.0);
}

std::string PlacementXml(const Draw& draw, const ModelSettings& settings) {
  const double seat_z = settings.pile_top + kSeatAboveTop;
  const double c = settings.clearance;
  const double w = settings.lead_in;
  std::string xml =
      "<mujoco model=\"placement\">\n" +
      Fmt("<option timestep=\"%.6f\" integrator=\"implicitfast\" cone=\"elliptic\"/>\n",
          settings.axial_chain ? settings.timestep : 0.0005) +
      "<compiler angle=\"radian\" autolimits=\"true\"/>\n"
      "<size memory=\"20M\"/>\n<asset>" +
      NeckAssetXml("leadin", c, w) + "</asset>\n<worldbody>\n";


  // Saddles.
  const Vec3 seat_a{draw.pile_a_x, -kSaddleBeforeEnd + draw.pile_a_y, seat_z + draw.pile_a_z};
  const Vec3 seat_b{draw.pile_b_x, kBayLength - kSaddleBeforeEnd + draw.pile_b_y,
                    seat_z + draw.pile_b_z};
  xml += Saddle("saddle_a", seat_a) + Saddle("saddle_b", seat_b);

  // The placed bay: straight from its plain end through saddle A's seat.
  const Vec3 plain{draw.prev_x, -kBayLength, seat_z + draw.prev_z};
  const Vec3 line = seat_a - plain;
  const double yaw = -std::atan2(line.x, line.y);
  const double pitch = std::atan2(line.z, std::hypot(line.x, line.y));
  const Mat3 placed_rot = Rz(yaw) * Rx(pitch) * Ry(draw.neck_roll);
  // Pinned (k = 0) to clamped: k = u/(1-u) * 3EI/L (u = end_fixity < 1).
  const double span = kBayLength - kSaddleBeforeEnd;
  const double u = std::fmin(draw.end_fixity, 0.98);
  const double k_end = u / (1.0 - u) * 3.0 * kBayEI / span;
  xml += Fmt("<body name=\"placed0\" pos=\"%.6f %.6f %.6f\" quat=\"%s\">\n", plain.x, plain.y,
             plain.z, QuatText(placed_rot).c_str());
  xml += Fmt("<joint name=\"placed_end_p\" type=\"hinge\" axis=\"1 0 0\" stiffness=\"%.1f\" "
             "damping=\"2000\"/>\n<joint name=\"placed_end_w\" type=\"hinge\" axis=\"0 0 1\" "
             "damping=\"2000\"/>\n",
             k_end);
  const double first = (kBayLength - 1.0) / kPlacedLinks;
  const bool chain = settings.axial_chain;
  for (int i = 0; i < kPlacedLinks; ++i) {
    if (i > 0) {
      xml += Fmt("<body name=\"placed%d\" pos=\"0 %.6f 0\">\n", i, first);
      xml += BendHinges(Fmt("placed%d", i), first);
    }
    if (chain) xml += AxialSlide(Fmt("placed%d_axial", i), first, kMassPerMetre * first);
    xml += LinkInertial(first / 2.0, first);
  }
  // Last link, 1.0 m: saddle A 0.5 m from its end, then the neck.
  xml += Fmt("<body name=\"placed_end\" pos=\"0 %.6f 0\">\n", first);
  xml += BendHinges("placed_last", (first + 1.0) / 2.0);
  if (chain) {
    xml += AxialSlide("placed_axial", 1.0, kMassPerMetre * 1.0);
  } else {
    // The placed bay's axial compliance: EA from its plain end to the joint.
    const double k = kTubeEA / (kBayLength - 0.5);
    xml += Fmt("<joint name=\"placed_axial\" type=\"slide\" axis=\"0 1 0\" stiffness=\"%.1f\" "
               "damping=\"%.1f\"/>\n",
               k, 2.0 * kAxialZeta * std::sqrt(k * kMassPerMetre));
  }
  xml += LinkInertial(0.5, 1.0);
  xml += Tube("placed_tube", 0.2, 0.8);
  xml += NeckGeomsXml("placed", 1.0, c, w, "leadin", "contype=\"1\" conaffinity=\"2\"");
  xml += "<site name=\"shoulder\" pos=\"0 1.0 0\" size=\"0.005\"/>\n";
  xml += Fmt("<site name=\"neck_tip\" pos=\"0 %.4f 0\" size=\"0.005\"/>\n", 1.0 + kNeckLength);
  xml += "</body>\n";
  for (int i = 0; i < kPlacedLinks; ++i) xml += "</body>\n";

  // The rover (see the header): the bay's centre over its origin.
  const RoverMachine& rover = Rover();
  const double l = HoldHalfSpan();
  const Mat3 rover_rot = Rz(draw.heading) * Rx(draw.pitch);
  const double centre_y = kNeckLength + kArrivalGap + kBayLength / 2.0;
  const Vec3 rover_pos{draw.rover_x, centre_y + draw.rover_y, 0.0};
  const double grip_h = ArrivalGripHeight(draw, settings);
  const double above = AboveTyres();
  const double k_tyre = settings.tyre_stiffness, zeta = settings.tyre_zeta;
  const double half_track = rover.track / 2.0, half_base = rover.wheelbase / 2.0;
  const double body_h = rover.height - rover.ground_clearance;
  const double body_cg = rover.ground_clearance + body_h / 2.0;
  const double m_body = rover.mass;
  const double box_pitch = m_body * (rover.length * rover.length + body_h * body_h) / 12.0;
  const double box_roll = m_body * (rover.width * rover.width + body_h * body_h) / 12.0;
  const double box_yaw = m_body * (rover.length * rover.length + rover.width * rover.width) / 12.0;
  const double held = above - m_body;  // the masts' tops, the carriage and the bay
  const double bay_turn = kBayMass * kBayLength * kBayLength / 12.0;
  const double held_h = grip_h + kBayCgHeight;
  // Inertias about the tyres' ground pivot, for the springs' damping.
  const double i_roll = box_roll + m_body * body_cg * body_cg + held * held_h * held_h +
                        kRollInertiaPerMetre * kBayLength;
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
  xml += Fmt("<joint name=\"car_y\" type=\"slide\" axis=\"0 1 0\"/>\n"
             "<inertial pos=\"0 0 0.3\" mass=\"%.1f\" diaginertia=\"10 10 10\"/>\n"
             "<body name=\"rover\">\n",
             kWheelMass);
  for (const Spring& sp : tyres) {
    const bool z = std::string(sp.name) == "tyre_z";
    xml += Fmt("<joint name=\"%s\" type=\"%s\" axis=\"%s\" stiffness=\"%.1f\"%s damping=\"%.1f\"/>\n",
               sp.name, sp.type, sp.axis, sp.k,
               z ? Fmt(" springref=\"%.6f\"", above * kGravity / sp.k).c_str() : "",
               2 * zeta * std::sqrt(sp.k * sp.inertia));
  }
  xml += Fmt("<inertial pos=\"0 0 %.3f\" mass=\"%.1f\" diaginertia=\"%.0f %.0f %.0f\"/>\n", body_cg,
             m_body, box_pitch, box_roll, box_yaw);
  // The masts' compliance at the cradles' height (158, 160), then the axes.
  const double k_mast_x = 2 * kMastLateralK, k_mast_yaw = 2 * kMastLateralK * l * l;
  xml += Fmt("<body name=\"mast\" pos=\"0 0 %.6f\">\n", grip_h);
  xml += Fmt("<joint name=\"mast_x\" type=\"slide\" axis=\"1 0 0\" stiffness=\"%.1f\" damping=\"%.1f\"/>\n"
             "<joint name=\"mast_y\" type=\"slide\" axis=\"0 1 0\" stiffness=\"%.1f\" damping=\"%.1f\"/>\n"
             "<joint name=\"mast_yaw\" type=\"hinge\" axis=\"0 0 1\" stiffness=\"%.1f\" damping=\"%.1f\"/>\n"
             "<inertial pos=\"0 0 0\" mass=\"%.1f\" diaginertia=\"1 1 1\"/>\n",
             k_mast_x, 2 * kMastZeta * std::sqrt(k_mast_x * held), kMastAlongK,
             2 * kMastZeta * std::sqrt(kMastAlongK * held), k_mast_yaw,
             2 * kMastZeta * std::sqrt(k_mast_yaw * bay_turn), kMastTopMass);
  const char* names[kAxes] = {"car_y", "car_x", "car_z", "car_yaw", "car_pitch", "car_roll"};
  const char* types[kAxes] = {"slide", "slide", "slide", "hinge", "hinge", "hinge"};
  const char* axes[kAxes] = {"0 1 0", "1 0 0", "0 0 1", "0 0 1", "1 0 0", "0 1 0"};
  for (int a = 1; a < kAxes; ++a) {
    xml += Fmt("<body name=\"%s\" gravcomp=\"1\">\n<joint name=\"%s\" "
               "type=\"%s\" axis=\"%s\" range=\"-1 1\" limited=\"false\"/>\n"
               "<inertial pos=\"0 0 0\" mass=\"%.1f\" diaginertia=\"1 1 1\"/>\n",
               names[a], names[a], types[a], axes[a], kCarriageMass[a]);
  }
  xml += "<site name=\"car_site\" pos=\"0 0 0\" size=\"0.01\"/>\n";
  for (int a = 1; a < kAxes; ++a) xml += "</body>\n";
  xml += "</body>\n</body>\n</body>\n";

  // The new bay: its span's frame at the grip's place, then free.
  const Vec3 grip = rover_pos + rover_rot * Vec3{0, 0, grip_h};
  xml += Fmt("<body name=\"bay\" pos=\"%.6f %.6f %.6f\" quat=\"%s\">\n", grip.x, grip.y, grip.z,
             QuatText(rover_rot).c_str());
  xml += "<joint name=\"bay_x\" type=\"slide\" axis=\"1 0 0\"/>\n"
         "<joint name=\"bay_y\" type=\"slide\" axis=\"0 1 0\"/>\n"
         "<joint name=\"bay_z\" type=\"slide\" axis=\"0 0 1\"/>\n"
         "<joint name=\"bay_yaw\" type=\"hinge\" axis=\"0 0 1\"/>\n"
         "<joint name=\"bay_pitch\" type=\"hinge\" axis=\"1 0 0\"/>\n"
         "<joint name=\"bay_roll\" type=\"hinge\" axis=\"0 1 0\"/>\n";
  xml += LinkInertial(0.0, 2.0 * l);
  const double link = (kBayLength / 2.0 - l) / kOverhangLinks;
  for (int side = -1; side <= 1; side += 2) {
    const std::string tag = side < 0 ? "near" : "far";
    const int split = chain && side < 0 ? std::max(1, settings.axial_split) : 1;
    int open = 0;  // bodies to close
    for (int i = 0; i < kOverhangLinks; ++i) {
      xml += Fmt("<body name=\"%s%d\" pos=\"0 %.6f 0\">\n", tag.c_str(), i,
                 i == 0 ? side * l : side * link / split);
      ++open;
      // Hencky chain: a link's spring spans one link, the clamp's half of one.
      xml += BendHinges(Fmt("%s%d", tag.c_str(), i), i == 0 ? link / 2.0 : link);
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
            xml += AxialSlide(Fmt("near%d_axial%d", i, j), e, kMassPerMetre * e);
            xml += LinkInertial(-e / 2.0, e);
          }
        } else if (i == 0) {
          const double length = kBayLength / 2.0 - l;
          xml += AxialSlide("far_axial", length, kMassPerMetre * length);
        }
        if (side < 0) continue;
      }
      if (side < 0 && (i == 0 || i == kOverhangLinks - 1)) {
        // The near overhang's axial compliance, EA over its length, as two
        // springs in series: at its root and under its last link (the end's
        // mass that meets the shoulder first).
        const double k = 2.0 * kTubeEA / (kBayLength / 2.0 - l);
        const double mass = kMassPerMetre * (i == 0 ? kBayLength / 2.0 - l : link);
        xml += Fmt("<joint name=\"near_axial%s\" type=\"slide\" axis=\"0 1 0\" stiffness=\"%.1f\" "
                   "damping=\"%.1f\"/>\n",
                   i == 0 ? "" : "_end", k, 2.0 * kAxialZeta * std::sqrt(k * mass));
      }
      xml += LinkInertial(side * link / 2.0, link);
    }
    if (side < 0) {
      const double face = -link / split;  // the end face, in the last body
      xml += BoreGeomsXml("bore", face, "contype=\"2\" conaffinity=\"1\"");
      xml += Fmt("<site name=\"end_face\" pos=\"0 %.6f 0\" size=\"0.005\"/>\n", face);
    } else {
      const double local = kBayLength / 2.0 - kSaddleBeforeEnd - (l + 3 * link);
      xml += Tube("far_tube", 0.0, link);
      xml += Fmt("<site name=\"far_point\" pos=\"0 %.6f 0\" size=\"0.005\"/>\n", local);
    }
    for (int i = 0; i < open; ++i) xml += "</body>\n";
  }
  xml += "</body>\n</worldbody>\n";

  xml += "<equality>\n<weld name=\"clamp\" body1=\"car_roll\" body2=\"bay\" "
         "solref=\"0.002 1\"/>\n"
         "<joint name=\"roll_lock\" joint1=\"bay_roll\" active=\"false\"/>\n</equality>\n";
  xml += "<actuator>\n";
  for (int a = 0; a < kAxes; ++a) {
    const AxisServo s = ServoOf(a);
    xml += Fmt("<general name=\"a%d\" joint=\"%s\" gainprm=\"%.1f\" biastype=\"affine\" "
               "biasprm=\"0 %.1f %.1f\" forcerange=\"%.1f %.1f\"/>\n",
               a, names[a], s.kp, -s.kp, -s.kv, -s.force_limit, s.force_limit);
  }
  xml += "</actuator>\n<sensor>\n"
         "<framepos name=\"neck_pos\" objtype=\"site\" objname=\"neck_tip\" reftype=\"site\" "
         "refname=\"end_face\"/>\n"
         "<framequat name=\"neck_quat\" objtype=\"site\" objname=\"neck_tip\" reftype=\"site\" "
         "refname=\"end_face\"/>\n"
         "<framepos name=\"saddle_pos\" objtype=\"site\" objname=\"saddle_b\" reftype=\"site\" "
         "refname=\"far_point\"/>\n";
  for (int a = 0; a < kAxes; ++a) xml += Fmt("<jointpos name=\"q%d\" joint=\"%s\"/>\n", a, names[a]);
  for (int a = 0; a < kAxes; ++a) xml += Fmt("<jointvel name=\"v%d\" joint=\"%s\"/>\n", a, names[a]);
  xml += "<jointpos name=\"rover_pitch\" joint=\"tyre_pitch\"/>\n"
         "<jointpos name=\"rover_roll\" joint=\"tyre_roll\"/>\n"
         "<jointpos name=\"mast_y_q\" joint=\"mast_y\"/>\n"
         "<jointvel name=\"mast_y_v\" joint=\"mast_y\"/>\n"
         "<framelinacc name=\"car_acc\" objtype=\"site\" objname=\"car_site\"/>\n";
  for (int a = 0; a < kAxes; ++a) xml += Fmt("<actuatorfrc name=\"f%d\" actuator=\"a%d\"/>\n", a, a);
  xml += "</sensor>\n</mujoco>\n";
  return xml;
}

}  // namespace cell::field_placement
