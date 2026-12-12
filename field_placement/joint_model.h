// The joint of two torque tubes as MuJoCo geometry: a swaged neck on the
// placed tube and the next tube's plain end slid over it (library field.md,
// "The joint"; run 104, R1).
//
// Every part is a ring of kStaves boxes (MuJoCo's box-box collider gives
// several contacts with sound normals; a cylinder against a box's face gave a
// wrong normal and millimetres of penetration at the shoulder):
//   - the neck: boxes whose outer faces are tangent to radius (0.118 - c)/2,
//     100 mm long from the shoulder;
//   - its lead-in, of radial width w: inclined boxes over the last
//     w / tan(30 deg) of the neck, from that radius down to radius - w, so the
//     bore's mouth meets a 30 deg taper, not an edge; w = 0 is a square tip;
//     run 127: the taper's wide end stands kLeadInRidge proud of the neck's
//     radius, so that the bore's mouth, riding the taper a few micrometres
//     deep, leaves it above the straight boxes' end faces (level with them,
//     the box-box collider took those faces for the contact and stopped the
//     mouth along the axis: 3.1 kN in one draw at 100 mm/s; a swaged neck's
//     taper blends into its cylinder, and gives no axial normal there);
//   - the shoulder (the placed tube's end): boxes 10 mm thick from radius 45
//     to 80 mm, wider than the tube, so the plain end meets a flat face;
//   - the plain end's bore (ID 118, wall 3.0): boxes the wall's thickness
//     whose inner faces are tangent to the bore's circle, each 2 mm wider
//     than the polygon's side on either edge so that its side faces are
//     buried behind its neighbours (run 108).
// The polygons are aligned, so the clearance is c/2 along every face normal
// (+X, -X, +Z, -Z among them) and a little more between them. The capture is
// measured along +X and -X.
//
// Contact settings (ours, R1): timestep 0.5 ms, implicitfast, elliptic cones,
// condim 3, friction 0.3 on the joint's geoms, solref 0.001 1 (two timesteps),
// solimp 0.95 0.99 0.0005, margin and gap zero.
#ifndef FIELD_PLACEMENT_JOINT_MODEL_H_
#define FIELD_PLACEMENT_JOINT_MODEL_H_

#include <string>

namespace cell::field_placement {

inline constexpr double kTubeRadius = 0.062;                    // 124 x 3.0 (parts.md)
inline constexpr double kBoreRadius = 0.059;                    // ID 118
inline constexpr double kNeckLength = 0.100;                    // overlap to the shoulder
inline constexpr double kBoreLength = 0.160;                    // the staves' length (ours)
inline constexpr double kLeadInHalfAngle = 0.5235987755982988;  // 30 deg (ours)
inline constexpr double kJointFriction = 0.3;                   // mu (spec, ours)
inline constexpr int kStaves = 24;                              // bore polygon (ours)
inline constexpr double kLeadInRidge = 0.00005;                 // m, run 127 (ours)
inline constexpr char kJointSolref[] = "0.001 1";
inline constexpr char kJointSolimp[] = "0.95 0.99 0.0005";

// The neck's taper length for a lead-in of radial width w (0 for none).
double LeadInLength(double w);

// <asset> lines for the neck (none since the lead-in is made of boxes).
std::string NeckAssetXml(const std::string& name, double clearance, double w);

// Geoms of the neck and the shoulder, in a body whose frame has the tube's
// axis along +Y and the shoulder (end face) at y = y_shoulder; the neck stands
// out toward +Y. contype/conaffinity bits are `bits` (two numbers).
std::string NeckGeomsXml(const std::string& prefix, double y_shoulder, double clearance, double w,
                         const std::string& mesh, const std::string& bits);

// Geoms of the plain end's bore: kStaves boxes from y = y_face (the end face)
// toward +Y over kBoreLength, in a body whose frame has the axis along +Y.
std::string BoreGeomsXml(const std::string& prefix, double y_face, const std::string& bits);

}  // namespace cell::field_placement

#endif  // FIELD_PLACEMENT_JOINT_MODEL_H_
