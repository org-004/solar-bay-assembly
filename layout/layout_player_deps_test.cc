// The tests that only play a plan do not depend on the planner or the verifier
// (layout/BUILD.bazel, the genqueries *_reaches_plan, run 214). A path from
// one of them to :layout_plan would rerun it on each edit of layout_replay.cc
// or layout_plan.cc: layout_critical_test 170 to 250 s, physics_run_test 90 s,
// work_zone_test 13 s. Each file is the output of
// somepath(<test>, //layout:layout_plan): empty. A query whose path exists
// shows they are read from a working query.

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

TEST(LayoutPlayerDeps, LayoutCriticalTestDoesNotDependOnThePlanner) {
  const std::string path = ReadFile("layout/layout_critical_test_reaches_plan");
  EXPECT_TRUE(path.empty()) << "layout_critical_test reaches //layout:layout_plan again:\n" << path;
}

TEST(LayoutPlayerDeps, WorkZoneTestDoesNotDependOnThePlanner) {
  const std::string path = ReadFile("layout/work_zone_test_reaches_plan");
  EXPECT_TRUE(path.empty()) << "work_zone_test reaches //layout:layout_plan again:\n" << path;
}

TEST(LayoutPlayerDeps, PhysicsRunTestDoesNotDependOnThePlanner) {
  const std::string path = ReadFile("layout/physics_run_test_reaches_plan");
  EXPECT_TRUE(path.empty()) << "physics_run_test reaches //layout:layout_plan again:\n" << path;
}

// Run 226: the checker's report as a file is checked apart from the planner and
// the verifier: a path to :layout_plan would rerun its 86 s on each replay edit.
TEST(LayoutPlayerDeps, CheckReportFileTestDoesNotDependOnThePlanner) {
  const std::string path = ReadFile("layout/check_report_file_test_reaches_plan");
  EXPECT_TRUE(path.empty()) << "check_report_file_test reaches //layout:layout_plan again:\n"
                            << path;
}

TEST(LayoutPlayerDeps, TheQueryFindsAPathThatExists) {
  const std::string path = ReadFile("layout/layout_critical_test_reaches_player");
  EXPECT_NE(path.find("//layout:layout_player"), std::string::npos) << path;
}

}  // namespace
