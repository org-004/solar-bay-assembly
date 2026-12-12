// The tracker's drive as a placed end; see row_drive.h.
#include "field_placement/row_drive.h"

#include <cmath>
#include <cstdio>
#include <string>

#include "field_placement/joint_model.h"

namespace cell::field_placement {
namespace {

constexpr double kDeg = 3.14159265358979323846 / 180.0;

std::string Fmt(const char* format, double a = 0, double b = 0, double c = 0, double d = 0,
                double e = 0, double f = 0) {
  char buffer[512];
  std::snprintf(buffer, sizeof(buffer), format, a, b, c, d, e, f);
  return buffer;
}

// A box without contact or mass (the picture's and C16's), centre (x, y, z), half sizes (hx, hy,
// hz).
std::string Box(const char* name, double x, double y, double z, double hx, double hy, double hz) {
  return std::string("<geom name=\"") + name + "\" type=\"box\"" +
         Fmt(" pos=\"%.4f %.4f %.4f\" size=\"%.4f %.4f %.4f\"", x, y, z, hx, hy, hz) +
         " contype=\"0\" conaffinity=\"0\" mass=\"0\" rgba=\"0.35 0.38 0.42 1\"/>\n";
}

}  // namespace

TtaPose TtaPoseFor(const Draw& draw, const ModelSettings& settings, double seat_z) {
  TtaPose p;
  p.mouth = {draw.pile_a_x, draw.pile_a_y, seat_z + draw.pile_a_z / 2.0};
  p.roll = std::isnan(settings.tta_roll_deg) ? draw.neck_roll / 10.0 : settings.tta_roll_deg * kDeg;
  return p;
}

std::string DriveXml(const Draw& draw, const ModelSettings& settings, double seat_z) {
  const TtaPose p = TtaPoseFor(draw, settings, seat_z);
  const double a = kTtaMouth, side = settings.drive_side >= 0 ? 1.0 : -1.0;
  // The motor pier under the drive's centre: the scene's pile A for C16.
  std::string xml = Fmt("<site name=\"saddle_a\" pos=\"%.6f %.6f %.6f\" size=\"0.01\"/>\n",
                        p.mouth.x, p.mouth.y - a, p.mouth.z);
  const auto q = ToQuat(Ry(p.roll));
  xml += Fmt("<body name=\"placed_end\" pos=\"%.6f %.6f %.6f\" quat=\"%.12f %.12f", p.mouth.x,
             p.mouth.y, p.mouth.z, q[0], q[1]) +
         Fmt(" %.12f %.12f\">\n", q[2], q[3]);
  if (settings.tta_along_k > 0) {  // the post's bending along the row (placement_model.h)
    xml += Fmt(
        "<joint name=\"tta_along\" type=\"slide\" axis=\"0 1 0\" stiffness=\"%.1f\" damping=\"%.1f\"/>\n"
        "<inertial pos=\"0 %.4f 0\" mass=\"%.1f\" diaginertia=\"5 5 5\"/>\n",
        settings.tta_along_k, 2.0 * 0.05 * std::sqrt(settings.tta_along_k * kDriveMass), -a,
        kDriveMass);
  }
  if (settings.bay.neck_leads) {
    // The TTA's socket: a bore whose face is the mouth, open toward +Y.
    xml += "<body name=\"placed_plain\" quat=\"0 0 0 1\">\n" +
           BoreGeomsXml("bore", 0.0, "contype=\"2\" conaffinity=\"1\"") +
           "<site name=\"end_face\" pos=\"0 0 0\" size=\"0.005\"/>\n</body>\n"
           "<site name=\"target\" pos=\"0 0 0\" size=\"0.005\"/>\n";
  } else {
    // 416's way B (the undo): a male adapter, a neck standing out of the mouth.
    xml += NeckGeomsXml("placed", 0.0, settings.clearance, settings.lead_in, "leadin",
                        "contype=\"1\" conaffinity=\"2\"");
    xml +=
        Fmt("<site name=\"shoulder\" pos=\"0 0 0\" size=\"0.005\"/>\n"
            "<site name=\"neck_tip\" pos=\"0 %.4f 0\" size=\"0.005\"/>\n"
            "<site name=\"target\" pos=\"0 %.4f 0\" size=\"0.005\"/>\n",
            kNeckLength, kNeckLength);
  }
  // The sleeve, the drive's body and its motor (no contact; C16 reads the sites).
  const double sleeve = a - kDriveHalfAlong;
  xml += Fmt(
      "<geom name=\"tta_sleeve\" type=\"cylinder\" size=\"%.4f %.4f\" pos=\"0 %.4f 0\" zaxis=\"0 1 0\" "
      "contype=\"0\" conaffinity=\"0\" mass=\"0\"/>\n",
      kTtaRadius, sleeve / 2.0, -sleeve / 2.0);
  xml += Box("drive_body", 0, -a, 0, kDriveHalfAcross, kDriveHalfAlong, kDriveHalfHeight);
  const double motor_x = side * (kMotorNear + kMotorFar) / 2.0,
               motor_z = (kMotorAbove - kMotorBelow) / 2.0;
  xml += Box("drive_motor", motor_x, -a, motor_z, (kMotorFar - kMotorNear) / 2.0, kMotorHalfAlong,
             (kMotorAbove + kMotorBelow) / 2.0);
  xml +=
      Fmt("<site name=\"drive_centre\" pos=\"0 %.4f 0\" size=\"0.01\"/>\n"
          "<site name=\"drive_motor\" pos=\"%.4f %.4f %.4f\" size=\"0.01\"/>\n"
          "<site name=\"other_mouth\" pos=\"0 %.4f 0\" size=\"0.01\"/>\n",
          -a, motor_x, -a, motor_z, -2.0 * a);
  xml += "</body>\n";
  return xml;
}

}  // namespace cell::field_placement
