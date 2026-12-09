// Task 388: P1's snapshot moved by the grip IMU (p1_imu.h), checked by hand.
#include "field_placement/p1_imu.h"

#include <cmath>

#include <gtest/gtest.h>

namespace cell::field_placement {
namespace {

constexpr double kPi = 3.14159265358979323846;

TEST(P1Imu, TurnIsTheRatesIntegrated) {
  // 0.2 s at 5 mrad/s about x (pitch), 0.5 ms steps: 1 mrad turned since 0.
  ImuTrack imu;
  for (int k = 1; k <= 400; ++k) imu.Step(k * 0.0005, {0.005, 0.0, 0.0}, 0.0, 0.0005);
  const Mat3 r = imu.TurnSince(0.0), half = imu.TurnSince(0.1);
  EXPECT_NEAR(r[2][1], 0.001, 1e-6);
  EXPECT_NEAR(half[2][1], 0.0005, 1e-6);
  EXPECT_NEAR(r[0][1], 0.0, 1e-9);
}

TEST(P1Imu, SnapshotMovedAsTheBayTurnedAndShifted) {
  // The bay (its grip at the origin, the end face 5 m behind, the far point
  // 5 m ahead) pitched by 1 mrad and 2 mm along at the capture against now.
  // A fixed point the camera saw then reads now as the frames give it.
  const double end_y = -5.0, far_y = 5.0, along = 0.002;
  const Mat3 r = Rx(0.001);  // the turn from the capture to now
  const Vec3 neck_now{0.001, -0.110, -0.050}, seat_now{-0.020, -0.200, -0.250};
  // Now the bay's frame is the world's; at the capture the grip sat at
  // (0, along, 0) turned by r (its frame then: x_then = r x_now).
  auto seen = [&](Vec3 p_now, double reach) {  // the point in the then-frame of the site at `reach`
    const Vec3 world = Vec3{0, reach, 0} + p_now;
    return r * (world - Vec3{0, along, 0}) - Vec3{0, reach, 0};
  };
  Vec3 neck = seen(neck_now, end_y), seat = seen(seat_now, far_y);
  Mat3 rot = r;  // the neck's rotation seen then (identity now)
  MoveSnapshot(r, along, end_y, far_y, &neck, &rot, &seat);
  EXPECT_NEAR(neck.x, neck_now.x, 1e-9);
  EXPECT_NEAR(neck.y, neck_now.y, 1e-9);
  EXPECT_NEAR(neck.z, neck_now.z, 1e-9);
  EXPECT_NEAR(seat.y, seat_now.y, 1e-9);
  EXPECT_NEAR(seat.z, seat_now.z, 1e-9);
  EXPECT_NEAR(rot[2][1], 0.0, 1e-12);
}

TEST(P1Imu, AlongFromRestOfOneMode) {
  // x = 2 mm cos(w t) at 3 Hz about its rest on a 1 % slope: the specific
  // force reads g 0.01 - w^2 x. Its displacement at 0.5 s is 2 mm cos(3 pi).
  const double w = 2 * kPi * 3.0;
  ImuTrack imu;
  for (int k = 1; k <= 2000; ++k) {
    const double read = (k - 1) * 0.0005;
    imu.Step(k * 0.0005, {0, 0, 0}, 9.81 * 0.01 - w * w * 0.002 * std::cos(w * read), 0.0005);
  }
  EXPECT_NEAR(imu.AlongFromRest(0.5, 0.0, 3.0), 0.002 * std::cos(w * 0.5), 2e-5);
  EXPECT_NEAR(imu.AlongFromRest(0.25, 0.0, 3.0), 0.002 * std::cos(w * 0.25), 2e-5);
}

TEST(P1Imu, CapturesBackToBackFromTheMotionsEnd) {
  SettleCaptures caps(true, 1.0, 0.3);
  const double p[3] = {0, 0, 0}, q[4] = {1, 0, 0, 0};
  for (int k = 0; k <= 1400; ++k) caps.Step(1.0 + k * 0.0005, p, q, p);  // to 1.70 s
  ASSERT_NE(caps.Pick(1.62), nullptr);
  EXPECT_NEAR(caps.Pick(1.62)->mid, 1.45, 1e-6);  // the second, over by 1.60
  EXPECT_NEAR(caps.Pick(1.2)->mid, 1.15, 1e-6);   // none over: the one under way
}

}  // namespace
}  // namespace cell::field_placement
