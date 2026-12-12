// The tacked stage in physics (task 454, physics/physics_tack.h) on task
// 443's cases: a module on its rails at the 790 mm span, a finish rivet's
// capture at both finish holes at once, the site's 12 m/s gust lifting the
// untacked edge.

#include "physics/physics_tack.h"

#include <cmath>
#include <numbers>

#include <gtest/gtest.h>

namespace cell::layout {
namespace {

constexpr double kGateMm = 0.67;  // The finish rivet's grip spare (captures.csv, tack_lift_gap).

// A module whose tacks are `tack`, its two finish rivets captured together
// from 1 s to 4.3 s, in a steady gust of `gust` (at the module) lifting it,
// blowing towards +y (the uplift's centre towards -y).
TackStageInput Case(std::array<bool, 4> tack, double gust, double up_n) {
  TackStageInput in;
  for (int h = 0; h < 4; ++h)
    in.holes[h] = {(h % 2 == 0 ? -0.395 : 0.395), (h / 2 == 0 ? -0.548 : 0.548)};
  in.tack = tack;
  in.release = 10.0;
  in.end = 14.6;
  for (int h = 0; h < 4; ++h) {
    if (tack[h]) continue;
    TackStageInput::Finish f;
    f.hole = h;
    f.look = 10.6;
    f.entry = 11.0;
    f.set = 14.3;
    f.side_n = 25.0;
    f.side_dir = std::numbers::pi / 2.0;
    f.up_n = up_n;
    in.finishes.push_back(f);
    in.breaks.push_back({h / 2, h, 14.3, 5.0, 0.0005});
  }
  in.wind.wind_mps = gust;
  in.wind.wind_azimuth = std::numbers::pi / 2.0;
  in.wind.wind_flat_sign = -1.0;
  in.wind.wind_cn = 1.2;
  in.wind.wind_cn_up = 0.85;
  in.wind.wind_cn_down = 0.65;
  in.wind.wind_cp_chord = 0.25;
  in.mu = {0.20, 0.20};
  return in;
}

double MostLift(const TackStageResult& r) {
  double most = 0.0;
  for (const auto& h : r.holes) most = std::max(most, h.lift_rigid_mm);
  return most;
}

const std::array<bool, 4> kOuter = {false, false, true, true};
const std::array<bool, 4> kDiagonal = {true, false, false, true};
const std::array<bool, 4> kOne = {false, false, false, true};

TEST(TackStage, AsPlannedNothingMoves) {
  for (const auto& tack : {kOuter, kDiagonal, kOne}) {
    TackStageInput in = Case(tack, 0.0, 23.0);
    for (auto& f : in.finishes) f.side_n = 12.5;
    for (auto& b : in.breaks) b.impulse_ns = 2.5, b.duration_s = 0.00125;
    const TackStageResult r = RunTackStage(in);
    ASSERT_TRUE(r.ok) << r.error;
    EXPECT_LT(MostLift(r), 0.05);
    for (const auto& h : r.holes) {
      EXPECT_LT(h.pull_n, 1000.0) << h.hole;
      EXPECT_LT(std::hypot(h.entry_dx_mm, h.entry_dy_mm), 1.4) << h.hole;
    }
    EXPECT_LT(r.rail_lift_mm, 0.01);
  }
}

// 443 R3: today's tack tips with the gust and the capture push together; the
// diagonal does not tip; one tack is the worst.
TEST(TackStage, TheGustAndTheCaptureTipTheOuterRailTackNotTheDiagonal) {
  const double gust = 12.0 * 0.781;  // The site's limit at the module's height.
  const TackStageResult outer = RunTackStage(Case(kOuter, gust, 46.0));
  const TackStageResult diagonal = RunTackStage(Case(kDiagonal, gust, 46.0));
  const TackStageResult one = RunTackStage(Case(kOne, gust, 46.0));
  ASSERT_TRUE(outer.ok && diagonal.ok && one.ok);
  EXPECT_GT(MostLift(outer), kGateMm);
  EXPECT_LT(MostLift(diagonal), kGateMm);
  EXPECT_GE(MostLift(one), MostLift(outer));
  // Without the push, today's tack holds the gust (443: 1.51).
  EXPECT_LT(MostLift(RunTackStage(Case(kOuter, gust, 0.0))), kGateMm);
}

// The break's kick lifts a rail only past its strap's preload.
TEST(TackStage, ABreakLiftsItsRailOnlyPastThePreload) {
  TackStageInput in = Case(kOuter, 0.0, 0.0);
  for (auto& b : in.breaks) b.duration_s = 0.002;  // 5 kN peak, under 11 kN.
  EXPECT_LT(RunTackStage(in).rail_lift_mm, 1e-3);
  for (auto& b : in.breaks) b.duration_s = 0.0005;  // 20 kN.
  const TackStageResult r = RunTackStage(in);
  EXPECT_GT(r.rail_lift_mm, 1e-3);
  // Its kick of a millisecond does not pull a set rivet out (averaged over 20 ms).
  for (const auto& h : r.holes) EXPECT_LT(h.pull_n, 1000.0) << h.hole;
}

}  // namespace
}  // namespace cell::layout
