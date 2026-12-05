// layout_check_test does not depend on the planner or the replay
// (layout/BUILD.bazel, genquery layout_check_test_reaches_plan, run 211). It
// reads plans through :layout_plan_data; a path from it to :layout_plan would
// rerun its four shards, about 200 s, on each edit of layout_replay.cc or
// layout_plan.cc. The file is the output of
// somepath(//layout:layout_check_test, //layout:layout_plan): empty. A second
// query whose path exists shows the first is read from a working query.

#include <fstream>
#include <sstream>
#include <string>

#include <gtest/gtest.h>

namespace {

std::string ReadFile(const std::string& path) {
  std::ifstream in(path);
  EXPECT_TRUE(in.good()) << "cannot read " << path;
  std::ostringstream text;
  text << in.rdbuf();
  return text.str();
}

TEST(LayoutPlanDataDeps, LayoutCheckTestDoesNotDependOnThePlanner) {
  const std::string path = ReadFile("layout/layout_check_test_reaches_plan");
  EXPECT_TRUE(path.empty()) << "layout_check_test reaches //layout:layout_plan again:\n" << path;
}

TEST(LayoutPlanDataDeps, TheQueryFindsAPathThatExists) {
  const std::string path = ReadFile("layout/layout_check_test_reaches_plan_data");
  EXPECT_NE(path.find("//layout:layout_plan_data"), std::string::npos) << path;
}

}  // namespace
