// The joint's geometry as MuJoCo XML; see joint_model.h.
#include "field_placement/joint_model.h"

#include <cmath>
#include <cstdio>
#include <string>

namespace cell::field_placement {
namespace {

constexpr double kPi = 3.14159265358979323846;

std::string Format(const char* format, auto... args) {
  char buffer[4096];
  std::snprintf(buffer, sizeof(buffer), format, args...);
  return buffer;
}

std::string Contact(const std::string& bits) {
  return Format(" friction=\"%.3f 0.005 0.0001\" condim=\"3\" solref=\"%s\" solimp=\"%s\" %s",
                kJointFriction, kJointSolref, kJointSolimp, bits.c_str());
}

}  // namespace

double LeadInLength(double w) { return w > 0.0 ? w / std::tan(kLeadInHalfAngle) : 0.0; }

std::string NeckAssetXml(const std::string&, double, double) { return ""; }

std::string NeckGeomsXml(const std::string& prefix, double y_shoulder, double clearance, double w,
                         const std::string&, const std::string& bits) {
  const double r = kBoreRadius - clearance / 2.0;
  const double taper = LeadInLength(w);
  const double straight = kNeckLength - taper;
  const double t = std::tan(kPi / kStaves);
  std::string xml;
  for (int k = 0; k < kStaves; ++k) {
    const double a = 2.0 * kPi * k / kStaves;
    const double c = std::cos(a);
    const double s = std::sin(a);
    // Shoulder: a ring of boxes 10 mm thick behind y_shoulder, from radius
    // 45 to 80 mm (wider than the tube, so the plain end meets a flat face).
    xml += Format(
               "<geom name=\"%s_shoulder%d\" type=\"box\" size=\"0.0175 0.005 %.7f\" "
               "pos=\"%.7f %.7f %.7f\" xyaxes=\"%.7f 0 %.7f 0 1 0\" mass=\"0\"",
               prefix.c_str(), k, 0.080 * t, 0.0625 * c, y_shoulder - 0.005, 0.0625 * s, c, s) +
           Contact(bits) + "/>\n";
    // Neck: boxes 4 mm thick whose outer faces are tangent to radius r.
    xml += Format(
               "<geom name=\"%s_neck%d\" type=\"box\" size=\"0.002 %.7f %.7f\" "
               "pos=\"%.7f %.7f %.7f\" xyaxes=\"%.7f 0 %.7f 0 1 0\" mass=\"0\"",
               prefix.c_str(), k, straight / 2.0, r * t, (r - 0.002) * c,
               y_shoulder + straight / 2.0, (r - 0.002) * s, c, s) +
           Contact(bits) + "/>\n";
    if (w > 0.0) {
      // Lead-in: the face from (r + ridge, straight) to (r - w, kNeckLength) in
      // (radius, axial) coordinates; its outward normal (taper, w)/len. As
      // wide as the straight box at the junction (run 108: narrower, it left
      // the corners of the straight boxes' end faces exposed, and the bore's
      // mouth caught on them with an axial normal).
      // Run 127: the wide end kLeadInRidge proud of r (see the header).
      const double rise = w + kLeadInRidge;
      const double len = std::hypot(taper, rise);
      const double nr = taper / len, ny = rise / len;   // normal
      const double dr = -rise / len, dy = taper / len;  // along the face
      const double mid_r = r + kLeadInRidge - rise / 2.0 - 0.002 * nr;
      const double mid_y = y_shoulder + straight + taper / 2.0 - 0.002 * ny;
      xml += Format(
                 "<geom name=\"%s_leadin%d\" type=\"box\" size=\"0.002 %.7f %.7f\" "
                 "pos=\"%.7f %.7f %.7f\" xyaxes=\"%.7f %.7f %.7f %.7f %.7f %.7f\" mass=\"0\"",
                 prefix.c_str(), k, len / 2.0, r * t, mid_r * c, mid_y, mid_r * s, nr * c, ny,
                 nr * s, dr * c, dy, dr * s) +
             Contact(bits) + "/>\n";
    }
  }
  return xml;
}

std::string BoreGeomsXml(const std::string& prefix, double y_face, const std::string& bits) {
  // Each stave is 2 mm wider than the polygon's side on either edge (run
  // 108): the extra lies behind the neighbouring stave's inner face, so the
  // staves' side faces are buried and the neck's corner cannot enter the
  // wedge between two staves (it did, with a normal along the ring and kN
  // of friction along the axis for one time step).
  const double half_width = kBoreRadius * std::tan(kPi / kStaves) + 0.002;
  const double half_wall = (kTubeRadius - kBoreRadius) / 2.0;
  const double centre = kBoreRadius + half_wall;
  std::string xml;
  for (int k = 0; k < kStaves; ++k) {
    // Stave k's inner normal points along angle a in the XZ plane (k = 0: +X).
    const double a = 2.0 * kPi * k / kStaves;
    const double c = std::cos(a);
    const double s = std::sin(a);
    // Box axes: x radial (c, 0, s), y along the tube, z tangential (-s, 0, c).
    xml += Format(
               "<geom name=\"%s_stave%d\" type=\"box\" size=\"%.7f %.7f %.7f\" "
               "pos=\"%.7f %.7f %.7f\" xyaxes=\"%.7f 0 %.7f 0 1 0\" mass=\"0\"",
               prefix.c_str(), k, half_wall, kBoreLength / 2.0, half_width, centre * c,
               y_face + kBoreLength / 2.0, centre * s, c, s) +
           Contact(bits) + "/>\n";
  }
  return xml;
}

}  // namespace cell::field_placement
