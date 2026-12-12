// The checker's row of a fastener waiting at its work pose while its part
// comes down (task 476, layout/layout_seat_pairs.h, SeatRows): it passes on
// line K's seat candidate and fails when the waiting tool stands inside the
// working zone's 15 mm of the module coming down to it.

#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include <optional>
#include <string>
#include <vector>

#include <gtest/gtest.h>

#include "layout/layout.h"
#include "layout/layout_check.h"
#include "layout/layout_model.h"

namespace cell::layout {
namespace {

Layout Named(const std::string& name) {
  const char* dir = std::getenv("LAYOUT_DIR");
  std::string error;
  const std::optional<Layout> layout = LoadLayout(
      std::string(dir != nullptr ? dir : "rover_cell/layouts") + "/" + name + ".json", &error);
  EXPECT_TRUE(layout.has_value()) << error;
  return layout.value_or(Layout{});
}

// The seat rows of the module sets and their rivets only (the rails' are the
// same code; the test keeps to one kind for time).
std::vector<CheckRow> SeatRowsOf(const Layout& layout) {
  CheckOptions options;
  options.checks = {"approach"};
  options.work_kinds = {"module_set", "rivet"};
  const CheckReport report = CheckLayout(layout, ModelPaths::FromEnvironment(), options);
  EXPECT_TRUE(report.error.empty()) << report.error;
  std::vector<CheckRow> rows;
  for (const CheckRow& r : report.rows) {
    if (r.item.find("seat rivet") != std::string::npos) rows.push_back(r);
  }
  return rows;
}

TEST(SeatRows, PassOnLineKsSeatCandidate) {
  const std::vector<CheckRow> rows = SeatRowsOf(Named("rover_cell_line_k_seat"));
  ASSERT_EQ(rows.size(), 36u);  // Four rivets of each of nine modules.
  double least = 1.0;
  for (const CheckRow& r : rows) least = std::min(least, r.figure);
  std::printf("least seat figure on line K's seat candidate: %.4f m\n", least);
  for (const CheckRow& r : rows) {
    EXPECT_TRUE(r.pass) << r.item << ": " << r.figure << " " << r.detail;
    EXPECT_DOUBLE_EQ(r.limit, 0.015) << r.item;  // C16's working clearance.
    EXPECT_GE(r.figure, 0.015) << r.item;
  }
}

TEST(SeatRows, FailAToolWaitingInsideFifteenMillimetresOfTheModule) {
  // The rivet tool's body 95 mm taller, its top 5 mm short of the nose's tip:
  // the tool waiting at its hole then stands within 15 mm of the module's
  // flange as the module comes down onto the nose.
  Layout layout = Named("rover_cell_line_k_seat");
  int changed = 0;
  for (ArmUse& arm : layout.arms) {
    for (Tool& tool : arm.tools) {
      if (tool.name != "rivet_tool") continue;
      for (Box& box : tool.boxes) {
        if (box.name != "body") continue;
        box.size[2] += 0.095;
        box.pos[2] += 0.095 / 2.0;
        ++changed;
      }
    }
  }
  ASSERT_EQ(changed, 4);
  const std::vector<CheckRow> rows = SeatRowsOf(layout);
  ASSERT_EQ(rows.size(), 36u);
  int failed = 0;
  for (const CheckRow& r : rows) {
    if (r.pass) continue;
    if (failed == 0) std::printf("%s: %.4f m, %s\n", r.item.c_str(), r.figure, r.detail.c_str());
    ++failed;
    EXPECT_LT(r.figure, 0.015) << r.item;
    EXPECT_NE(r.detail.find("rivet_tool_body"), std::string::npos) << r.detail;
  }
  std::printf("%d of 36 seat rows fail\n", failed);
  EXPECT_GT(failed, 0);
}

}  // namespace
}  // namespace cell::layout
