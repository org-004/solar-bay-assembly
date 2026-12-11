// Task 501: the joint's judged forces as signals, not as one physics step's
// value. Each physics step before release gives the net axial joint force
// (the sum of the joint's contact forces along the neck's axis and the
// latch's, placement_run.cc) and the drive's force net of the grade (its
// servo's output). JointSignal keeps, beside each raw peak:
//   - the time each spends past its limit (in all, and the longest single
//     stretch) and the impulse past it, so that a fault's duration is known;
//   - its peak through a moving average over a window (the mean force over
//     the window: the impulse it delivers, divided by the window);
//   - its peak through a low-pass of two first-order stages in series
//     (critically damped, each stage exact for a force held over a step),
//     at a stated corner frequency.
//   - its peak through SAE J211-1's channel frequency class 60 (CFC 60: a
//     phaseless 4-pole Butterworth, -3 dB at 100 Hz; J211-1 appendix C's
//     2-pole filter forward and backward), the class NHTSA's barrier tests
//     report a barrier face's load-cell force in (pub). The force is first
//     taken as its mean over fixed bins of kCfcPeriod (0.05 ms, 20 kHz; every
//     step the count uses divides it), so the filter sees the same samples
//     at any step.
// Every one of them is a function of time, not of the step: halving the step
// changes them only as much as the simulated force itself changes.
#ifndef FIELD_PLACEMENT_JOINT_SIGNAL_H_
#define FIELD_PLACEMENT_JOINT_SIGNAL_H_

#include <array>
#include <deque>
#include <string>
#include <utility>
#include <vector>

namespace cell::field_placement {

// The windows (s) and the corner frequencies (Hz) a signal is kept through.
inline constexpr std::array<double, 5> kSignalWindows = {0.001, 0.002, 0.005, 0.010, 0.020};
inline constexpr std::array<double, 4> kSignalCorners = {1000.0, 300.0, 100.0, 30.0};
inline constexpr double kCfc = 60;           // SAE J211-1's class of a barrier face's force (pub)
inline constexpr double kCfcPeriod = 5e-5;   // s, the bins the force is sampled in for it (20 kHz)

// SAE J211-1 appendix C: x filtered at class cfc, sampled every period (s),
// forward and then backward (phaseless).
std::vector<double> CfcFilter(const std::vector<double>& x, double cfc, double period);

class ForceSignal {
 public:
  explicit ForceSignal(double limit) : limit_(limit) {}
  // One physics step of length dt (s) ending at the value f (N, signed).
  void Step(double dt, double f);
  double limit() const { return limit_; }
  double raw_peak() const { return raw_peak_; }
  double over_s() const { return over_s_; }          // time past the limit, in all
  double longest_over_s() const { return longest_; }  // the longest single stretch past it
  double over_impulse() const { return over_impulse_; }  // N s past the limit
  const std::array<double, kSignalWindows.size()>& window_peak() const { return window_peak_; }
  const std::array<double, kSignalCorners.size()>& lowpass_peak() const { return lowpass_peak_; }
  // The peak |force| through CFC 60, and the longest stretch it spends past the limit (s).
  double cfc_peak() const;
  double cfc_longest_over_s() const;

 private:
  double limit_;
  double raw_peak_ = 0, over_s_ = 0, run_ = 0, longest_ = 0, over_impulse_ = 0, time_ = 0;
  // The moving averages: each window's steps (dt, f), its sum of f dt and the time it spans.
  std::array<std::deque<std::pair<double, double>>, kSignalWindows.size()> history_;
  std::array<double, kSignalWindows.size()> sum_{}, span_{};
  std::array<double, kSignalWindows.size()> window_peak_{};
  std::array<std::array<double, 2>, kSignalCorners.size()> stage_{};
  std::array<double, kSignalCorners.size()> lowpass_peak_{};
  std::vector<double> bins_;  // the force's mean over each kCfcPeriod
  double bin_sum_ = 0, bin_time_ = 0;
  std::vector<double> Binned() const;
};

// The net axial joint force (limit kInsertForce) and the drive's (kDriveForce).
struct JointSignals {
  ForceSignal axial{1500.0}, drive{2500.0};
  // The values a record line keeps: for each signal, its raw peak, time past
  // its limit, longest stretch, impulse past it, the window peaks and the
  // low-pass peaks.
  std::vector<double> Values() const;
  static std::vector<std::string> Names();
};

}  // namespace cell::field_placement

#endif  // FIELD_PLACEMENT_JOINT_SIGNAL_H_
