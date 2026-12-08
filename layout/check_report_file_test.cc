// The checker's report as a file (layout/layout_report_file.h, run 039): the
// report of one one-posture layout, as its check_report rule in
// BUILD.bazel wrote it, read back equals the one CheckLayout computes here,
// field by field, every field of CheckReport (the verifier's and the
// scorecard's among them); a report of another version of the layout, or of
// another layout, is refused, not used; and every layout with
// one_posture_per_module has its file. //layout:check_report_file_test and its
// weekly twin, apart from :layout_plan since run 226 (they were compiled into
// plan_replay_staged_test, which reran this file's 86 s on every replay edit).

#include <algorithm>
#include <array>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <limits>
#include <optional>
#include <sstream>
#include <string>
#include <vector>

#include <gtest/gtest.h>
#include <nlohmann/json.hpp>

#include "layout/layout.h"
#include "layout/layout_check.h"
#include "layout/layout_model.h"
#include "layout/layout_report_file.h"
#include "layout/layout_sha256.h"

namespace cell::layout {
namespace {

// The first one-posture layout of the rover cell (v26), whose report is
// computed here once more.
constexpr char kSmallest[] = "rover_cell_v1";
// The chosen version's layout, whose report a push makes (run 246: the
// per-push cases read it, the smallest layout's report is weekly). Run 284:
// the chosen line has no one-posture report; v45's stays the reference.
constexpr char kChosen[] = "rover_cell_v16_legs";

std::string LayoutDir() {
  const char* dir = std::getenv("LAYOUT_DIR");
  return dir != nullptr ? dir : "rover_cell/layouts";
}

std::string ReadText(const std::string& path) {
  std::ifstream in(path, std::ios::binary);
  std::stringstream s;
  s << in.rdbuf();
  return s.str();
}

// Equal as doubles, NaN equal to NaN.
bool Same(double a, double b) { return (std::isnan(a) && std::isnan(b)) || a == b; }

bool Same(const std::array<double, 6>& a, const std::array<double, 6>& b) {
  for (size_t i = 0; i < 6; ++i) {
    if (!Same(a[i], b[i])) return false;
  }
  return true;
}

bool Same(const std::vector<std::array<double, 6>>& a,
          const std::vector<std::array<double, 6>>& b) {
  if (a.size() != b.size()) return false;
  for (size_t i = 0; i < a.size(); ++i) {
    if (!Same(a[i], b[i])) return false;
  }
  return true;
}

#define EXPECT_SAME(a, b, where) EXPECT_TRUE(Same((a), (b))) << (where) << ": " #a

// Every field of the two reports, element by element.
void ExpectEqualReports(const CheckReport& got, const CheckReport& want) {
  ASSERT_EQ(got.rows.size(), want.rows.size());
  for (size_t i = 0; i < want.rows.size(); ++i) {
    const CheckRow& g = got.rows[i];
    const CheckRow& w = want.rows[i];
    const std::string at = "row " + std::to_string(i) + " " + w.check + " " + w.item;
    EXPECT_EQ(g.check, w.check) << at;
    EXPECT_EQ(g.item, w.item) << at;
    EXPECT_EQ(g.arm, w.arm) << at;
    EXPECT_EQ(g.tool, w.tool) << at;
    EXPECT_SAME(g.figure, w.figure, at);
    EXPECT_EQ(g.unit, w.unit) << at;
    EXPECT_SAME(g.limit, w.limit, at);
    EXPECT_EQ(g.pass, w.pass) << at;
    EXPECT_EQ(g.detail, w.detail) << at;
  }
  ASSERT_EQ(got.steps.size(), want.steps.size());
  for (size_t i = 0; i < want.steps.size(); ++i) {
    const BayStep& g = got.steps[i];
    const BayStep& w = want.steps[i];
    const std::string at = "step " + std::to_string(i) + " " + w.what;
    EXPECT_EQ(g.number, w.number) << at;
    EXPECT_EQ(g.what, w.what) << at;
    EXPECT_EQ(g.arm, w.arm) << at;
    EXPECT_EQ(g.tool, w.tool) << at;
    EXPECT_EQ(g.part, w.part) << at;
    EXPECT_EQ(g.from, w.from) << at;
    EXPECT_EQ(g.to, w.to) << at;
    EXPECT_SAME(g.time_s, w.time_s, at);
    EXPECT_EQ(g.kind, w.kind) << at;
    EXPECT_EQ(g.index, w.index) << at;
    EXPECT_EQ(g.phase, w.phase) << at;
    EXPECT_EQ(g.tool_after, w.tool_after) << at;
    EXPECT_EQ(g.stage, w.stage) << at;
  }
  EXPECT_SAME(got.bay_time_s, want.bay_time_s, "report");
  EXPECT_EQ(got.time_model, want.time_model);
  EXPECT_SAME(got.clearance_m, want.clearance_m, "report");
  EXPECT_SAME(got.joint_margin_deg, want.joint_margin_deg, "report");
  ASSERT_EQ(got.points.size(), want.points.size());
  for (size_t i = 0; i < want.points.size(); ++i) {
    const SolvedPoint& g = got.points[i];
    const SolvedPoint& w = want.points[i];
    const std::string at = "point " + std::to_string(i) + " " + w.item + " " + w.stage;
    EXPECT_EQ(g.kind, w.kind) << at;
    EXPECT_EQ(g.index, w.index) << at;
    EXPECT_EQ(g.item, w.item) << at;
    EXPECT_EQ(g.arm, w.arm) << at;
    EXPECT_EQ(g.tool, w.tool) << at;
    EXPECT_EQ(g.held_approach, w.held_approach) << at;
    EXPECT_EQ(g.held_work, w.held_work) << at;
    EXPECT_EQ(g.held_retreat, w.held_retreat) << at;
    EXPECT_SAME(g.track, w.track, at);
    EXPECT_SAME(g.work_deg, w.work_deg, at);
    EXPECT_SAME(g.approach_deg, w.approach_deg, at);
    EXPECT_SAME(g.retreat_deg, w.retreat_deg, at);
    EXPECT_EQ(g.work_reached, w.work_reached) << at;
    EXPECT_EQ(g.approach_reached, w.approach_reached) << at;
    EXPECT_EQ(g.retreat_reached, w.retreat_reached) << at;
    EXPECT_SAME(g.approach_leg_deg, w.approach_leg_deg, at);
    EXPECT_SAME(g.retreat_leg_deg, w.retreat_leg_deg, at);
    EXPECT_SAME(g.approach_length_m, w.approach_length_m, at);
    EXPECT_SAME(g.retreat_length_m, w.retreat_length_m, at);
    EXPECT_EQ(g.stage, w.stage) << at;
  }
  ASSERT_EQ(got.tool_changes.size(), want.tool_changes.size());
  for (size_t i = 0; i < want.tool_changes.size(); ++i) {
    const std::string at = "tool change of " + want.tool_changes[i].arm;
    EXPECT_EQ(got.tool_changes[i].arm, want.tool_changes[i].arm) << at;
    EXPECT_SAME(got.tool_changes[i].deg, want.tool_changes[i].deg, at);
    EXPECT_EQ(got.tool_changes[i].reached, want.tool_changes[i].reached) << at;
  }
  ASSERT_EQ(got.phases.size(), want.phases.size());
  for (size_t i = 0; i < want.phases.size(); ++i) {
    EXPECT_EQ(got.phases[i].first, want.phases[i].first);
    EXPECT_SAME(got.phases[i].second, want.phases[i].second, want.phases[i].first);
  }
  ASSERT_EQ(got.postures.size(), want.postures.size());
  for (size_t i = 0; i < want.postures.size(); ++i) {
    const PostureChanges& g = got.postures[i];
    const PostureChanges& w = want.postures[i];
    const std::string at = "postures of " + w.arm;
    EXPECT_EQ(g.arm, w.arm) << at;
    EXPECT_SAME(g.largest_s, w.largest_s, at);
    EXPECT_EQ(g.from, w.from) << at;
    EXPECT_EQ(g.to, w.to) << at;
    EXPECT_EQ(g.above_2s, w.above_2s) << at;
  }
  EXPECT_EQ(got.pass, want.pass);
  EXPECT_EQ(got.error, want.error);
}

std::string PathOf(const std::string& name) { return LayoutDir() + "/" + name + ".json"; }

TEST(CheckReportFile, ReadBackEqualsWhatTheCheckerComputes) {
  std::string why;
  const std::optional<Layout> layout = LoadLayout(PathOf(kSmallest), &why);
  ASSERT_TRUE(layout.has_value()) << why;
  ASSERT_TRUE(HasOnePosturePerModule(*layout));
  const std::string sha = Sha256OfFile(PathOf(kSmallest));
  const std::optional<CheckReport> read =
      ReadCheckReportFile(ReportDir() + "/" + kSmallest + ".json", kSmallest, sha, &why);
  ASSERT_TRUE(read.has_value()) << why;
  const CheckReport computed = CheckLayout(*layout, ModelPaths::FromEnvironment());
  ASSERT_TRUE(computed.pass);
  // The report is not trivial: the poses of every point with their legs.
  EXPECT_GT(computed.points.size(), 100u);
  EXPECT_GT(computed.rows.size(), 900u);
  ExpectEqualReports(*read, computed);
  // And what CheckReportOf gives the tests is that file.
  const std::optional<CheckReport> of =
      CheckReportOf(*layout, sha, ModelPaths::FromEnvironment(), ReportDir(), &why);
  ASSERT_TRUE(of.has_value()) << why;
  ExpectEqualReports(*of, computed);
}

TEST(CheckReportFile, ATextRoundTripKeepsEveryNumberAndTheNonFiniteOnes) {
  CheckReport r;
  CheckRow row;
  row.check = "clearance";
  row.figure = 0.1 + 0.2;  // Not a short decimal.
  row.limit = std::numeric_limits<double>::infinity();
  r.rows.push_back(row);
  row.figure = std::nan("");
  row.limit = -std::numeric_limits<double>::infinity();
  r.rows.push_back(row);
  SolvedPoint p;
  p.work_deg = {1.0 / 3.0, -2.0 / 7.0, 1e-300, 5e-324, 179.99999999999997, 0.0};
  p.approach_leg_deg = {p.work_deg, p.work_deg};
  r.points.push_back(p);
  r.phases = {{"tube in", 12.345678901234567}};
  std::string why;
  const std::optional<CheckReport> back =
      CheckReportFromJson(CheckReportToJson(r, "x", "abc"), "x", "abc", &why);
  ASSERT_TRUE(back.has_value()) << why;
  ExpectEqualReports(*back, r);
}

TEST(CheckReportFile, AReportOfAnotherVersionOrLayoutIsRefused) {
  const std::string sha = Sha256OfFile(PathOf(kChosen));
  const std::string text = ReadText(ReportDir() + "/" + kChosen + ".json");
  ASSERT_FALSE(text.empty());
  std::string why;
  ASSERT_TRUE(CheckReportFromJson(text, kChosen, sha, &why).has_value()) << why;
  // The layout file changed since the report was made.
  const std::string other(64, '0');
  why.clear();
  EXPECT_FALSE(CheckReportFromJson(text, kChosen, other, &why).has_value());
  EXPECT_NE(why.find("another version"), std::string::npos) << why;
  // The file claims another version than the layout as it is.
  std::string tampered = text;
  const size_t at = tampered.find(sha);
  ASSERT_NE(at, std::string::npos);
  tampered.replace(at, sha.size(), other);
  why.clear();
  EXPECT_FALSE(CheckReportFromJson(tampered, kChosen, sha, &why).has_value());
  EXPECT_NE(why.find("another version"), std::string::npos) << why;
  // Another layout's report under this name.
  why.clear();
  EXPECT_FALSE(CheckReportFromJson(text, "rover_cell_v2", sha, &why).has_value());
  EXPECT_NE(why.find("not rover_cell_v2"), std::string::npos) << why;
  // What the tests call refuses it too, and a layout whose file changed gets
  // no report, not a stale one.
  const std::optional<Layout> layout = LoadLayout(PathOf(kChosen), &why);
  ASSERT_TRUE(layout.has_value()) << why;
  why.clear();
  EXPECT_FALSE(
      CheckReportOf(*layout, other, ModelPaths::FromEnvironment(), ReportDir(), &why).has_value());
  EXPECT_NE(why.find("another version"), std::string::npos) << why;
}

// WEEKLY_CHECK_REPORTS names, space-separated, the layouts whose reports are
// made only in the weekly run (bazel/check_reports.bzl, WEEKLY_ONE_POSTURE_LAYOUTS;
// run 177): a push's target does not have their files, so it leaves them out
// here, and the weekly target, without the variable, reads every file.
TEST(CheckReportFile, EveryOnePostureLayoutHasItsFile) {
  std::vector<std::string> weekly;
  {
    const char* env = std::getenv("WEEKLY_CHECK_REPORTS");
    std::istringstream words(env != nullptr ? env : "");
    for (std::string w; words >> w;) weekly.push_back(w);
  }
  int one_posture = 0;
  for (const std::string& name : ListLayouts(LayoutDir())) {
    std::string why;
    const std::optional<Layout> layout = LoadLayout(PathOf(name), &why);
    ASSERT_TRUE(layout.has_value()) << name << ": " << why;
    if (!HasOnePosturePerModule(*layout)) continue;
    ++one_posture;
    if (std::find(weekly.begin(), weekly.end(), name) != weekly.end()) continue;
    const std::optional<CheckReport> r = ReadCheckReportFile(
        ReportDir() + "/" + name + ".json", name, Sha256OfFile(PathOf(name)), &why);
    EXPECT_TRUE(r.has_value()) << name << ": " << why
                               << " (add the layout to ONE_POSTURE_LAYOUTS in bazel/check_reports.bzl)";
  }
  EXPECT_GE(one_posture, 3);
}

// Runs 225 and 246: PER_PUSH_CHECK_REPORTS names, space-separated, the layouts
// whose reports a push makes (bazel/check_reports.bzl,
// PER_PUSH_ONE_POSTURE_LAYOUTS). Every one-posture layout of the chosen
// version (status "chosen" in rover_cell/versions.json, its bay of 8 included)
// is among them, so the chosen version is checked on every push, and nothing
// else is: a candidate's report is made in the weekly run, so a candidate
// added to versions.json costs a push nothing.
TEST(CheckReportFile, EveryInPlayLayoutIsPerPush) {
  const char* env = std::getenv("PER_PUSH_CHECK_REPORTS");
  ASSERT_NE(env, nullptr) << "PER_PUSH_CHECK_REPORTS is not set";
  std::vector<std::string> per_push;
  {
    std::istringstream words(env);
    for (std::string w; words >> w;) per_push.push_back(w);
  }
  const char* versions_env = std::getenv("VERSIONS_JSON");
  const std::string versions_path =
      versions_env != nullptr ? versions_env : "rover_cell/versions.json";
  const nlohmann::json versions = nlohmann::json::parse(ReadText(versions_path), nullptr, false);
  ASSERT_FALSE(versions.is_discarded()) << versions_path;
  auto stem = [](const std::string& path) {
    const size_t slash = path.rfind('/');
    std::string name = slash == std::string::npos ? path : path.substr(slash + 1);
    return name.substr(0, name.rfind(".json"));
  };
  std::vector<std::string> in_play;
  // Run 284: a chosen version with no one-posture layout (a line) keeps the
  // newest version that has one per push, the reference of the push's cases.
  std::vector<std::string> reference;
  int checked = 0;
  for (const nlohmann::json& v : versions.at("versions")) {
    const std::string status = v.value("status", "");
    std::vector<std::string> names;
    if (v.contains("layout")) names.push_back(stem(v["layout"].at("path").get<std::string>()));
    if (v.contains("m8") && v["m8"].is_object() && v["m8"].contains("layout")) {
      names.push_back(stem(v["m8"]["layout"].at("path").get<std::string>()));
    }
    if (status != "chosen") {
      bool one_posture = !names.empty();
      for (const std::string& name : names) {
        std::string why;
        const std::optional<Layout> layout = LoadLayout(PathOf(name), &why);
        one_posture = one_posture && layout.has_value() && HasOnePosturePerModule(*layout);
      }
      if (one_posture) reference = names;
      continue;
    }
    for (const std::string& name : names) {
      in_play.push_back(name);
      std::string why;
      const std::optional<Layout> layout = LoadLayout(PathOf(name), &why);
      ASSERT_TRUE(layout.has_value()) << name << ": " << why;
      if (!HasOnePosturePerModule(*layout)) continue;
      ++checked;
      EXPECT_NE(std::find(per_push.begin(), per_push.end(), name), per_push.end())
          << v.value("id", "") << " (" << status << ") has " << name
          << ": add it to PER_PUSH_ONE_POSTURE_LAYOUTS in bazel/check_reports.bzl";
    }
  }
  if (checked == 0) {
    for (const std::string& name : reference) {
      in_play.push_back(name);
      ++checked;
      EXPECT_NE(std::find(per_push.begin(), per_push.end(), name), per_push.end())
          << name << " is the reference of a chosen line: keep it in PER_PUSH_ONE_POSTURE_LAYOUTS";
    }
  }
  EXPECT_GT(checked, 0);
  for (const std::string& name : per_push) {
    EXPECT_NE(std::find(in_play.begin(), in_play.end(), name), in_play.end())
        << name << " is made on every push but is not the chosen version's: take it out of "
        << "PER_PUSH_ONE_POSTURE_LAYOUTS in bazel/check_reports.bzl, and its cases into "
        << "the weekly filters";
  }
}

}  // namespace
}  // namespace cell::layout
