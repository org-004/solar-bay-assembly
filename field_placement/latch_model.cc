// The spring latch as a force element; see latch_model.h.
#include "field_placement/latch_model.h"

#include <algorithm>
#include <cmath>
#include <limits>

#include "field_placement/joint_model.h"

namespace cell::field_placement {
namespace {

constexpr double kHalfPi = 1.5707963267948966;
constexpr double kSlipSpeed = 0.0005;  // m/s, friction's sign smoothed below it (ours)

}  // namespace

double LatchDesign::ChamferLength() const { return (pin_d - tip_d) / 2.0 / std::tan(chamfer); }

double LatchDesign::CamOutLoad() const {
  const double a = kHalfPi - chamfer;
  const double den = std::cos(a) - mu * std::sin(a) - mu_guide * (std::sin(a) + mu * std::cos(a));
  if (den <= 0) return std::numeric_limits<double>::infinity();  // self-locking
  return preload / den * (std::sin(a) + mu * std::cos(a));
}

Latch::Latch(const LatchDesign& design, const Draw& draw, double clearance, double lead_in)
    : d_(design),
      neck_d_(draw.neck_hole_d),
      neck_x_(draw.neck_hole_x),
      neck_y_(draw.neck_hole_y),
      pin_x_(draw.pin_x),
      pin_y_(draw.pin_y),
      r_neck_(kBoreRadius - clearance / 2.0),
      straight_(kNeckLength - LeadInLength(lead_in)),
      lead_in_(lead_in) {}

double Latch::window() const {
  const double at = depth_ >= d_.ChamferLength()
                        ? d_.pin_d
                        : d_.tip_d + 2.0 * std::max(0.0, depth_) * std::tan(d_.chamfer);
  return (neck_d_ - at) / 2.0;
}

void Latch::Slope(double a, double s, double spring, double* run, double* along) const {
  const double c = std::cos(a), sn = std::sin(a);
  const double den = std::max(0.05, c - d_.mu * s * sn - d_.mu_guide * s * (sn + d_.mu * s * c));
  const double n = spring / den;
  *run = n * (sn + d_.mu * s * c);
  *along = n * (c - d_.mu * s * sn);
}

Vec3 Latch::Step(const Mat3& r_end, const Vec3& p_end, const Mat3& r_neck, const Vec3& p_neck,
                 double dt, Vec3* point) {
  // The pin in the neck's frame (Y along its axis from the shoulder): its
  // base on the bore's surface at the bottom, its axis the end's +Z.
  const Mat3 rt = Transpose(r_neck);
  const Vec3 base =
      rt * (p_end + r_end * Vec3{pin_x_, d_.hole_y + pin_y_, -kBoreRadius} - p_neck);
  const Vec3 u = rt * (r_end * Vec3{0, 0, 1});
  const Vec3 tip = base + d_.projection * u;
  const double rho = std::hypot(tip.x, tip.z);
  const Vec3 in{-tip.x / rho, 0, -tip.z / rho};  // toward the neck's axis
  depth_ = r_neck_ - rho;
  const double y = tip.y;
  const double ex = tip.x - neck_x_, ey = y - (d_.hole_y + neck_y_);
  const double e = std::hypot(ex, ey);
  const double vy = first_ ? 0 : (y - y_last_) / dt;
  const double ve = first_ ? 0 : (e - e_last_) / dt;
  first_ = false;
  y_last_ = y;
  e_last_ = e;
  offset_ = e;
  const bool was_at_stop = in_hole_ && z_ <= 1e-6;

  const double rtip = d_.tip_d / 2.0, h2 = neck_d_ / 2.0, rpin = d_.pin_d / 2.0;
  const double lc = d_.ChamferLength();
  Vec3 f{0, 0, 0};  // on the pin (and the new bay), in the neck's frame
  z_ = 0;
  bearing_ = false;
  lateral_ = 0;
  if (depth_ > 0 && e <= h2 - rtip && (in_hole_ || y > 0)) {
    in_hole_ = true;
    const Vec3 out{ex / std::max(e, 1e-9), ey / std::max(e, 1e-9), 0};  // from the hole's centre
    if (was_at_stop && depth_ >= lc) {
      // The full diameter is past the neck's surface: the hole's wall bears.
      const double over = e - (h2 - rpin);
      if (over > 0) {
        lateral_ = std::max(0.0, d_.bearing_k * over + d_.bearing_c * ve);
        f = f - lateral_ * out;
        bearing_ = lateral_ > 0;
      }
    } else {
      // The tip rises into the hole as far as the edge on its chamfer allows.
      const double reach = e <= h2 - rpin ? std::numeric_limits<double>::infinity()
                                          : (h2 - e - rtip) / std::tan(d_.chamfer);
      z_ = std::max(0.0, depth_ - reach);
      if (z_ > 0) {
        double run = 0, along = 0;
        Slope(kHalfPi - d_.chamfer, std::tanh(ve / kSlipSpeed), d_.preload + d_.rate * z_, &run,
              &along);
        lateral_ = std::abs(run);
        f = f - run * out - along * in;
      }
    }
  } else {
    in_hole_ = false;
    // Riding the neck: the tip's footprint is highest at its end nearest
    // the shoulder (the neck's radius falls toward its tip).
    const double yf = std::max(0.0, y - rtip);
    if (yf <= kNeckLength) {
      const bool on_lead_in = yf > straight_ && lead_in_ > 0;
      const double surface =
          on_lead_in ? r_neck_ - (yf - straight_) * std::tan(kLeadInHalfAngle) : r_neck_;
      z_ = std::max(0.0, surface - rho);
      if (z_ > 0) {
        if (!touched_ && z_ > 1e-4) stubbed_ = true;  // a jump: the neck's end, not its lead-in
        touched_ = true;
        double run = 0, along = 0;
        Slope(on_lead_in ? kLeadInHalfAngle : 0.0, std::tanh(-vy / kSlipSpeed),
              d_.preload + d_.rate * z_, &run, &along);
        f = f + run * Vec3{0, 1, 0} - along * in;
      }
    }
  }
  axial_ = f.y;
  *point = p_neck + r_neck * tip;
  return r_neck * f;
}

}  // namespace cell::field_placement
