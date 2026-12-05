// check_layout does not depend on the planner (layout/BUILD.bazel, genquery
// check_layout_reaches_plan, run 207). Every check_report_* action runs
// check_layout, so a path from it to :layout_plan would make every report
// again on each edit of the planner or the replay, about 75% of tools/check.sh's
// 1,300 s after such an edit. The file is the output of
// somepath(//layout:check_layout, //layout:layout_plan): empty. A second query
// whose path exists shows the first is read from a working query.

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

TEST(CheckLayoutDeps, DoesNotDependOnThePlanner) {
  const std::string path = ReadFile("layout/check_layout_reaches_plan");
  EXPECT_TRUE(path.empty()) << "check_layout reaches //layout:layout_plan again:\n" << path;
}

TEST(CheckLayoutDeps, TheQueryFindsAPathThatExists) {
  const std::string path = ReadFile("layout/check_layout_reaches_check");
  EXPECT_NE(path.find("//layout:layout_check"), std::string::npos) << path;
}

}  // namespace
