// The catalogue's payload curves (task 332): the KR 10 R1100-2's diagram holds
// line K's 8 kg rivet head at its centre and refuses it where the diagram does.
//   bazel test //arm:arm_catalog_test

#include "arm/arm_catalog.h"

#include <gtest/gtest.h>

namespace cell::layout {
namespace {

TEST(ArmCatalog, Kr10CurvesHoldTheRivetHead) {
  const ArmModel* kr10 = FindArmModel("kr10_r1100_2");
  ASSERT_NE(kr10, nullptr);
  // 8 kg at Lz 102 mm on the axis: inside the 8 kg curve (Lz 155 mm on the axis).
  const PayloadCurve* c = CurveHolding(*kr10, 8.0, 0.102, 0.0);
  ASSERT_NE(c, nullptr);
  EXPECT_DOUBLE_EQ(c->kg, 8.0);
  // The lightest curve that holds it is kept: 7 kg there is the 7 kg curve's.
  EXPECT_DOUBLE_EQ(CurveHolding(*kr10, 7.0, 0.102, 0.0)->kg, 7.0);
  // Beyond the 8 kg curve's end on the axis, or its flat part across.
  EXPECT_EQ(CurveHolding(*kr10, 8.0, 0.160, 0.0), nullptr);
  EXPECT_EQ(CurveHolding(*kr10, 8.0, 0.050, 0.130), nullptr);
  // Above the heaviest curve: none.
  EXPECT_EQ(CurveHolding(*kr10, 11.0, 0.0, 0.0), nullptr);
  // The other arms carry no curves.
  EXPECT_EQ(CurveHolding(*FindArmModel("kr20_r1810_2"), 8.0, 0.0, 0.0), nullptr);
}

}  // namespace
}  // namespace cell::layout
