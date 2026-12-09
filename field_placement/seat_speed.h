// Task 383: P6's seat speed from the gap the camera sees, not from the
// command's place alone (docs/seat-creep/, task 363).
//
// The slide brakes to seat_speed (2 mm/s) seat_zone (0.7 mm) short of the
// shoulder by the command's place. After the brake the end rings about its
// command (about 2.6 Hz, +-0.3 mm) and the surge damper's share decays, so
// the rim may still be 0.3-0.5 mm from the shoulder when the command is
// already crawling: 2 mm/s then needs 0.24-0.33 s more (the creep; P6 >
// 1.75 s in 39-70 of 100 draws of the 8-module bay). A shorter zone removes
// it but meets the shoulder before the end's ring has turned (8 @ 500, 363).
//
// Task 383 tried three sensed variants (docs/seat-creep/383/README.md); none
// held 8 @ 500 within its limits with a gain on --mix of 0.10 s or more, so
// every one is off here and reachable only through the environment probes in
// placement_control.cc (SG gain, SZ camera seat zone, RB/RW/HOLD rate gate).
//
// Variant G: inside the seat zone and before the shoulder's touch, the command
// crawls at seat_speed plus a gain on the gap the camera still sees over
// kSeatServoOnset (less the way made over its latency): a crawl that ends
// at seat_speed as the rim reaches the seat, whatever the ring left.
#ifndef FIELD_PLACEMENT_SEAT_SPEED_H_
#define FIELD_PLACEMENT_SEAT_SPEED_H_

#include <algorithm>
#include <array>
#include <deque>
#include <cmath>

namespace cell::field_placement {

inline constexpr double kSeatServoGain = 0.0;       // 1/s, speed per gap (ours; off: task 383 landed nothing)
inline constexpr double kSeatServoOnset = 0.00005;  // m over seat_gap: from here the crawl is seat_speed (ours)

// The command's speed cap in the seat zone: zone_cap (seat_speed there) raised
// by gain x the camera's gap ahead (m, over seat_gap, lead taken off) beyond
// the onset, at most up to the pre-seat speed. Outside the zone (zone_cap
// above seat_speed), after the touch or without a camera gap: zone_cap.
inline double SeatServoCap(double zone_cap, double seat_speed, double pre_seat_speed, double ahead, bool cam,
                           bool touched, double gain = kSeatServoGain, double onset = kSeatServoOnset) {
  if (gain <= 0 || !cam || touched || zone_cap > seat_speed) return zone_cap;
  return std::max(zone_cap, std::min(pre_seat_speed, seat_speed + gain * std::max(0.0, ahead - onset)));
}


// Variant S (task 383): the seat zone on the camera's gap. Within onset (m)
// of seat_gap (the lead taken off) the cap is seat_speed; farther out it may
// rise at the braking that takes pre_seat_speed to seat_speed in one period
// (decel, m/s^2), so the brake ends where the end is, not where its command is.
inline double SensedSeatCap(double seat_speed, double ahead, double onset, double decel) {
  return std::sqrt(seat_speed * seat_speed + 2 * decel * std::max(0.0, ahead - onset));
}

// The camera's rim gap's rate (m/s) over the last window (s): a line
// through the gaps since, least squares. It keeps samples up to 0.1 s old.
class GapRate {
 public:
  GapRate() = default;
  explicit GapRate(double keep) : keep_(keep) {}
  void Add(double t, double gap) {
    samples_.push_back({t, gap});
    while (!samples_.empty() && samples_.front()[0] < t - keep_) samples_.pop_front();
  }
  double Range(double window) const {
    double lo = 1e18, hi = -1e18;
    for (const auto& s : samples_) if (s[0] >= samples_.back()[0] - window) { lo = std::min(lo, s[1]); hi = std::max(hi, s[1]); }
    return hi - lo;
  }
  bool Rate(double window, double* rate) const {
    if (samples_.empty()) return false;
    const double since = samples_.back()[0] - window;
    double n = 0, st = 0, sg = 0, stt = 0, stg = 0;
    for (const auto& s : samples_) {
      if (s[0] < since) continue;
      n += 1;
      st += s[0];
      sg += s[1];
      stt += s[0] * s[0];
      stg += s[0] * s[1];
    }
    const double den = n * stt - st * st;
    if (n < 3 || den <= 0) return false;
    *rate = (n * stg - st * sg) / den;
    return true;
  }
  void Clear() { samples_.clear(); }

 private:
  double keep_ = 0.1;
  std::deque<std::array<double, 2>> samples_;
};

}  // namespace cell::field_placement

#endif  // FIELD_PLACEMENT_SEAT_SPEED_H_
