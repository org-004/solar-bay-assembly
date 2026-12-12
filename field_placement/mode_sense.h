// Task 185: the rover's modes as its own sensors find them. At a bay's
// release the cradles let go of the bay's weight (4 kN) at once and the rover
// rings on its tyres, free of the bay, while the latch is watched (2 s): its
// inclinometer's roll and pitch then give its roll and pitch modes unladen,
// each a damped sine fitted to the samples (FitRingDown). The rover's own
// model ties those to the site's tyres (SiteIndex) and so to its modes laden
// with the next bay (placement_run.h's SiteShaperModes): what the rover
// senses at one bay's release on a site shapes the next bay's moves there,
// before its P2. Nothing of the scene is read but the inclinometer.
#ifndef FIELD_PLACEMENT_MODE_SENSE_H_
#define FIELD_PLACEMENT_MODE_SENSE_H_

#include <vector>

namespace cell::field_placement {

// A damped sine c + exp(-zeta w t) (a cos w t + b sin w t), w = 2 pi hz,
// fitted by least squares over a grid of hz (lo_hz to hi_hz, 0.005 Hz) and
// zeta (0.01 to 0.30, 0.01); amplitude is hypot(a, b) at the window's start.
struct RingDown {
  bool found = false;
  double hz = 0, zeta = 0, amplitude = 0;
};
RingDown FitRingDown(const std::vector<double>& t, const std::vector<double>& x, double lo_hz,
                     double hi_hz);

// What the rover sensed at its last release on a site: its roll and pitch
// modes unladen.
struct SiteSense {
  bool known = false;
  RingDown roll, pitch;
};

// The inclinometer from the release on, averaged to 100 Hz.
class ModeSense {
 public:
  void Add(double since_release, double roll, double pitch);
  // The fits over [from, to] s after the release (kSenseFrom to kSenseTo).
  SiteSense Sense() const;

 private:
  std::vector<double> t_, roll_, pitch_;
  double sum_t_ = 0, sum_roll_ = 0, sum_pitch_ = 0;
  int n_ = 0;
};

// The window after the release (s): from the masts' drop clear of the tube
// (P9, 0.56 s) to the end of the latch's watch (2.0 s).
inline constexpr double kSenseFrom = 0.6, kSenseTo = 1.95;
// The bands searched (Hz): the rover unladen on 100-700 kN/m tyres.
inline constexpr double kRollBand[2] = {0.8, 3.5}, kPitchBand[2] = {1.5, 6.0};

// The rover's model (task 185): its roll and pitch unladen as FitRingDown
// finds them after a release at zero errors on 150, 300 and 500 kN/m tyres
// (placement_sweep --baseline --tyre-k K, the "site:" line). The roll's
// ring is an eighth of the pitch's (1-3e-5 rad, against 0.8e-4) and its fit
// wanders by 5-10 % between windows, so the site is placed by the pitch;
// the roll is reported.
inline constexpr double kUnladenRollHz[3] = {1.495, 2.000, 2.455};
inline constexpr double kUnladenPitchHz[3] = {2.470, 3.335, 4.065};

// The site's place among the model's tyres: 0 at 150, 1 at 300, 2 at 500
// kN/m, piecewise linear in the sensed pitch between the model's figures,
// clamped to [0, 2] (the design range).
double SiteIndex(const SiteSense& sense);
// Task 224: the same place, unclamped (below 0 softer than 150 kN/m, above 2
// stiffer than 500).
double SitePlace(const SiteSense& sense);
// Task 224: a release fit the rover trusts: found, and its place within
// kPlaceBand of the design range [0, 2]. A fit outside it (185's 1.505 Hz on
// 200 kN/m tyres, at the search band's floor: place -1.12) is a failed fit,
// and the next bay is shaped as a site's first (DesignShaperModes).
bool SiteTrusted(const SiteSense& sense);
inline constexpr double kPlaceBand = 0.25;

}  // namespace cell::field_placement

#endif  // FIELD_PLACEMENT_MODE_SENSE_H_
