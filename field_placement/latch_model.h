// The spring latch of run 112 (docs/fastening on its branch) as a force
// element between the new bay's plain end and the placed bay's neck (run 119).
//
// An indexing plunger is banded on the plain end, its pin pointing up through
// the plain end's bottom hole into the bore. As the neck slides in (P6), its
// lead-in cams the pin down; the pin rides the neck until the neck's bottom
// hole comes under it and its spring snaps it up into the hole; from then on
// it holds the bays in roll and along the axis within the hole's play.
//
// The pin is massless and quasi-static (112's snap is 2.8 ms, under one
// camera frame): each step its depression from its stop is what the geometry
// asks, and the force it passes between the bodies is the force balance of a
// spring-loaded slider in a guide against a slope with friction:
//   N = F_s / (cos a - mu s sin a - mu_g s (sin a + mu s cos a)),
//   along the slope's run N (sin a + mu s cos a), along the pin N (cos a - mu s sin a),
// with F_s the spring's force, a the slope (0 on the neck, the lead-in's 30
// deg, 90 deg less the tip's chamfer on a hole's edge), mu at the contact,
// mu_g in the guide, and s the sliding direction (+1 when the slope pushes
// the pin back, -1 when the spring drives it out; smoothed over kSlipSpeed).
// The pin is located in the plain end by its plunger (the band); its play in
// roll and along the axis is the neck hole's: (hole - pin)/2 radially. Where
// the pin's full diameter reaches past the neck's outer surface, a hole's wall
// bears on it hard (bearing_k, bearing_c, ours); where only its chamfer does,
// the hole's edge cams it out as above.
//
// Ours: the pin's tip a 45 deg chamfer from Ø8 to Ø12 (112's), both holes
// 50 mm from the face and the shoulder (112's mid-overlap), bearing stiffness
// 2e7 N/m and damping 1e4 N s/m, the slip speed 0.5 mm/s. Published (112):
// Ø12 pin, spring 45 N preload and 110 N at 10 mm (GN 617-10), the BOM ½ in
// hole 13.87 to 14.76 mm. 112's free projection into the bore, 3.0 mm.
#ifndef FIELD_PLACEMENT_LATCH_MODEL_H_
#define FIELD_PLACEMENT_LATCH_MODEL_H_

#include "field_placement/placement_math.h"
#include "field_placement/placement_model.h"

namespace cell::field_placement {

struct LatchDesign {
  double pin_d = 0.012, tip_d = 0.008;  // m
  double chamfer = 0.7853981633974483;  // rad, the tip's cone from the pin's axis (45 deg)
  double preload = 45, rate = 6500;     // N at the stop, N/m
  double projection = 0.003;            // m into the bore from its surface, free
  double hole_y = 0.050;                // m, both holes from the face / the shoulder
  double mu = 0.3, mu_guide = 0.3;
  double bearing_k = 2e7, bearing_c = 1e4;  // N/m, N s/m (ours)
  double allowable = 11500;                 // N, 112's allowable in bearing at 2 mm engagement
  // The chamfer's length along the pin.
  double ChamferLength() const;
  // The lateral load at which a hole's edge on the chamfer pushes the pin
  // off its stop (the cam-out), N.
  double CamOutLoad() const;
};

class Latch {
 public:
  Latch(const LatchDesign& design, const Draw& draw, double clearance, double lead_in);

  // One step with the plain end's frame (the end-face site) and the neck's
  // (the shoulder site) in the world, dt since the last step. Returns the
  // force on the new bay (the opposite acts on the neck) in the world at
  // *point.
  Vec3 Step(const Mat3& r_end, const Vec3& p_end, const Mat3& r_neck, const Vec3& p_neck, double dt,
            Vec3* point);

  double depression() const { return z_; }  // m from the stop
  bool in_hole() const { return in_hole_; }
  // At its stop in the neck's hole (the truth the sensor reads).
  bool engaged(double tol) const { return in_hole_ && z_ <= tol; }
  double axial() const { return axial_; }      // N on the new bay along the neck's axis
  double lateral() const { return lateral_; }  // N between the pin and the neck hole's wall or edge
  bool bearing() const { return bearing_; }    // the full diameter bears (not the chamfer)
  double depth() const { return depth_; }      // m, the free tip past the neck's outer surface
  double offset() const { return offset_; }    // m, the pin's axis from the neck hole's centre
  double window() const;                       // m, the offset the pin's diameter there allows
  bool stubbed() const { return stubbed_; }    // the tip met the neck's end below its lead-in

 private:
  // The force balance on a slope a with sliding direction s: (run, along the pin).
  void Slope(double a, double s, double spring, double* run, double* along) const;

  LatchDesign d_;
  double neck_d_, neck_x_, neck_y_, pin_x_, pin_y_;
  double r_neck_, straight_, lead_in_;
  bool first_ = true, in_hole_ = false, bearing_ = false, stubbed_ = false, touched_ = false;
  double z_ = 0, axial_ = 0, lateral_ = 0, depth_ = 0, offset_ = 1, y_last_ = 0, e_last_ = 0;
};

}  // namespace cell::field_placement

#endif  // FIELD_PLACEMENT_LATCH_MODEL_H_
