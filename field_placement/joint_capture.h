// R1 of run 104: the joint's contact alone in MuJoCo, and the lateral offset at
// which an insertion still succeeds (its capture).
//
// The scene: the neck and shoulder of joint_model.h fixed to the world, axis
// along +Y. The plain end (its bore of staves, 20 kg, ours) on three slides: X
// and Z each on a spring of 45.6 kN/m (ours: 3 EI / L^3 of the bay's 3.02 m
// overhang, the stiffness its tip offers sideways) with damping at zeta 0.3,
// and Y driven by a position servo whose force is limited to the insertion
// force limit. No gravity. The end starts with its face 10 mm before the neck's
// tip, displaced by `offset` along X (a face normal of the bore's polygon),
// and is driven at 0.1 m/s to 5 mm past the shoulder, then held 0.3 s.
//
// An insertion succeeds when the end's face ends within kAxialGate (0.43 mm,
// the rivet holes' axial play, field.md) of the shoulder. Penetration is the
// deepest contact (minus MuJoCo's contact distance) of any step.
#ifndef FIELD_PLACEMENT_JOINT_CAPTURE_H_
#define FIELD_PLACEMENT_JOINT_CAPTURE_H_

namespace cell::field_placement {

inline constexpr double kAxialGate = 0.00043;      // rivet holes, axially (field.md)
inline constexpr double kInsertForceLimit = 1500;  // N, the Y axis's limit (ours)

struct Insertion {
  bool inserted = false;
  double face_gap = 0;          // m, end face to shoulder at the end
  double penetration = 0;       // m, deepest contact of the run
  double peak_axial_force = 0;  // N
};

// One insertion at a lateral offset (m, along X) for clearance c and lead-in w.
Insertion InsertAtOffset(double clearance, double lead_in, double offset);

struct Capture {
  double capture_plus = 0;     // m, the largest offset along +X that inserts
  double capture_minus = 0;    // m, the same along -X (as a positive figure)
  double penetration = 0;      // m, deepest contact over all runs that inserted
  double penetration_all = 0;  // m, the same over every run, jammed ones included
  int runs = 0;
};

// The capture by bisection to 0.01 mm between 0 and c/2 + w + 3 mm, after
// checking that the centre inserts. Each side separately.
Capture MeasureCapture(double clearance, double lead_in);

}  // namespace cell::field_placement

#endif  // FIELD_PLACEMENT_JOINT_CAPTURE_H_
