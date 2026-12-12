// Row travel: legs timed as rest-to-rest trapezoids, checked by hand.
#include "field_placement/row_travel.h"

#include <limits>

#include <gtest/gtest.h>

namespace cell::field_placement {
namespace {

TEST(RowTravel, NothingToDrive) {
  EXPECT_EQ(RowTravelTime({}, 1.0, 1.0), 0.0);
  EXPECT_EQ(RowTravelTime({3.0}, 1.0, 1.0), 0.0);
}

TEST(RowTravel, TriangleAndTrapezoidLegs) {
  // 1 m at 1 m/s and 1 m/s^2: accelerate 0.5 m, brake 0.5 m, 2 s.
  // 4 m: 1 s up (0.5 m), 3 s at speed, 1 s down (0.5 m), 5 s. Back 1 m: 2 s.
  const auto t = RowTravelTime({0.0, 1.0, 5.0, 4.0}, 1.0, 1.0);
  ASSERT_TRUE(t.has_value());
  EXPECT_NEAR(*t, 9.0, 1e-9);
}

TEST(RowTravel, RefusesBadLimits) {
  EXPECT_FALSE(RowTravelTime({0.0, 1.0}, 0.0, 1.0).has_value());
  EXPECT_FALSE(RowTravelTime({0.0, 1.0}, 1.0, -1.0).has_value());
  EXPECT_FALSE(RowTravelTime({0.0}, std::numeric_limits<double>::infinity(), 1.0).has_value());
  EXPECT_FALSE(
      RowTravelTime({0.0, std::numeric_limits<double>::quiet_NaN()}, 1.0, 1.0).has_value());
}

}  // namespace
}  // namespace cell::field_placement
