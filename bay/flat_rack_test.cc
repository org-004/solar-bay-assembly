// Checks the 20 ft flat racks the rover cell stands on (bay/flat_rack.h,
// fr::twenty): their figures, places and envelopes, without a model file:
// layout/layout_model.cc draws them.
//
//   bazel test //bay:flat_rack_test --test_output=all

#include <string>
#include <vector>

#include <Eigen/Core>
#include <gtest/gtest.h>

#include "bay/flat_rack.h"

namespace {

namespace fr = cell::flat_rack;
using fr::Box;

constexpr double kTol = 1e-9;

// The 20 ft flat racks (fr::twenty).
TEST(TwentyFootRacks, FiguresAreTheSourcesAndTheDerivedOnes) {
  namespace tw = fr::twenty;
  EXPECT_NEAR(tw::kLength, 6.058, kTol);
  EXPECT_NEAR(tw::kWidth, 2.438, kTol);
  EXPECT_NEAR(tw::kDeckHeight, 0.370, kTol);
  EXPECT_NEAR(tw::kHeight, 2.896, kTol);
  EXPECT_NEAR(tw::kTareMass, 2900.0, kTol);
  // The owner's gate since 2026-12-09 (run 413: a tandem LCG rollback's drive
  // tandem binds at 10,808 kg; the owner set 10,700).
  EXPECT_NEAR(fr::kTransitMassLimitKg, 10700.0, kTol);
  EXPECT_NEAR(tw::PairHalfWidth(0.025), 2.4505, kTol);
}

TEST(TwentyFootRacks, EachRackIsWhereTheFrameSaysAndInsideItsEnvelope) {
  namespace tw = fr::twenty;
  for (bool b : {false, true}) {
    const Eigen::Vector2d c = tw::RackCentre(b);
    EXPECT_NEAR(c.x(), (b ? 1.0 : -1.0) * (0.0125 + 1.219), kTol);
    EXPECT_NEAR(c.y(), 0.0, kTol);
    const std::vector<Box> members = tw::Members(b);
    EXPECT_EQ(members.size(), 5u);
    Eigen::Vector3d lo = Eigen::Vector3d::Constant(1e9);
    Eigen::Vector3d hi = Eigen::Vector3d::Constant(-1e9);
    const Box env = tw::TransportEnvelope(b);
    for (const Box& m : members) {
      lo = lo.cwiseMin(m.centre - m.half_size);
      hi = hi.cwiseMax(m.centre + m.half_size);
      EXPECT_LE(m.centre.z() + m.half_size.z(), tw::kDeckHeight + kTol) << m.name;
      for (int axis = 0; axis < 3; ++axis) {
        EXPECT_GE(m.centre[axis] - m.half_size[axis],
                  env.centre[axis] - env.half_size[axis] - kTol) << m.name;
        EXPECT_LE(m.centre[axis] + m.half_size[axis],
                  env.centre[axis] + env.half_size[axis] + kTol) << m.name;
      }
    }
    EXPECT_NEAR(hi.x() - lo.x(), 2.438, kTol);
    EXPECT_NEAR(hi.y() - lo.y(), 6.058, kTol);
    EXPECT_NEAR(lo.z(), 0.0, kTol);
    // The long sides face each other across the nominal gap.
    EXPECT_NEAR(b ? lo.x() : hi.x(), b ? 0.0125 : -0.0125, kTol);
    const Box above = tw::CellEnvelope(b);
    EXPECT_NEAR(above.centre.z() - above.half_size.z(), tw::kDeckHeight, kTol);
    EXPECT_NEAR(above.centre.z() + above.half_size.z(), 2.896, kTol);
  }
}

TEST(TwentyFootRacks, RackBMovesByItsShiftAndRackAStays) {
  namespace tw = fr::twenty;
  EXPECT_NEAR(tw::RackCentre(true, 0.025, 0.02, -0.03).x(), 1.2315 + 0.02, kTol);
  EXPECT_NEAR(tw::RackCentre(true, 0.025, 0.02, -0.03).y(), -0.03, kTol);
  EXPECT_NEAR(tw::RackCentre(false, 0.025, 0.02, -0.03).x(), -1.2315, kTol);
  EXPECT_NEAR(tw::Members(true, 0.025, 0.0, 0.025)[0].centre.y(), 0.025, kTol);
}

}  // namespace
