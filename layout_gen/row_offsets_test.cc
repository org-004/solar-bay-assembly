// Row offsets: the same for the same seed, within the jitter of the pitch.
#include "layout_gen/row_offsets.h"

#include <cstddef>

#include <gtest/gtest.h>

namespace cell::layout_gen {
namespace {

TEST(RowOffsets, NoRows) {
  EXPECT_TRUE(RowOffsets(0, 5.0, 0.1, 1).empty());
  EXPECT_TRUE(RowOffsets(-3, 5.0, 0.1, 1).empty());
}

TEST(RowOffsets, ExactPitchWithoutJitter) {
  const auto rows = RowOffsets(4, 5.5, 0.0, 7);
  ASSERT_EQ(rows.size(), 4u);
  for (std::size_t i = 0; i < rows.size(); ++i) EXPECT_DOUBLE_EQ(rows[i], 5.5 * static_cast<double>(i));
}

TEST(RowOffsets, SameSeedSameRowsWithinTheJitter) {
  const auto a = RowOffsets(20, 5.0, 0.25, 3);
  const auto b = RowOffsets(20, 5.0, 0.25, 3);
  const auto c = RowOffsets(20, 5.0, 0.25, 4);
  EXPECT_EQ(a, b);
  EXPECT_NE(a, c);
  for (std::size_t i = 0; i < a.size(); ++i) {
    EXPECT_GE(a[i], 5.0 * static_cast<double>(i) - 0.25);
    EXPECT_LT(a[i], 5.0 * static_cast<double>(i) + 0.25);
  }
}

}  // namespace
}  // namespace cell::layout_gen
