// The layout checker on the rover layouts: the reference layout's report,
// and copies of it broken in memory, one check at a time, which must fail
// that check; the choice of kinds of check; work divided among arms; the
// approach rows; the margins; the stages. The reference is rover_cell_v1,
// the first registered version of the rover cell (one module arm, two pin
// arms, one bolt arm); the chosen layout is rover_cell_v4. Both are worked in
// three stages, so most rows of a point carry their stage ("stage 2: ...");
// FindRow finds a row by its item with or without the stage.

#include "layout/layout_check.h"

#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <array>
#include <fstream>
#include <map>
#include <optional>
#include <set>
#include <string>
#include <tuple>
#include <vector>

#include <Eigen/Core>
#include <Eigen/Geometry>
#include <gtest/gtest.h>
#include <mujoco/mujoco.h>
#include <nlohmann/json.hpp>

#include "arm/arm_catalog.h"
#include "bay/bay_hardware.h"
#include "bay/bay_model.h"
#include "layout/layout.h"
#include "layout/layout_model.h"
#include "layout/layout_plan_data.h"
#include "layout/layout_report_file.h"
#include "layout/layout_scene.h"
#include "layout/layout_stages.h"
#include "core/mj_handles.h"

namespace cell::layout {
namespace {

std::string Dir() {
  const char* dir = std::getenv("LAYOUT_DIR");
  return dir != nullptr ? dir : "rover_cell/layouts";
}

Layout Reference() {
  std::string error;
  const std::optional<Layout> layout = LoadLayout(Dir() + "/rover_cell_v1.json", &error);
  EXPECT_TRUE(layout.has_value()) << error;
  return layout.value_or(Layout{});
}

ModelPaths Paths() { return ModelPaths::FromEnvironment(); }

int Failing(const CheckReport& report, const std::string& check) {
  int n = 0;
  for (const CheckRow& r : report.rows) n += r.check == check && !r.pass;
  return n;
}

// The row of the check with the item, or else the first whose item is
// "stage <name>: " and the item.
const CheckRow* FindRow(const CheckReport& report, const std::string& check,
                        const std::string& item) {
  for (const CheckRow& r : report.rows) {
    if (r.check == check && r.item == item) return &r;
  }
  for (const CheckRow& r : report.rows) {
    if (r.check != check || r.item.rfind("stage ", 0) != 0) continue;
    const size_t colon = r.item.find(": ");
    if (colon != std::string::npos && r.item.substr(colon + 2) == item) return &r;
  }
  return nullptr;
}

// A row's item without its stage.
std::string Unstaged(const std::string& item) {
  if (item.rfind("stage ", 0) != 0) return item;
  const size_t colon = item.find(": ");
  return colon == std::string::npos ? item : item.substr(colon + 2);
}

std::string Failures(const CheckReport& report) {
  std::string out;
  for (const CheckRow& r : report.rows) {
    if (!r.pass) {
      out += r.check + " " + r.item + " " + std::to_string(r.figure) + " " +
             r.detail + "\n";
    }
  }
  return out;
}

// rover_cell/versions.json names one chosen layout, and it is a layout here.
TEST(LayoutCheck, OneLayoutIsChosen) {
  const std::vector<std::string> names = ListLayouts(Dir());
  ASSERT_FALSE(names.empty());
  std::string error;
  const std::optional<std::string> chosen = ChosenLayout(VersionsPath(), &error);
  ASSERT_TRUE(chosen.has_value()) << error;
  EXPECT_NE(std::find(names.begin(), names.end(), *chosen), names.end()) << *chosen;
}

TEST(LayoutCheck, WorkPointsOfOneBay) {
  const Layout layout = Reference();
  EXPECT_EQ(WorkPoints(layout, "rail_set").size(), 10u);
  EXPECT_EQ(WorkPoints(layout, "strap_bolt").size(), 10u);
  EXPECT_EQ(WorkPoints(layout, "pin").size(), 36u);
  EXPECT_EQ(WorkPoints(layout, "locate").size(), 36u);
  EXPECT_EQ(WorkPoints(layout, "swage").size(), 36u);
  EXPECT_EQ(WorkPoints(layout, "module_set").size(), 9u);
  EXPECT_EQ(WorkPoints(layout, "module_take").size(), 36u);
  EXPECT_EQ(WorkPoints(layout, "rail_take").size(), 10u);
  EXPECT_EQ(WorkPoints(layout, "pins_take").size(), 2u);  // A magazine a pin arm.
  // Module 4's set-down: the centre of its glass top, in the layout.
  const WorkPoint set = WorkPoints(layout, "module_set")[4];
  const Eigen::Vector3d expect =
      Eigen::Vector3d(layout.tube.axis_x, layout.tube.plain_end_y,
                      layout.tube.axis_z) +
      bay::ModulePose(4).translation() +
      Eigen::Vector3d(0, 0, bay::kModuleThickness / 2.0);
  EXPECT_LT((set.pos - expect).norm(), 1e-12);
  EXPECT_LT((set.z - Eigen::Vector3d(0, 0, -1)).norm(), 1e-12);
  EXPECT_TRUE(set.has_x);
  // A pin works 5 mm below the rail's site, from below.
  const WorkPoint pin = WorkPoints(layout, "pin")[4 * 2 + 3];
  EXPECT_EQ(pin.item, "pin 2/3");
  EXPECT_EQ(pin.rail, 3);
  EXPECT_NEAR(pin.pos.z(),
              layout.tube.axis_z + bay::kRailTopHeight - bay::kRailSheet / 2 -
                  0.005,
              1e-12);
  // A bolt works 5 mm short of the ear's mouth, travelling along -X.
  const WorkPoint bolt = WorkPoints(layout, "strap_bolt")[0];
  EXPECT_NEAR(bolt.pos.x(), layout.tube.axis_x + bay::kStrapEarHalfWidth + 0.005,
              1e-12);
  EXPECT_LT((bolt.z - Eigen::Vector3d(-1, 0, 0)).norm(), 1e-12);
  // Standing on their long edge: one pitch further along the pallet's y
  // each take, level, the tool pressing along +y.
  const auto takes = WorkPoints(layout, "module_take");
  EXPECT_NEAR((takes[1].pos - takes[0].pos).norm(), layout.pallets[0].pitch, 1e-12);
  EXPECT_NEAR(takes[0].pos.z(),
              layout.pallets[0].pos[2] + layout.pallets[0].base_height +
                  bay::kModuleWidth / 2.0,
              1e-12);
  EXPECT_NEAR(takes[0].z.z(), 0.0, 1e-12);
  EXPECT_EQ(takes[0].pallet_modules, 36);
}

TEST(LayoutCheck, MoveModel) {
  // The slowest joint sets the time, times 1.5.
  EXPECT_DOUBLE_EQ(JointMoveTime({120, 0, 0, 0, 0, 0}, {120, 1, 1, 1, 1, 1}),
                   1.5);
  EXPECT_DOUBLE_EQ(JointMoveTime({0, 0, 0, 0, 0, 0}, {1, 1, 1, 1, 1, 1}), 0.0);
  EXPECT_DOUBLE_EQ(TrackMoveTime(3.0, 1.5, 1.5), 3.0);
  EXPECT_DOUBLE_EQ(TrackMoveTime(0.0, 1.5, 1.5), 0.0);
  EXPECT_FALSE(TimeModelText().empty());
}

// Two arms side by side, the second one unit behind the first.
TEST(LayoutCheck, SideBySide) {
  // The follower is the slower: the leader's first unit, then all of its.
  EXPECT_DOUBLE_EQ(SideBySide({5, 5, 5}, {10, 10, 10}), 5.0 + 30.0);
  // A slow unit in the middle of both: the follower waits for the leader's
  // unit 1 and then does its own units 1 and 2 (11 + 11), more than either
  // end alone gives (13).
  EXPECT_DOUBLE_EQ(SideBySide({1, 10, 1}, {1, 10, 1}), 22.0);
  // The leader is the slower: all of its, then the follower's last unit.
  EXPECT_DOUBLE_EQ(SideBySide({10, 10, 10}, {2, 2, 3}), 30.0 + 3.0);
  // Never less than either arm alone, never more than the plain sum.
  const std::vector<double> a = {12, 7, 9, 4}, b = {3, 11, 6, 8};
  EXPECT_GE(SideBySide(a, b), 32.0);
  EXPECT_LE(SideBySide(a, b), 32.0 + 28.0);
  EXPECT_DOUBLE_EQ(SideBySide({}, {1}), 0.0);
}

// The whole check of a one-posture layout's file, as the tests read it
// (CheckReportOf, layout/layout_report_file.h): the report its check_report
// rule made with check_layout, which is CheckLayout's.
// CheckReportFile.ReadBackEqualsWhatTheCheckerComputes
// (plan_replay_staged_test) computes v1's and finds it equal to that file
// on every push, so the two whole checks below read the files rather than
// computing them again (run 177: 225 s and 276 s of every push before).
CheckReport ReportOf(const std::string& name) {
  std::string error;
  const std::string path = Dir() + "/" + name + ".json";
  const std::optional<Layout> layout = LoadLayout(path, &error);
  EXPECT_TRUE(layout.has_value()) << name << ": " << error;
  if (!layout) return CheckReport{};
  const std::optional<CheckReport> report =
      CheckReportOf(*layout, Sha256OfFile(path), Paths(), ReportDir(), &error);
  EXPECT_TRUE(report.has_value()) << name << ": " << error;
  if (!report) {
    CheckReport none;
    none.error = name + ": no report: " + error;
    return none;
  }
  return *report;
}

// The whole check of the reference layout.
TEST(LayoutCheck, ReferenceReport) {
  const CheckReport report = ReportOf("rover_cell_v1");
  ASSERT_TRUE(report.error.empty()) << report.error;
  std::map<std::string, int> kinds;
  for (const CheckRow& r : report.rows) ++kinds[r.check];
  for (const char* kind :
       {"transport", "reach", "clearance", "load", "ways", "time"}) {
    EXPECT_GT(kinds[kind], 0) << kind;
  }
  // One reach row per point, every one passing.
  std::set<std::string> items;
  int reach = 0;
  for (const CheckRow& r : report.rows) {
    if (r.check != "reach") continue;
    const std::string kind = Unstaged(r.item).substr(0, Unstaged(r.item).find(' '));
    if (kind == "rail_set" || kind == "strap_bolt" || kind == "pin" ||
        kind == "module_set" || kind == "module_take") {
      ++reach;
      EXPECT_TRUE(items.insert(r.item).second) << r.item;
    }
    EXPECT_TRUE(r.pass) << r.item << ": " << r.detail;
  }
  EXPECT_GE(reach, 101);
  EXPECT_GT(report.bay_time_s, 0.0);
  EXPECT_FALSE(report.steps.empty());
  std::printf("reference failures:\n%s", Failures(report).c_str());
}

// The chosen layout (rover_cell/versions.json) passes every row.
TEST(LayoutCheck, ChosenLayoutPasses) {
  std::string error;
  const std::optional<std::string> name = ChosenLayout(VersionsPath(), &error);
  ASSERT_TRUE(name.has_value()) << error;
  const std::optional<Layout> chosen = LoadLayout(Dir() + "/" + *name + ".json", &error);
  ASSERT_TRUE(chosen.has_value()) << *name << ": " << error;
  const CheckReport report = ReportOf(*name);
  ASSERT_TRUE(report.error.empty()) << report.error;
  EXPECT_TRUE(report.pass) << chosen->name << " fails:\n" << Failures(report);
  std::map<std::string, int> kinds;
  for (const CheckRow& r : report.rows) ++kinds[r.check];
  for (const char* kind :
       {"transport", "reach", "clearance", "load", "ways", "time"}) {
    EXPECT_GT(kinds[kind], 0) << kind;
  }
  int reach = 0;
  for (const CheckRow& r : report.rows) {
    if (r.check != "reach") continue;
    const std::string kind = Unstaged(r.item).substr(0, Unstaged(r.item).find(' '));
    if (kind == "rail_set" || kind == "strap_bolt" || kind == "pin" ||
        kind == "module_set" || kind == "module_take") {
      ++reach;
      EXPECT_TRUE(r.pass) << r.item << ": " << r.detail;
    }
  }
  EXPECT_GE(reach, 101);
}

// Each check made to fail in a copy changed in memory. Each compares with
// the reference under the same options.
CheckReport RunChecks(const Layout& layout, std::vector<std::string> checks,
                std::vector<std::string> work = {}) {
  CheckOptions options;
  options.checks = std::move(checks);
  options.work_kinds = std::move(work);
  return CheckLayout(layout, Paths(), options);
}

TEST(LayoutCheck, TransportFails) {
  const Layout reference = Reference();
  ASSERT_EQ(reference.arms[0].rack, "b");
  const CheckReport before = RunChecks(reference, {"transport"});
  // A stow pose that sticks out: the module arm stretched out across.
  Layout out = reference;
  out.arms[0].stow_joints_deg = {90, -10, 0, 0, 0, 0};
  const CheckReport pose = RunChecks(out, {"transport"});
  // Worse than the reference, and failing.
  const CheckRow* x = FindRow(pose, "transport", "rack b envelope");
  const CheckRow* x0 = FindRow(before, "transport", "rack b envelope");
  ASSERT_NE(x, nullptr);
  ASSERT_NE(x0, nullptr);
  EXPECT_FALSE(x->pass) << x->detail;
  EXPECT_LT(x->figure, x0->figure - 0.5) << x->detail;
  // A mass over the budget: platform b's things weigh the owner's limit
  // more.
  Layout heavy = reference;
  heavy.arms[0].track->mass_kg += 13608.0;
  const CheckReport mass = RunChecks(heavy, {"transport"});
  const CheckRow* m = FindRow(mass, "transport", "rack b mass");
  ASSERT_NE(m, nullptr);
  EXPECT_FALSE(m->pass);
  const CheckRow* m0 = FindRow(before, "transport", "rack b mass");
  ASSERT_NE(m0, nullptr);
  EXPECT_TRUE(m0->pass);
}

TEST(LayoutCheck, ReachFails) {
  const Layout reference = Reference();
  const CheckReport before = RunChecks(reference, {"reach"}, {"rail_set"});
  // The tube 1.5 m further from the module arm, which sets the rails.
  Layout far = reference;
  far.tube.axis_x -= 1.5;
  const CheckReport after = RunChecks(far, {"reach"}, {"rail_set"});
  EXPECT_EQ(Failing(before, "reach"), 0) << Failures(before);
  EXPECT_EQ(Failing(after, "reach"), 10) << Failures(after);
  for (int k = 0; k < bay::kRailCount; ++k) {
    const std::string item = "rail_set " + std::to_string(k);
    const CheckRow* r0 = FindRow(before, "reach", item);
    const CheckRow* r = FindRow(after, "reach", item);
    ASSERT_NE(r0, nullptr) << item;
    ASSERT_NE(r, nullptr) << item;
    EXPECT_TRUE(r0->pass) << item;
    EXPECT_FALSE(r->pass) << item;
    EXPECT_NE(r->detail.find("not reached"), std::string::npos) << r->detail;
  }
}

// A stop, a wait or a stow off the end of the track.
TEST(LayoutCheck, TrackValuesOutsideTheTrackFail) {
  const Layout reference = Reference();
  ASSERT_TRUE(reference.arms[0].track.has_value());
  const double beyond = reference.arms[0].track->hi + 1.0;
  Layout off = reference;
  off.arms[0].stops["module_set"] = {beyond};
  off.arms[0].wait_track = beyond;
  off.arms[0].stow_track = beyond;
  const CheckReport before =
      RunChecks(reference, {"reach", "transport"}, {"module_set"});
  const CheckReport after =
      RunChecks(off, {"reach", "transport"}, {"module_set"});
  for (const char* item : {"module_set 0", "module_set 8"}) {
    const CheckRow* r0 = FindRow(before, "reach", item);
    const CheckRow* r = FindRow(after, "reach", item);
    ASSERT_NE(r0, nullptr);
    ASSERT_NE(r, nullptr);
    EXPECT_TRUE(r0->pass);
    EXPECT_FALSE(r->pass);
    EXPECT_NE(r->detail.find("outside the track's"), std::string::npos)
        << r->detail;
  }
  const std::string arm = reference.arms[0].name;
  const CheckRow* wait0 = FindRow(before, "reach", "wait track " + arm);
  const CheckRow* wait = FindRow(after, "reach", "wait track " + arm);
  const CheckRow* stow0 = FindRow(before, "transport", "stow track " + arm);
  const CheckRow* stow = FindRow(after, "transport", "stow track " + arm);
  ASSERT_NE(wait0, nullptr);
  ASSERT_NE(wait, nullptr);
  ASSERT_NE(stow0, nullptr);
  ASSERT_NE(stow, nullptr);
  EXPECT_TRUE(wait0->pass);
  EXPECT_TRUE(stow0->pass);
  EXPECT_FALSE(wait->pass);
  EXPECT_FALSE(stow->pass);
  EXPECT_NEAR(wait->figure, -1.0, 1e-9);
}

Tool* FindToolIn(Layout* layout, const std::string& name) {
  for (ArmUse& a : layout->arms) {
    for (Tool& t : a.tools) {
      if (t.name == name) return &t;
    }
  }
  return nullptr;
}
Box* FindBox(Tool* tool, const std::string& name) {
  for (Box& b : tool->boxes) {
    if (b.name == name) return &b;
  }
  return nullptr;
}

// A tool too fat for the free space it works in fails, however its last
// box is excused against the parts it joins.
TEST(LayoutCheck, ToolTooFatForItsFreeSpaceFails) {
  const std::string item = "tool in free space strap_bolt nutrunner";
  // First a nutrunner whose body stays behind the free space: it passes.
  Layout slim = Reference();
  Tool* nut = FindToolIn(&slim, "nutrunner");
  ASSERT_NE(nut, nullptr);
  Box* body = FindBox(nut, "body");
  Box* socket = FindBox(nut, "socket");
  ASSERT_NE(body, nullptr);
  ASSERT_NE(socket, nullptr);
  const double body_top = nut->length - 0.11;
  body->size[2] = body_top;
  body->pos[2] = body_top / 2.0;
  socket->size[2] = nut->length - body_top;
  socket->pos[2] = body_top + socket->size[2] / 2.0;
  const CheckReport ok = RunChecks(slim, {"clearance"}, {"strap_bolt"});
  const CheckRow* r0 = FindRow(ok, "clearance", item);
  ASSERT_NE(r0, nullptr);
  EXPECT_TRUE(r0->pass) << r0->detail;
  // Then the same with a socket 50 mm square.
  Layout fat = slim;
  Box* fat_socket = FindBox(FindToolIn(&fat, "nutrunner"), "socket");
  fat_socket->size[0] = 0.05;
  fat_socket->size[1] = 0.05;
  const CheckReport bad = RunChecks(fat, {"clearance"}, {"strap_bolt"});
  const CheckRow* r = FindRow(bad, "clearance", item);
  ASSERT_NE(r, nullptr);
  EXPECT_FALSE(r->pass) << r->detail;
  EXPECT_NEAR(r->figure,
              bay::kStrapBoltFreeRadius - std::hypot(0.025, 0.025), 1e-9);
}

// A nose so long and wide that it goes into the rail fails the pin's
// clearance, although the nose is excused against the rail down to zero.
TEST(LayoutCheck, NoseIntoTheRailFails) {
  const Layout reference = Reference();
  const CheckReport before = RunChecks(reference, {"clearance"}, {"pin"});
  Layout bad = reference;
  Tool* pin = FindToolIn(&bad, "pin_tool");
  ASSERT_NE(pin, nullptr);
  Box* nose = FindBox(pin, "nose");
  ASSERT_NE(nose, nullptr);
  // 40 mm square, reaching 20 mm past the working point: through the rail's
  // sheet, 5 mm above the working point.
  const double lo = nose->pos[2] - nose->size[2] / 2.0;
  const double hi = pin->length + 0.020;
  nose->size = {0.04, 0.04, hi - lo};
  nose->pos[2] = (lo + hi) / 2.0;
  const CheckReport after = RunChecks(bad, {"clearance"}, {"pin"});
  const CheckRow* r0 = FindRow(before, "clearance", "pin 0/0");
  const CheckRow* r = FindRow(after, "clearance", "pin 0/0");
  ASSERT_NE(r0, nullptr);
  ASSERT_NE(r, nullptr);
  EXPECT_TRUE(r0->pass) << r0->detail;
  EXPECT_FALSE(r->pass) << r->detail;
  EXPECT_LT(r->figure, 0.0);
  EXPECT_NE(r->detail.find("into each other"), std::string::npos) << r->detail;
  EXPECT_GT(Failing(after, "clearance"), Failing(before, "clearance"));
}

TEST(LayoutCheck, ClearanceFails) {
  const Layout reference = Reference();
  const CheckReport before = RunChecks(reference, {"clearance"}, {"strap_bolt"});
  // A box of an item where the nutrunner must go at rail 3.
  Layout blocked = reference;
  const Eigen::Vector3d at =
      BayPoint(reference, bay::Fastenings()[3].pose_a.translation());
  Item item;
  item.name = "in_the_way";
  item.does = "Stands where the nutrunner goes.";
  Box box;
  box.name = "in_the_way";
  box.size = {0.04, 0.04, 0.04};
  box.pos = {at.x() + 0.08, at.y(), at.z()};
  item.boxes.push_back(box);
  blocked.items.push_back(item);
  const CheckReport after = RunChecks(blocked, {"clearance"}, {"strap_bolt"});
  EXPECT_GT(Failing(after, "clearance"), Failing(before, "clearance"));
  const CheckRow* row = FindRow(after, "clearance", "strap_bolt 3");
  ASSERT_NE(row, nullptr);
  EXPECT_FALSE(row->pass) << row->detail;
  const CheckRow* free = FindRow(after, "clearance", "free space bolt 3");
  ASSERT_NE(free, nullptr);
  EXPECT_FALSE(free->pass) << free->detail;
}

TEST(LayoutCheck, LoadFails) {
  const Layout reference = Reference();
  EXPECT_EQ(Failing(RunChecks(reference, {"load"}), "load"), 0);
  Layout heavy = reference;
  heavy.arms[1].tools[0].mass_kg = 200.0;
  const CheckReport after = RunChecks(heavy, {"load"});
  const CheckRow* row =
      FindRow(after, "load", heavy.arms[1].name + " " + heavy.arms[1].tools[0].name);
  ASSERT_NE(row, nullptr);
  EXPECT_FALSE(row->pass);
}

TEST(LayoutCheck, WaysFail) {
  const Layout reference = Reference();
  const CheckReport before = RunChecks(reference, {"ways"});
  Layout blocked = reference;
  Item stand;
  stand.name = "stand_in_the_way";
  stand.does = "Stands where it should not.";
  // A post on the tube's axis 1 m beyond the platforms' -Y end, where the
  // bay leaves at its last stage's place.
  const double last = reference.staging->stages.back().tube_offset_m;
  Box box;
  box.name = "post";
  box.size = {0.2, 0.2, 2.0};
  box.pos = {reference.tube.axis_x, reference.tube.plain_end_y + last - 1.0, 1.0};
  stand.boxes.push_back(box);
  blocked.items.push_back(stand);
  const CheckReport after = RunChecks(blocked, {"ways"});
  const CheckRow* row = FindRow(after, "ways", "bay out");
  const CheckRow* row0 = FindRow(before, "ways", "bay out");
  ASSERT_NE(row, nullptr);
  ASSERT_NE(row0, nullptr);
  EXPECT_FALSE(row->pass) << row->detail;
  // The stand, not what the reference already has, is the nearest.
  EXPECT_LT(row->figure, 0.0) << row->detail;
  EXPECT_NE(row->detail.find("stand_in_the_way"), std::string::npos)
      << row->detail;
}

TEST(LayoutCheck, TimeFails) {
  // The magazine is to be taken by an arm that has no tool for it: that
  // step has no pose, and the bay has no time.
  Layout broken = Reference();
  for (Work& w : broken.work) {
    if (w.kind == "pins_take") w.arm = broken.arms[0].name;
  }
  const CheckReport after = RunChecks(broken, {"time"});
  const CheckRow* row = FindRow(after, "time", "bay");
  ASSERT_NE(row, nullptr);
  EXPECT_FALSE(row->pass) << row->detail;
}

}  // namespace
}  // namespace cell::layout

namespace cell::layout {
namespace {

TEST(LayoutCheck, StateAtModuleEight) {
  LayoutState state;
  std::string error;
  ASSERT_TRUE(StateAt(Reference(), Paths(), "module_set", 8, &state, &error))
      << error;
  EXPECT_EQ(state.rails, bay::kRailCount);
  // The modules set before module 8: in the reference's order (0, 1, 2, 3,
  // 4, 5, 7, 8, 6) module 8 is the 8th set, so 7 are on.
  EXPECT_EQ(state.modules, ModulePositions(Reference())[8]);
  EXPECT_EQ(state.modules, 7);
  EXPECT_EQ(state.held.at("module_arm"), "module");
  EXPECT_EQ(state.tool.at("module_arm"), "combined_gripper");
  // The module arm's stop for module 8 (run of this test at 7ecbed7).
  EXPECT_NEAR(state.track.at("module_arm"), 1.69, 1e-9);
  EXPECT_FALSE(StateAt(Reference(), Paths(), "module_set", 9, &state, &error));
}

}  // namespace
}  // namespace cell::layout

namespace cell::layout {
namespace {

Layout Named(const std::string& name) {
  std::string error;
  const std::optional<Layout> layout =
      LoadLayout(Dir() + "/" + name + ".json", &error);
  EXPECT_TRUE(layout.has_value()) << error;
  return layout.value_or(Layout{});
}

int CountKind(const CheckReport& report, const std::string& check) {
  int n = 0;
  for (const CheckRow& r : report.rows) n += r.check == check;
  return n;
}

// Only the kinds asked for are made, and the report passes by them alone.
TEST(LayoutCheck, ChecksChooseTheKinds) {
  const std::vector<std::string>& kinds = CheckKinds();
  ASSERT_EQ(kinds.size(), 12u);
  EXPECT_EQ(kinds[0], "transport");
  EXPECT_EQ(kinds[6], "time");
  EXPECT_EQ(kinds[9], "approach");
  EXPECT_EQ(kinds[10], "gap");
  EXPECT_EQ(kinds[11], "rover");
  const Layout layout = Reference();
  CheckOptions options;
  options.checks = {"load", "hold"};
  const CheckReport some = CheckLayout(layout, Paths(), options);
  ASSERT_FALSE(some.rows.empty());
  for (const CheckRow& r : some.rows) {
    EXPECT_TRUE(r.check == "load" || r.check == "hold") << r.check;
  }
  EXPECT_GT(CountKind(some, "load"), 0);
  EXPECT_GT(CountKind(some, "hold"), 0);
  EXPECT_TRUE(some.pass) << Failures(some);
  EXPECT_TRUE(some.steps.empty());
  EXPECT_TRUE(some.points.empty());
  // Without approaches, asking for them fails the report.
  options.checks = {"load", "approach"};
  Layout without = layout;
  without.approaches.clear();
  const CheckReport with = CheckLayout(without, Paths(), options);
  EXPECT_GT(CountKind(with, "approach"), 0);
  EXPECT_FALSE(with.pass);
}

// The reference divides the holes between its two pin arms (pin_arm_a has
// 0-7, 12-19 and 24-27; pin_arm_b the rest), each with its own stock of
// pins.
std::string HoleArm(const Layout& layout, int index) {
  const Work* w = FindWork(layout, "locate", index);
  return w != nullptr ? w->arm : "";
}

TEST(LayoutCheck, WorkDividedAmongArms) {
  const Layout layout = Reference();
  ASSERT_EQ(PointCount(layout, "pins_take"), 2);
  CheckOptions options;
  options.checks = {"reach", "time"};
  const CheckReport report = CheckLayout(layout, Paths(), options);
  ASSERT_TRUE(report.error.empty()) << report.error;
  auto expected = [&](int index) { return HoleArm(layout, index); };
  ASSERT_EQ(expected(0), "pin_arm_a");
  ASSERT_EQ(expected(8), "pin_arm_b");
  // The jobs: each point with the arm the division gives it.
  for (const char* kind : {"locate", "pin", "swage"}) {
    for (int index : {0, 7, 8, 11, 12, 35}) {
      const std::string item = std::string(kind) + " " +
                               std::to_string(index / 4) + "/" +
                               std::to_string(index % 4);
      const CheckRow* r = FindRow(report, "reach", item);
      ASSERT_NE(r, nullptr) << item;
      EXPECT_EQ(r->arm, FindWork(layout, kind, index)->arm) << item;
    }
  }
  const CheckRow* magazine = FindRow(report, "reach", "pins_take 1");
  ASSERT_NE(magazine, nullptr);
  EXPECT_EQ(magazine->arm, "pin_arm_b");
  // The steps: each hole by its arm, each arm's magazine before its first
  // hole, every arm back at the end.
  std::map<std::string, int> first_hole, first_magazine, magazines;
  for (const BayStep& s : report.steps) {
    int m = -1, i = -1;
    char what[16];
    if (std::sscanf(s.what.c_str(), "%15s %d/%d", what, &m, &i) == 3) {
      EXPECT_EQ(s.arm, FindWork(layout, s.kind, 4 * m + i)->arm) << s.what;
      if (!first_hole.count(s.arm)) first_hole[s.arm] = s.number;
    }
    if (s.what == "take a pin magazine") {
      ++magazines[s.arm];
      if (!first_magazine.count(s.arm)) first_magazine[s.arm] = s.number;
    }
  }
  for (const char* arm : {"pin_arm_a", "pin_arm_b"}) {
    EXPECT_EQ(magazines[arm], 1) << arm;
    ASSERT_TRUE(first_hole.count(arm)) << arm;
    EXPECT_LT(first_magazine[arm], first_hole[arm]) << arm;
  }
  // A busy row for each arm, and the module phase by all of them.
  for (const ArmUse& arm : layout.arms) {
    const CheckRow* busy = FindRow(report, "time", "busy " + arm.name);
    ASSERT_NE(busy, nullptr) << arm.name;
    EXPECT_GT(busy->figure, 0.0) << arm.name;
  }
  // Each stage's bay row: its module phase by the module arm and both pin
  // arms.
  for (const Stage& stage : StagesOf(layout)) {
    const CheckRow* row = FindRow(report, "time", "stage " + stage.name + ": bay");
    ASSERT_NE(row, nullptr) << stage.name;
    EXPECT_NE(row->detail.find("pin arms"), std::string::npos) << row->detail;
    EXPECT_NE(row->detail.find("3 arms"), std::string::npos) << row->detail;
  }
  const CheckRow* bay = FindRow(report, "time", "bay");
  ASSERT_NE(bay, nullptr);
  std::printf("divided bay %.1f s: %s\n", report.bay_time_s,
              bay->detail.c_str());
  // Two pin arms share the holes: the bay is no longer than with every hole
  // and both magazines given to pin_arm_a.
  Layout one = layout;
  for (Work& w : one.work) {
    if (w.kind == "locate" || w.kind == "pin" || w.kind == "swage" ||
        w.kind == "pins_take") {
      w.arm = "pin_arm_a";
    }
  }
  std::vector<Work> merged;
  for (const Work& w : one.work) {
    bool seen = false;
    for (const Work& m : merged) seen = seen || m.kind == w.kind;
    if (seen) continue;
    Work all = w;
    all.points = "all";
    merged.push_back(all);
  }
  one.work = merged;
  options.checks = {"time"};
  const CheckReport alone = CheckLayout(one, Paths(), options);
  ASSERT_TRUE(alone.error.empty()) << alone.error;
  std::printf("one pin arm: bay %.1f s\n", alone.bay_time_s);
  EXPECT_LT(report.bay_time_s, alone.bay_time_s + 1e-6);
}

Approach Rule(const std::string& kind, const std::string& frame, Vec3 dir,
              double m) {
  Approach a;
  a.kind = kind;
  a.approach_frame = frame;
  a.approach_dir = dir;
  a.approach_m = m;
  a.retreat_frame = frame;
  a.retreat_dir = dir;
  a.retreat_m = m;
  return a;
}

// A layout without rules: one failing row per kind (at each stage).
TEST(LayoutCheck, NoApproachRulesFailOncePerKind) {
  CheckOptions options;
  options.checks = {"approach"};
  Layout layout = Reference();
  layout.approaches.clear();
  const CheckReport report = CheckLayout(layout, Paths(), options);
  std::set<std::string> items, kinds;
  for (const CheckRow& r : report.rows) {
    ASSERT_EQ(r.check, "approach");
    EXPECT_FALSE(r.pass);
    EXPECT_EQ(r.detail, "the layout gives no approach for " + Unstaged(r.item));
    EXPECT_TRUE(items.insert(r.item).second) << r.item;
    kinds.insert(Unstaged(r.item));
  }
  EXPECT_EQ(kinds.size(), WorkKinds().size());
}

// Rules added in memory: two rows per point; a module set down from above
// passes, one brought up from below runs into the bay.
TEST(LayoutCheck, ApproachRows) {
  Layout layout = Reference();
  layout.approaches = {Rule("module_set", "world", {0, 0, 1}, 0.10),
                       Rule("strap_bolt", "tool", {0, 0, -1}, 0.03)};
  CheckOptions options;
  options.checks = {"approach"};
  options.work_kinds = {"module_set", "strap_bolt", "pin"};
  const CheckReport report = CheckLayout(layout, Paths(), options);
  ASSERT_TRUE(report.error.empty()) << report.error;
  int set_rows = 0, bolt_rows = 0;
  for (const CheckRow& r : report.rows) {
    if (Unstaged(r.item).rfind("module_set ", 0) == 0) ++set_rows;
    if (Unstaged(r.item).rfind("strap_bolt ", 0) == 0) ++bolt_rows;
  }
  EXPECT_EQ(set_rows, 2 * bay::kModuleCount);
  EXPECT_EQ(bolt_rows, 2 * bay::kRailCount);
  const CheckRow* no_rule = FindRow(report, "approach", "pin");
  ASSERT_NE(no_rule, nullptr);
  EXPECT_FALSE(no_rule->pass);
  const CheckRow* up = FindRow(report, "approach", "module_set 3 approach");
  const CheckRow* away = FindRow(report, "approach", "module_set 3 retreat");
  ASSERT_NE(up, nullptr);
  ASSERT_NE(away, nullptr);
  EXPECT_TRUE(up->pass) << up->detail;
  EXPECT_TRUE(away->pass) << away->detail;
  EXPECT_EQ(up->unit, "m");
  EXPECT_DOUBLE_EQ(up->limit, layout.margins.clearance_m);
  EXPECT_NE(up->detail.find("20 samples over 100.0 mm"), std::string::npos)
      << up->detail;
  // The poses for a planner: the approach pose 100 mm above, the module held
  // on the way in and nothing on the way out.
  const SolvedPoint* point = nullptr;
  for (const SolvedPoint& p : report.points) {
    if (p.kind == "module_set" && p.index == 3) point = &p;
  }
  ASSERT_NE(point, nullptr);
  EXPECT_EQ(point->item, "module_set 3");
  EXPECT_EQ(point->arm, "module_arm");
  EXPECT_TRUE(point->work_reached);
  EXPECT_TRUE(point->approach_reached);
  EXPECT_TRUE(point->retreat_reached);
  EXPECT_EQ(point->held_approach, "module");
  EXPECT_EQ(point->held_work, "module");
  EXPECT_EQ(point->held_retreat, "");
  EXPECT_NE(point->approach_deg, point->work_deg);
  for (int j = 0; j < 6; ++j) {
    EXPECT_NEAR(point->approach_deg[j], point->retreat_deg[j], 1e-6);
  }
  // From below: the held module goes through its rails and the tube.
  layout.approaches = {Rule("module_set", "world", {0, 0, -1}, 0.30)};
  options.work_kinds = {"module_set"};
  const CheckReport below = CheckLayout(layout, Paths(), options);
  const CheckRow* into = FindRow(below, "approach", "module_set 3 approach");
  ASSERT_NE(into, nullptr);
  EXPECT_FALSE(into->pass) << into->detail;
  std::printf("from below: %.4f %s\n", into->figure, into->detail.c_str());
}

// The layout's margins count where they are larger than the floors, and
// the options' where they are larger still.
TEST(LayoutCheck, MarginsOfALayout) {
  Layout layout = Reference();
  CheckOptions options;
  options.checks = {"load"};
  const CheckReport plain = CheckLayout(layout, Paths(), options);
  EXPECT_DOUBLE_EQ(plain.clearance_m, layout.margins.clearance_m);
  EXPECT_DOUBLE_EQ(plain.joint_margin_deg, layout.margins.joint_margin_deg);
  layout.margins.clearance_m = 0.02;
  layout.margins.joint_margin_deg = 7.0;
  const CheckReport rack = CheckLayout(layout, Paths(), options);
  EXPECT_DOUBLE_EQ(rack.clearance_m, 0.02);
  EXPECT_DOUBLE_EQ(rack.joint_margin_deg, 7.0);
  options.clearance_m = 0.03;
  const CheckReport more = CheckLayout(layout, Paths(), options);
  EXPECT_DOUBLE_EQ(more.clearance_m, 0.03);
  EXPECT_DOUBLE_EQ(more.joint_margin_deg, 7.0);
}

}  // namespace
}  // namespace cell::layout

namespace cell::layout {
namespace {

Layout FlatRack() { return Reference(); }

// The carriers of a way are the items its port names: a travelling rack
// whose words mention the bay, standing in the tube's way, fails the ways
// rows.
TEST(LayoutCheck, WaysLeaveOutOnlyThePortsCarriers) {
  Layout layout = FlatRack();
  CheckOptions options;
  options.checks = {"ways"};
  const CheckReport before = CheckLayout(layout, Paths(), options);
  const CheckRow* in0 = FindRow(before, "ways", "tube in");
  ASSERT_NE(in0, nullptr);
  EXPECT_TRUE(in0->pass) << in0->detail;
  Item rack;
  rack.name = "rack_for_bay_parts";
  rack.does = "A rack for bay parts.";
  rack.travels_inside = true;
  Box box;
  box.name = "rack";
  box.size = {0.3, 0.3, 0.3};
  // On the tube's axis 1 m beyond the platforms' +Y end, where the tube
  // comes in.
  box.pos = {layout.tube.axis_x, layout.tube.plain_end_y + bay::kBayLength + 1.0,
             layout.tube.axis_z};
  rack.boxes.push_back(box);
  layout.items.push_back(rack);
  const CheckReport after = CheckLayout(layout, Paths(), options);
  const CheckRow* in = FindRow(after, "ways", "tube in");
  ASSERT_NE(in, nullptr);
  EXPECT_FALSE(in->pass) << in->detail;
  EXPECT_NE(in->detail.find("rack_for_bay_parts"), std::string::npos)
      << in->detail;
}

// Two leading arms: a set waits for the unit before it to be set, so the
// rails and modules go on in order whoever sets them.
TEST(LayoutCheck, SetsGoOnInOrder) {
  // Arm 0 sets unit 0 in 10 s, arm 1 sets unit 1 in 5 s, arm 2 follows
  // with 1 s on each: unit 1 is set from 10 to 15, its follower ends at 16.
  std::vector<TimePiece> pieces(4);
  pieces[0] = {0, 0, true, true, false, 10.0};
  pieces[1] = {1, 1, true, true, false, 5.0};
  pieces[2] = {2, 0, false, false, false, 1.0};
  pieces[3] = {2, 1, false, false, false, 1.0};
  EXPECT_DOUBLE_EQ(PhaseEnd(pieces, 2, 3), 16.0);
  // A take does not wait: arm 1 takes unit 1 (4 s) while arm 0 sets unit 0.
  std::vector<TimePiece> takes = {{0, 0, true, true, false, 10.0},
                                  {1, 1, true, false, false, 4.0},
                                  {1, 1, true, true, false, 5.0},
                                  {2, 0, false, false, false, 1.0},
                                  {2, 1, false, false, false, 1.0}};
  EXPECT_DOUBLE_EQ(PhaseEnd(takes, 2, 3), 16.0);
  // In a layout: a second module arm on the same track takes and sets the
  // odd modules; the reference unstaged, so that the bay's row is one phase
  // of modules.
  Layout layout = Reference();
  layout.staging.reset();
  ArmUse b = layout.arms[0];
  ASSERT_EQ(b.name, "module_arm");
  b.name = "module_arm_b";
  layout.arms.push_back(b);
  for (Work& w : layout.work) {
    if (w.kind == "module_take" || w.kind == "module_set") w.points = "0,2,4,6,8";
  }
  for (const char* kind : {"module_take", "module_set"}) {
    Work w = *FindWork(layout, kind);
    w.arm = "module_arm_b";
    w.points = "1,3,5,7";
    layout.work.push_back(w);
  }
  CheckOptions options;
  options.checks = {"time"};
  const CheckReport report = CheckLayout(layout, Paths(), options);
  for (const BayStep& s : report.steps) {
    if (s.what == "set module 1" || s.what == "take module 3") {
      EXPECT_EQ(s.arm, "module_arm_b") << s.what;
    }
    if (s.what == "set module 2") EXPECT_EQ(s.arm, "module_arm") << s.what;
  }
  const CheckRow* bay = FindRow(report, "time", "bay");
  ASSERT_NE(bay, nullptr);
  EXPECT_NE(bay->detail.find("module arms"), std::string::npos) << bay->detail;
  EXPECT_GT(report.bay_time_s, 0.0);
}

// Legs that fail: the far pose still too near what the tool works on, a
// leg too long to reach, a take's approach that drives the tool into its
// part.
TEST(LayoutCheck, ApproachLegsThatFail) {
  Layout layout = Reference();
  CheckOptions options;
  options.checks = {"approach"};
  // Backing the nutrunner off 3 mm leaves its socket by the strap and the
  // tube, by design 5 to 10 mm away: under clearance at the retreat pose.
  layout.approaches = {Rule("strap_bolt", "tool", {0, 0, -1}, 0.003),
                       Rule("module_set", "world", {0, 0, 1}, 2.0),
                       Rule("module_take", "tool", {0, 0, 1}, 0.05)};
  options.work_kinds = {"strap_bolt", "module_set", "module_take"};
  const CheckReport report = CheckLayout(layout, Paths(), options);
  const CheckRow* bolt = FindRow(report, "approach", "strap_bolt 3 retreat");
  ASSERT_NE(bolt, nullptr);
  EXPECT_FALSE(bolt->pass) << bolt->detail;
  EXPECT_LT(bolt->figure, 0.010);
  EXPECT_NE(bolt->detail.find("by design at the work point"),
            std::string::npos)
      << bolt->detail;
  EXPECT_NE(bolt->detail.find("at the retreat pose"), std::string::npos)
      << bolt->detail;
  const CheckRow* far = FindRow(report, "approach", "module_set 3 approach");
  ASSERT_NE(far, nullptr);
  EXPECT_FALSE(far->pass) << far->detail;
  EXPECT_NE(far->detail.find("not reached at"), std::string::npos)
      << far->detail;
  // Forward along the tool's axis: into the glass it is about to take.
  const CheckRow* into = FindRow(report, "approach", "module_take 3 approach");
  ASSERT_NE(into, nullptr);
  EXPECT_FALSE(into->pass) << into->detail;
  EXPECT_LT(into->figure, 0.0) << into->detail;
  EXPECT_NE(into->detail.find("pallet_module_3"), std::string::npos)
      << into->detail;
}

// The load is held to the datasheet's load centre: the module arm's gripper
// made 2 m long fails although its mass passes.
TEST(LayoutCheck, LoadCentre) {
  Layout layout = FlatRack();
  CheckOptions options;
  options.checks = {"load"};
  const CheckReport before = CheckLayout(layout, Paths(), options);
  EXPECT_TRUE(before.pass) << Failures(before);
  ArmUse* arm = nullptr;
  for (ArmUse& a : layout.arms) {
    if (a.model == "kr210_r2700_2") arm = &a;
  }
  ASSERT_NE(arm, nullptr);
  const ArmModel* cat = FindArmModel(arm->model);
  ASSERT_NE(cat, nullptr);
  ASSERT_GT(cat->payload_centre_axial_m, 0.0);
  const std::string item = arm->name + " " + arm->tools[0].name;
  arm->tools[0].length = 2.0;
  const CheckReport after = CheckLayout(layout, Paths(), options);
  const CheckRow* row = FindRow(after, "load", item);
  ASSERT_NE(row, nullptr);
  EXPECT_LE(row->figure, row->limit);
  EXPECT_FALSE(row->pass) << row->detail;
  EXPECT_NE(row->detail.find("centre of mass"), std::string::npos)
      << row->detail;
}

}  // namespace
}  // namespace cell::layout

namespace cell::layout {
namespace {

Layout FlatRackNamed(const std::string& name) {
  std::string error;
  const std::optional<Layout> layout =
      LoadLayout(Dir() + "/" + name + ".json", &error);
  EXPECT_TRUE(layout.has_value()) << error;
  return layout.value_or(Layout{});
}

std::string ChosenName() {
  std::string error;
  const std::optional<std::string> name = ChosenLayout(VersionsPath(), &error);
  EXPECT_TRUE(name.has_value()) << error;
  return name.value_or("");
}

// Each platform's transport mass row is held to the owner's 13,608 kg
// (30,000 lb) of robotics in transit, not to the road's gross mass less tare.
TEST(LayoutCheck, TransportMassIsTheOwnersLimit) {
  const Layout layout = FlatRackNamed(ChosenName());
  const CheckReport report = RunChecks(layout, {"transport"});
  for (const char* item : {"rack a mass", "rack b mass"}) {
    const CheckRow* m = FindRow(report, "transport", item);
    ASSERT_NE(m, nullptr) << item;
    EXPECT_DOUBLE_EQ(m->limit, 13608.0);
    std::printf("%s: %.4f kg\n", item, m->figure);
    // From the run of this test at 7ecbed7.
    EXPECT_NEAR(m->figure, std::string(item) == "rack a mass" ? 3419.0 : 2841.0, 0.05)
        << m->detail;
    EXPECT_TRUE(m->pass) << m->detail;
  }
}

// The steps carry their kind, point, phase and the tool after a change.
// The steps follow the layout's order of modules: the k-th take is pallet
// module k and the k-th set is module order[k], each module's holes come
// after its set, and the plain layout keeps 0, 1, ..., 8. The chosen layout,
// and the same with its order taken out in memory.
TEST(LayoutCheck, StepsFollowTheOrderOfModules) {
  CheckOptions options;
  options.checks = {"time"};
  const Layout ordered = FlatRackNamed(ChosenName());
  Layout plain = ordered;
  plain.order.modules.clear();
  for (const auto& [name, layout] :
       std::vector<std::pair<std::string, Layout>>{{"plain", plain}, {"ordered", ordered}}) {
    const std::vector<int> order = ModuleOrder(layout);
    const CheckReport report = CheckLayout(layout, Paths(), options);
    ASSERT_TRUE(report.error.empty()) << report.error;
    std::vector<int> takes, sets;
    std::set<int> set_so_far;
    for (const BayStep& s : report.steps) {
      if (s.kind == "module_take") takes.push_back(s.index);
      if (s.kind == "module_set") {
        sets.push_back(s.index);
        set_so_far.insert(s.index);
      }
      if (s.kind == "locate" || s.kind == "pin" || s.kind == "swage") {
        EXPECT_TRUE(set_so_far.count(s.index / 4)) << name << ": " << s.what;
      }
      if (s.kind == "module_take") {
        EXPECT_EQ(s.what, "take module " + std::to_string(order[takes.size() - 1])) << name;
      }
    }
    EXPECT_EQ(takes, (std::vector<int>{0, 1, 2, 3, 4, 5, 6, 7, 8})) << name;
    EXPECT_EQ(sets, order) << name;
  }
}

// What is built at a work point follows the order too: at the set of a module
// the modules set before it are there, with both neighbours near by design
// when both are, and at its holes also the next set and both neighbours.
TEST(LayoutCheck, BuiltFollowsTheOrderOfModules) {
  const Layout layout = FlatRackNamed(ChosenName());
  std::string error;
  const auto scene = LayoutScene::Load(layout, Paths(), 5.0, &error);
  ASSERT_NE(scene, nullptr) << error;
  // The order is 0, 1, 2, 3, 4, 5, 7, 8, 6: module 6 is the 9th set, module
  // 7 the 7th.
  ASSERT_EQ(ModuleOrder(layout), (std::vector<int>{0, 1, 2, 3, 4, 5, 7, 8, 6}));
  const int total = PointCount(layout, "module_take");
  int checked = 0;
  for (const WorkPoint& p : WorkPoints(layout, "module_set")) {
    if (p.index != 6) continue;
    ++checked;
    const StepScene s = scene->AtWorkPoint(p, Leg::kWork);
    ASSERT_EQ(s.built.size(), 1u);
    EXPECT_EQ(s.built[0].modules, (std::vector<int>{0, 1, 2, 3, 4, 5, 7, 8}));
    EXPECT_EQ(s.built[0].on_pallets, total - 9);
    const std::vector<int>& five = scene->handles().module_geoms[5];
    const std::vector<int>& seven = scene->handles().module_geoms[7];
    ASSERT_FALSE(five.empty());
    EXPECT_TRUE(s.pairs.held_near.count(five[0]));
    EXPECT_TRUE(s.pairs.held_near.count(seven[0]));
    const StepScene r = scene->AtWorkPoint(p, Leg::kRetreat);
    for (const Built& b : r.built) {
      EXPECT_EQ(b.modules, (std::vector<int>{0, 1, 2, 3, 4, 5, 6, 7, 8}));
    }
  }
  for (const WorkPoint& p : WorkPoints(layout, "locate")) {
    if (p.index != 4 * 7) continue;  // Module 7, the 7th set.
    ++checked;
    const StepScene s = scene->AtWorkPoint(p, Leg::kWork);
    ASSERT_EQ(s.built.size(), 2u);
    EXPECT_EQ(s.built[0].modules, (std::vector<int>{0, 1, 2, 3, 4, 5, 7}));
    // And the next set (8) and both neighbours (6 and 8).
    EXPECT_EQ(s.built[1].modules, (std::vector<int>{0, 1, 2, 3, 4, 5, 6, 7, 8}));
  }
  EXPECT_EQ(checked, 2);
}

TEST(LayoutCheck, StepsCarryKindIndexAndPhase) {
  const Layout layout = Reference();
  CheckOptions options;
  options.checks = {"time"};
  const CheckReport report = CheckLayout(layout, Paths(), options);
  ASSERT_FALSE(report.steps.empty());
  std::map<std::string, int> kinds;
  std::map<std::string, std::set<int>> points;
  // A layout worked in stages has a phase "transfer" too: the moves of the
  // tube from stage to stage.
  const std::set<std::string> phases = {"tube in", "clamp", "rails", "modules",
                                        "transfer", "end"};
  for (const BayStep& s : report.steps) {
    ++kinds[s.kind];
    EXPECT_TRUE(phases.count(s.phase)) << s.what << ": " << s.phase;
    if (s.index >= 0) {
      EXPECT_TRUE(points[s.kind].insert(s.index).second) << s.what;
    }
    if (s.kind == "tool_change") {
      const ArmUse* arm = FindArm(layout, s.arm);
      ASSERT_NE(arm, nullptr) << s.what;
      EXPECT_NE(FindTool(*arm, s.tool_after), nullptr) << s.tool_after;
    } else {
      EXPECT_TRUE(s.tool_after.empty()) << s.what;
    }
  }
  for (const char* k : {"tube_in", "clamp", "release", "bay_out"}) {
    EXPECT_EQ(kinds[k], 1) << k;
  }
  for (const std::string& kind : WorkKinds()) {
    const int expect = kind == "module_take" ? bay::kModuleCount
                                             : PointCount(layout, kind);
    EXPECT_EQ(kinds[kind], expect) << kind;
  }
  EXPECT_EQ(report.steps.front().phase, "tube in");
  EXPECT_EQ(report.steps.back().phase, "end");
  // The phases add up to the bay's time.
  ASSERT_EQ(report.phases.size(), 6u);
  double sum = 0.0;
  for (const auto& [name, seconds] : report.phases) sum += seconds;
  EXPECT_NEAR(sum, report.bay_time_s, 1e-9);
  EXPECT_EQ(report.phases[2].first, "rails");
}

// A leg's samples start at the work pose and end at the far pose, as many
// as the row says.
TEST(LayoutCheck, LegSamplesForThePlanner) {
  const Layout layout = Reference();
  CheckOptions options;
  options.checks = {"approach"};
  options.work_kinds = {"module_set", "pin"};
  const CheckReport report = CheckLayout(layout, Paths(), options);
  int checked = 0;
  for (const SolvedPoint& p : report.points) {
    if (p.item != "module_set 4" && p.item != "pin 3/2") continue;
    ++checked;
    const CheckRow* row = FindRow(report, "approach", p.item + " approach");
    ASSERT_NE(row, nullptr);
    int samples = 0;
    ASSERT_NE(row->detail.find(" samples over "), std::string::npos);
    const size_t at = row->detail.rfind("; ", row->detail.find(" samples over "));
    samples = std::atoi(row->detail.c_str() + at + 2);
    ASSERT_GT(samples, 0);
    ASSERT_EQ(static_cast<int>(p.approach_leg_deg.size()), samples + 1);
    ASSERT_EQ(static_cast<int>(p.retreat_leg_deg.size()), samples + 1)
        << "the rules of these kinds have legs of one length";
    for (int j = 0; j < 6; ++j) {
      EXPECT_NEAR(p.approach_leg_deg.front()[j], p.work_deg[j], 1e-9);
      EXPECT_NEAR(p.approach_leg_deg.back()[j], p.approach_deg[j], 1e-9);
      EXPECT_NEAR(p.retreat_leg_deg.front()[j], p.work_deg[j], 1e-9);
      EXPECT_NEAR(p.retreat_leg_deg.back()[j], p.retreat_deg[j], 1e-9);
    }
    const Approach* rule = FindApproach(layout, p.kind);
    ASSERT_NE(rule, nullptr);
    EXPECT_DOUBLE_EQ(p.approach_length_m, rule->approach_m);
    EXPECT_DOUBLE_EQ(p.retreat_length_m, rule->retreat_m);
  }
  EXPECT_EQ(checked, 2);
}

// The tool-change pose: rows, and the flange where the rule puts it. No
// rover layout changes tools, so the reference's pin_arm_a is given in
// memory a second tool, the bolt arm's nutrunner, which it holds first
// (as the small arm of the flat rack layouts did), the two tools' waiting
// places side by side in front of its base.
TEST(LayoutCheck, ToolChangePose) {
  Layout layout = Reference();
  ArmUse* pin_arm = nullptr;
  const ArmUse* bolt_arm = FindArm(layout, "bolt_arm");
  for (ArmUse& a : layout.arms) {
    if (a.name == "pin_arm_a") pin_arm = &a;
  }
  ASSERT_NE(pin_arm, nullptr);
  ASSERT_NE(bolt_arm, nullptr);
  ASSERT_EQ(pin_arm->tools.size(), 1u);
  Tool nut = bolt_arm->tools[0];
  // Both tools' waiting places side by side 0.6 m in front of the base.
  nut.waits_at = {0.6, 0.08, 0.10};
  nut.wait_size = {0.12, 0.12, 0.20};
  Tool& pin_tool = pin_arm->tools[0];
  pin_tool.waits_at = {0.6, -0.08, 0.10};
  pin_tool.wait_size = {0.12, 0.12, 0.20};
  pin_arm->tools.insert(pin_arm->tools.begin(), nut);
  pin_arm->first_tool = nut.name;
  CheckOptions options;
  options.checks = {"reach", "clearance"};
  options.work_kinds = {"pins_take"};
  const CheckReport report = CheckLayout(layout, Paths(), options);
  std::string error;
  auto scene = LayoutScene::Load(layout, Paths(), 5.0, &error);
  ASSERT_NE(scene, nullptr) << error;
  int arms = 0;
  for (const ArmUse& a : layout.arms) arms += a.tools.size() > 1 ? 1 : 0;
  ASSERT_GT(arms, 0);
  ASSERT_EQ(static_cast<int>(report.tool_changes.size()), arms);
  for (const SolvedToolChange& tc : report.tool_changes) {
    EXPECT_TRUE(tc.reached) << tc.arm;
    const CheckRow* reach = FindRow(report, "reach", "tools " + tc.arm);
    const CheckRow* clear = FindRow(report, "clearance", "tools " + tc.arm);
    ASSERT_NE(reach, nullptr) << tc.arm;
    ASSERT_NE(clear, nullptr) << tc.arm;
    EXPECT_TRUE(reach->pass) << reach->detail;
    // Where the rule puts the flange, by forward kinematics.
    const ArmUse& use = *FindArm(layout, tc.arm);
    const int ai = scene->ArmIndex(tc.arm);
    Eigen::Vector3d lo = Eigen::Vector3d::Constant(1e9);
    Eigen::Vector3d hi = -lo;
    for (const Tool& t : use.tools) {
      const Eigen::Vector3d c(t.waits_at[0], t.waits_at[1], t.waits_at[2]);
      const Eigen::Vector3d h(t.wait_size[0] / 2, t.wait_size[1] / 2,
                              t.wait_size[2] / 2);
      lo = lo.cwiseMin(c - h);
      hi = hi.cwiseMax(c + h);
    }
    const Eigen::Vector3d local((lo.x() + hi.x()) / 2, (lo.y() + hi.y()) / 2,
                                hi.z() + kToolChangeHeight);
    const double d = M_PI / 180.0;
    const Eigen::Matrix3d r =
        (Eigen::AngleAxisd(use.base_rpy_deg[2] * d, Eigen::Vector3d::UnitZ()) *
         Eigen::AngleAxisd(use.base_rpy_deg[1] * d, Eigen::Vector3d::UnitY()) *
         Eigen::AngleAxisd(use.base_rpy_deg[0] * d, Eigen::Vector3d::UnitX()))
            .toRotationMatrix();
    Eigen::Vector3d base(use.base_pos[0], use.base_pos[1], use.base_pos[2]);
    if (use.track) {
      const Eigen::Vector3d dir(use.track->direction[0],
                                use.track->direction[1],
                                use.track->direction[2]);
      base += use.wait_track * dir.normalized();
    }
    const Eigen::Vector3d expect = base + r * local;
    DataPtr data = scene->MakeData();
    ArmPose pose;
    for (int j = 0; j < 6; ++j) pose.q[j] = tc.deg[j] * d;
    pose.track = use.wait_track;
    scene->SetPose(data.get(), ai, pose);
    mj_kinematics(&scene->model(), data.get());
    const int site = scene->arm(ai).h->flange_site;
    const Eigen::Vector3d at(data->site_xpos[3 * site],
                             data->site_xpos[3 * site + 1],
                             data->site_xpos[3 * site + 2]);
    EXPECT_LT((at - expect).norm(), 2e-4) << tc.arm;
    EXPECT_NEAR(data->site_xmat[9 * site + 8], -1.0, 1e-5) << tc.arm;
    std::printf("tools %s: reach %.4f deg, clearance %.4f m (%s)\n",
                tc.arm.c_str(), reach->figure, clear->figure,
                clear->detail.c_str());
  }
}

}  // namespace
}  // namespace cell::layout

namespace cell::layout {
namespace {

// The windings brought near the anchor change the joints' numbers, not the
// pose: every work pose still puts the tool's working point on its point.
// And each arm's posture changes are reported, one line per arm.
TEST(LayoutCheck, PostureKeptAndPosesUnchanged) {
  std::string error;
  const std::optional<Layout> layout =
      LoadLayout(Dir() + "/rover_cell_v1.json", &error);
  ASSERT_TRUE(layout.has_value()) << error;
  CheckOptions options;
  options.checks = {"reach", "time"};
  const CheckReport report = CheckLayout(*layout, Paths(), options);
  auto scene = LayoutScene::Load(*layout, Paths(), 5.0, &error);
  ASSERT_NE(scene, nullptr) << error;
  DataPtr data = scene->MakeData();
  std::map<std::string, std::vector<WorkPoint>> points;
  int checked = 0;
  for (const SolvedPoint& p : report.points) {
    if (!p.work_reached) continue;
    // The point where its stage puts it (the tube moved along Y).
    const int stage = StageOfPoint(*layout, p.kind, p.index);
    const std::string key = p.kind + " " + std::to_string(stage);
    if (!points.count(key)) points[key] = WorkPoints(StageLayout(*layout, stage), p.kind);
    const WorkPoint& w = points[key][p.index];
    const int ai = scene->ArmIndex(p.arm);
    ASSERT_GE(ai, 0);
    ArmPose pose;
    for (int j = 0; j < 6; ++j) pose.q[j] = p.work_deg[j] * M_PI / 180.0;
    pose.track = p.track;
    scene->AllAtWait(data.get());
    scene->SetPose(data.get(), ai, pose);
    mj_kinematics(&scene->model(), data.get());
    const int site = scene->arm(ai).h->work_site.at(p.tool);
    const Eigen::Vector3d at(data->site_xpos[3 * site],
                             data->site_xpos[3 * site + 1],
                             data->site_xpos[3 * site + 2]);
    EXPECT_LT((at - w.pos).norm(), 1.5e-4) << p.item;
    const Eigen::Vector3d z(data->site_xmat[9 * site + 2],
                            data->site_xmat[9 * site + 5],
                            data->site_xmat[9 * site + 8]);
    EXPECT_GT(z.dot(w.z.normalized()), std::cos(1.5e-3)) << p.item;
    ++checked;
  }
  EXPECT_GT(checked, 150);
  ASSERT_EQ(report.postures.size(), layout->arms.size());
  for (const PostureChanges& p : report.postures) {
    EXPECT_FALSE(p.from.empty()) << p.arm;
    EXPECT_GT(p.largest_s, 0.0) << p.arm;
  }
}

// One posture per module (ArmUse::one_posture_per_module), set for the rover's pin arms, whose
// holes 0 and 2 otherwise come out in one pose family and 1 and 3 in the other (run 028: joint 1
// 163 degrees from hole 2 to 3). With it and wrist_turn_deg 90 (as v5; without it A turned joint
// 6 191.5 degrees, run 154) every move of A between a module's holes stays small and every row
// passes; without it the crossing is there (over 150 degrees).
TEST(LayoutCheck, OnePosturePerModule) {
  std::string error;
  std::optional<Layout> layout = LoadLayout(Dir() + "/rover_cell_v1.json", &error);
  ASSERT_TRUE(layout.has_value()) << error;
  layout->arms[1].wrist_turn_deg = 90.0;
  CheckOptions options;
  options.checks = {"reach", "clearance", "approach"};
  options.work_kinds = {"locate"};
  // The largest change of one joint between consecutive holes of a module
  // of pin arm A, degrees, over its modules.
  auto largest = [](const CheckReport& report) {
    std::map<int, std::map<int, std::array<double, 6>>> by_module;
    for (const SolvedPoint& p : report.points) {
      if (p.kind != "locate" || p.arm != "pin_arm_a" || !p.work_reached) {
        continue;
      }
      by_module[p.index / 4][p.index % 4] = p.work_deg;
    }
    double worst = 0.0;
    int holes = 0;
    for (const auto& [module, holes_of] : by_module) {
      for (int h = 1; h < 4; ++h) {
        if (!holes_of.count(h) || !holes_of.count(h - 1)) continue;
        for (int j = 0; j < 6; ++j) {
          const double change = std::abs(holes_of.at(h)[j] - holes_of.at(h - 1)[j]);
          if (change > worst) {
            std::printf("module %d holes %d-%d: joint %d %.1f deg\n", module, h - 1, h,
                        j + 1, change);
          }
          worst = std::max(worst, change);
        }
      }
      holes += static_cast<int>(holes_of.size());
    }
    EXPECT_EQ(holes, 20);  // Modules 0, 1, 3, 4 and 6.
    return worst;
  };
  ASSERT_TRUE(layout->arms[1].one_posture_per_module);
  const CheckReport with = CheckLayout(*layout, Paths(), options);
  EXPECT_EQ(Failures(with), "");
  // The move from the hole before (or the wait pose) counts in the choice
  // too, so a move between holes may be up to about 70 degrees of one
  // joint, never the swing of a family crossing.
  EXPECT_LT(largest(with), 90.0);
  int preset = 0;
  for (const CheckRow& r : with.rows) {
    preset += r.check == "reach" &&
              r.detail.find("(one posture per module)") != std::string::npos;
  }
  // Every hole of an arm that keeps one posture per module (both pin arms
  // of the reference).
  int flagged = 0;
  for (const ArmUse& arm : layout->arms) {
    if (!arm.one_posture_per_module) continue;
    for (const Work& w : layout->work) {
      if (w.kind == "locate" && w.arm == arm.name) {
        flagged += static_cast<int>(PointsOf(*layout, w).size());
      }
    }
  }
  EXPECT_EQ(flagged, 36);
  EXPECT_EQ(preset, flagged);
  Layout without = *layout;
  without.arms[1].one_posture_per_module = false;
  const CheckReport plain = CheckLayout(without, Paths(), options);
  EXPECT_GT(largest(plain), 150.0);
}

// The reference with its stages taken out: one stage, the whole bay with the
// tube at "tube" (layout/layout.h, StagesOf).
Layout UnstagedReference() {
  Layout l = Reference();
  l.staging.reset();
  return l;
}

// A layout worked in stages, made in memory from an unstaged one: each
// stage the rover's grips and roll lock (the holder's), at its offset.
Layout Staged(const Layout& base,
              const std::vector<std::tuple<std::string, double, std::string,
                                           std::string>>& stages) {
  Layout l = base;
  Staging staging;
  staging.why = "test";
  staging.transfer_s = 30.0;
  for (const auto& [name, offset, rails, modules] : stages) {
    Stage st;
    st.name = name;
    st.tube_offset_m = offset;
    st.rails = rails;
    st.modules = modules;
    st.grips = base.holder.grips;
    st.angle_pin_hold = base.holder.angle_pin_hold;
    staging.stages.push_back(st);
  }
  l.staging = staging;
  return l;
}

// One stage with everything at offset 0 is the unstaged bay: the same
// figures, the stage's rows prefixed, the rows made once not.
TEST(LayoutCheck, OneStageIsTheWholeBay) {
  const Layout plain = UnstagedReference();
  const Layout staged = Staged(plain, {{"1", 0.0, "all", "all"}});
  CheckOptions options;
  options.checks = {"reach", "clearance"};
  options.work_kinds = {"strap_bolt", "module_set"};
  const CheckReport a = CheckLayout(plain, Paths(), options);
  const CheckReport b = CheckLayout(staged, Paths(), options);
  ASSERT_FALSE(a.rows.empty());
  EXPECT_EQ(a.rows.size(), b.rows.size());
  int prefixed = 0;
  for (const CheckRow& r : a.rows) {
    const CheckRow* s = FindRow(b, r.check, "stage 1: " + r.item);
    if (s != nullptr) {
      ++prefixed;
    } else {
      s = FindRow(b, r.check, r.item);
    }
    ASSERT_NE(s, nullptr) << r.check << " " << r.item;
    EXPECT_DOUBLE_EQ(s->figure, r.figure) << r.check << " " << r.item;
    EXPECT_EQ(s->pass, r.pass) << r.check << " " << r.item;
  }
  EXPECT_GT(prefixed, 19);
  ASSERT_NE(FindRow(b, "reach", "wait pose module_arm"), nullptr);
}

// Two stages, the second with the tube moved by d along Y (the reference's
// own second offset, so that the module arm's track reaches its points):
// its points are solved there, and the first stage's modules are on at its
// points.
TEST(LayoutCheck, SecondStageMovesTheTubeAndKeepsTheFirstStagesModules) {
  const double d = Reference().staging->stages[1].tube_offset_m;
  const Layout plain = UnstagedReference();
  const Layout staged =
      Staged(plain, {{"1", 0.0, "0-3", "0-2"}, {"2", d, "4-9", "3-8"}});
  CheckOptions options;
  options.checks = {"hold", "reach"};
  options.work_kinds = {"rail_set", "module_set"};
  const CheckReport report = CheckLayout(staged, Paths(), options);
  ASSERT_NE(FindRow(report, "reach", "stage 2: rail_set 7"), nullptr);
  // The rover drives the tube: its saddles move with the gripped pieces, so
  // at stage 2 each grip row and the roll lock's row have stage 1's figures.
  for (const char* row : {"grip bay_hold_3 in the holder", "grip bay_hold_7 in the holder",
                          "angle pin bay_hold_3 at holder"}) {
    const CheckRow* one = FindRow(report, "hold", std::string("stage 1: ") + row);
    const CheckRow* two = FindRow(report, "hold", std::string("stage 2: ") + row);
    ASSERT_NE(one, nullptr) << row;
    ASSERT_NE(two, nullptr) << row;
    EXPECT_TRUE(one->pass) << one->detail;
    EXPECT_TRUE(two->pass) << two->detail;
    EXPECT_NEAR(two->figure, one->figure, 1e-9) << row;
  }
  ASSERT_NE(FindRow(report, "reach", "stage 1: module_set 2"), nullptr);
  EXPECT_EQ(FindRow(report, "reach", "stage 1: rail_set 7"), nullptr);
  const Layout second = StageLayout(staged, 1);
  std::string error;
  auto scene = LayoutScene::Load(second, Paths(), 5.0, &error);
  ASSERT_NE(scene, nullptr) << error;
  DataPtr data = scene->MakeData();
  int checked = 0;
  for (const SolvedPoint& p : report.points) {
    const bool two = p.stage == "2";
    EXPECT_EQ(two, StageOfPoint(staged, p.kind, p.index) == 1) << p.item;
    if (!two || !p.work_reached) continue;
    // The working point is at the plain point moved by d along Y.
    const WorkPoint w = WorkPoints(plain, p.kind)[p.index];
    const int ai = scene->ArmIndex(p.arm);
    ArmPose pose;
    for (int j = 0; j < 6; ++j) pose.q[j] = p.work_deg[j] * M_PI / 180.0;
    pose.track = p.track;
    scene->AllAtWait(data.get());
    scene->SetPose(data.get(), ai, pose);
    mj_kinematics(&scene->model(), data.get());
    const int site = scene->arm(ai).h->work_site.at(p.tool);
    const Eigen::Vector3d at(data->site_xpos[3 * site],
                             data->site_xpos[3 * site + 1],
                             data->site_xpos[3 * site + 2]);
    EXPECT_LT((at - w.pos - Eigen::Vector3d(0.0, d, 0.0)).norm(), 1.5e-4)
        << p.item;
    ++checked;
  }
  EXPECT_GT(checked, 3);
  // At stage 2 the modules of stage 1 are on; rails of stage 2 come in
  // order; a module of stage 1 is not worked with one of stage 2 beside it.
  const StageScope two = ScopeOfStage(staged, 1);
  StepScene rail6 = scene->AtWorkPoint(WorkPoints(second, "rail_set")[6]);
  BuiltInStage(two, PointCount(staged, "module_take"), &rail6);
  ASSERT_EQ(rail6.built.size(), 1u);
  EXPECT_EQ(rail6.built[0].rails, (std::vector<int>{0, 1, 2, 3, 4, 5}));
  EXPECT_EQ(rail6.built[0].modules, (std::vector<int>{0, 1, 2}));
  EXPECT_EQ(rail6.built[0].on_pallets, PointCount(staged, "module_take") - 3);
  StepScene set5 = scene->AtWorkPoint(WorkPoints(second, "module_set")[5]);
  BuiltInStage(two, PointCount(staged, "module_take"), &set5);
  EXPECT_EQ(set5.built[0].rails.size(), 10u);
  EXPECT_EQ(set5.built[0].modules, (std::vector<int>{0, 1, 2, 3, 4}));
  // Module 2, the last of stage 1: its hole without module 3 beside it.
  StepScene hole = scene->AtWorkPoint(WorkPoints(second, "locate")[4 * 2 + 2]);
  BuiltInStage(ScopeOfStage(staged, 0), PointCount(staged, "module_take"),
               &hole);
  ASSERT_EQ(hole.built.size(), 2u);
  EXPECT_EQ(hole.built[1].modules, (std::vector<int>{0, 1, 2}));
  EXPECT_EQ(hole.built[1].rails, (std::vector<int>{0, 1, 2, 3}));
}

}  // namespace
}  // namespace cell::layout

// A bay of 8 and of 10 modules beside the default of nine (run 141): the
// figures of bay/bay_hardware.h that take a module count, the bay's model
// (bay/bay_model.h) and a layout's "bay_modules" (layout/layout.h) through the
// reader, the model of the layout and the checker's points and steps.
namespace cell::layout {
namespace {

int CountOf(const std::string& text, const std::string& what) {
  int n = 0;
  for (size_t at = 0; (at = text.find(what, at)) != std::string::npos; at += what.size()) ++n;
  return n;
}

// rover_cell_v1 without stages or order, a work row a kind on every point; bay_modules `field`.
std::optional<Layout> Below(const std::string& field, std::string* error) {
  nlohmann::json j = nlohmann::json::parse(std::ifstream(Dir() + "/rover_cell_v1.json"));
  j.erase("staging");
  j.erase("order");
  std::set<std::string> kinds;
  nlohmann::json work = nlohmann::json::array();
  for (nlohmann::json w : j["work"]) {
    w["points"] = "all";
    if (kinds.insert(w["kind"].get<std::string>()).second) work.push_back(w);
  }
  j["work"] = work;
  if (!field.empty()) j["bay_modules"] = nlohmann::json::parse(field);
  const char* tmp = std::getenv("TEST_TMPDIR");
  const std::string path = std::string(tmp != nullptr ? tmp : "/tmp") + "/rover_cell_v1.json";
  std::ofstream(path) << j.dump(1);
  return LoadLayout(path, error);
}

Layout BelowWith(int modules) {
  std::string error;
  const std::optional<Layout> l = Below(std::to_string(modules), &error);
  EXPECT_TRUE(l.has_value()) << error;
  return l.value_or(Layout{});
}

class BayCount : public ::testing::TestWithParam<int> {};

INSTANTIATE_TEST_SUITE_P(EightNineTen, BayCount, ::testing::Values(8, 9, 10));

TEST_P(BayCount, HardwareFollowsTheCount) {
  const int n = GetParam();
  EXPECT_EQ(bay::RailCount(n), n + 1);
  EXPECT_EQ(bay::HoldCount(n), n + 2);
  // The tube: the joint and the first rail's margin, n pitches, the last
  // rail's margin; 9.372, 10.516 and 11.660 m, the section 0.1 m longer.
  const double tube = 0.100 + 0.060 + n * 1.144 + 0.060;
  EXPECT_NEAR(bay::TubeLength(n), tube, 1e-12);
  EXPECT_NEAR(bay::SectionLength(n), tube + 0.100, 1e-12);
  EXPECT_NEAR(bay::BayLength(n), tube + 0.100, 1e-12);
  // A module more is a rail, a module and a pitch of tube more.
  EXPECT_NEAR(bay::BayMass(n) - bay::BayMass(9),
              (n - 9) * (bay::kRailMass + bay::kModuleMass +
                         bay::kTubeMassPerMetre * bay::kModulePitch),
              1e-9);
  const std::vector<bay::Fastening> f = bay::Fastenings(n);
  ASSERT_EQ(static_cast<int>(f.size()), (n + 1) + 4 * n);
  // The rails' bolts at their rails, the last one a pitch beyond the one
  // before, inside the tube.
  for (int k = 0; k <= n; ++k) {
    EXPECT_EQ(f[k].name, "bay_fasten_rail_" + std::to_string(k) + "_0");
    EXPECT_NEAR(f[k].pose_b.translation().y(), bay::RailY(k), 1e-12);
  }
  EXPECT_LT(bay::RailY(n) + bay::kRailEndMargin, bay::TubeLength(n) + 1e-12);
  // The last module's four holes: on rails n - 1 and n, within its frame.
  for (int i = 0; i < bay::kPinsPerModule; ++i) {
    const bay::Fastening& h = f[(n + 1) + 4 * (n - 1) + i];
    EXPECT_EQ(h.name, "bay_fasten_module_" + std::to_string(n - 1) + "_" + std::to_string(i));
    EXPECT_EQ(h.part_a, bay::RailName(n - 1 + i / 2));
    const double dy = h.pose_b.translation().y() - bay::ModulePose(n - 1).translation().y();
    EXPECT_NEAR(std::abs(dy), bay::kModuleWidth / 2.0 - bay::kHoleFromLongEdge, 1e-12);
  }
  EXPECT_EQ(static_cast<int>(bay::Locators(n).size()), n + 1);
  const std::vector<bay::Hold> holds = bay::Holds(n);
  ASSERT_EQ(static_cast<int>(holds.size()), n + 2);
  // The last stretch is the neck; the rover's stretches 3 and 7 are the same
  // at every count.
  EXPECT_NEAR(holds.back().pose.translation().y(),
              bay::TubeLength(n) + bay::kNeckLength / 2.0, 1e-12);
  for (int k : {3, 7}) {
    EXPECT_NEAR(holds[k].pose.translation().y(), bay::Holds()[k].pose.translation().y(), 1e-12);
  }
}

// The default is nine: every constant is the function's at nine.
TEST(BayCountDefault, ConstantsAreNine) {
  EXPECT_EQ(bay::kModuleCount, 9);
  EXPECT_EQ(bay::kRailCount, bay::RailCount(9));
  EXPECT_EQ(bay::kHoldCount, bay::HoldCount(9));
  EXPECT_EQ(bay::kTubeLength, bay::TubeLength(9));
  EXPECT_EQ(bay::kSectionLength, bay::SectionLength(9));
  EXPECT_EQ(bay::kBayMass, bay::BayMass(9));
  EXPECT_EQ(bay::Fastenings().size(), bay::Fastenings(9).size());
  EXPECT_FALSE(bay::ModuleCountAllowed(7));
  EXPECT_FALSE(bay::ModuleCountAllowed(11));
}

TEST_P(BayCount, BayModelHasTheCountsParts) {
  const int n = GetParam();
  bay::BayModelOptions options;
  options.bay_modules = n;
  options.rails = n + 1;
  options.modules = n;
  const std::string xml = bay::BayModelXml(options);
  EXPECT_EQ(CountOf(xml, "<body name=\"bay_rail_"), n + 1);
  EXPECT_EQ(CountOf(xml, "<body name=\"bay_module_"), n);
  EXPECT_EQ(CountOf(xml, "<site name=\"bay_hold_"), n + 2);
  EXPECT_EQ(CountOf(xml, "<site name=\"bay_locate_"), 2 * (n + 1));
  EXPECT_EQ(CountOf(xml, "<site name=\"bay_fasten_module_"), 2 * 4 * n);
  EXPECT_EQ(CountOf(xml, "<site name=\"bay_fasten_rail_"), 2 * (n + 1));
  options.rails = n + 2;
  EXPECT_THROW(bay::BayModelXml(options), std::invalid_argument);
  options.rails = n + 1;
  options.bay_modules = 11;
  EXPECT_THROW(bay::BayModelXml(options), std::invalid_argument);
}

TEST(BayCountLayout, AbsentIsNineAndOutsideIsRefused) {
  std::string error;
  const std::optional<Layout> plain = Below("", &error);
  ASSERT_TRUE(plain.has_value()) << error;
  EXPECT_EQ(plain->bay_modules, 9);
  for (const char* bad : {"7", "11", "9.5", "\"ten\""}) {
    error.clear();
    EXPECT_FALSE(Below(bad, &error).has_value()) << bad;
    EXPECT_NE(error.find("bay_modules"), std::string::npos) << bad << ": " << error;
  }
}

// The layout's model with the whole bay: its rails, modules and holds, and the
// tube as long as the count makes it.
TEST_P(BayCount, LayoutModelBuildsTheBay) {
  const int n = GetParam();
  const Layout layout = BelowWith(n);
  EXPECT_EQ(BayRails(layout), n + 1);
  LayoutState finished;
  finished.rails = n + 1;
  finished.modules = n;
  std::string error;
  ModelPtr model = LoadLayoutModel(layout, finished, ModelPaths::FromEnvironment(), &error);
  ASSERT_TRUE(model) << error;
  auto has = [&](mjtObj type, const std::string& name) {
    return mj_name2id(model.get(), type, name.c_str()) >= 0;
  };
  EXPECT_TRUE(has(mjOBJ_BODY, bay::RailName(n)));
  EXPECT_FALSE(has(mjOBJ_BODY, bay::RailName(n + 1)));
  EXPECT_TRUE(has(mjOBJ_BODY, bay::ModuleName(n - 1)));
  EXPECT_FALSE(has(mjOBJ_BODY, bay::ModuleName(n)));
  EXPECT_TRUE(has(mjOBJ_SITE, "bay_hold_" + std::to_string(n + 1)));
  EXPECT_FALSE(has(mjOBJ_SITE, "bay_hold_" + std::to_string(n + 2)));
  EXPECT_TRUE(has(mjOBJ_SITE, "bay_fasten_module_" + std::to_string(n - 1) + "_3_b"));
  const int tube = mj_name2id(model.get(), mjOBJ_GEOM, bay::TubeName().c_str());
  ASSERT_GE(tube, 0);
  EXPECT_NEAR(2.0 * model->geom_size[3 * tube + 1], bay::TubeLength(n), 1e-6);
  LayoutState too_many = finished;
  too_many.modules = n + 1;
  too_many.rails = n + 2;
  EXPECT_FALSE(LoadLayoutModel(layout, too_many, ModelPaths::FromEnvironment(), &error));
}

// The checker's points and steps: n + 1 rails, n modules, 4n holes; the rail
// and hole points where the bay has them.
TEST_P(BayCount, CheckerPointsAndSteps) {
  const int n = GetParam();
  const Layout layout = BelowWith(n);
  EXPECT_EQ(WorkPoints(layout, "rail_set").size(), static_cast<size_t>(n + 1));
  EXPECT_EQ(WorkPoints(layout, "strap_bolt").size(), static_cast<size_t>(n + 1));
  EXPECT_EQ(WorkPoints(layout, "module_set").size(), static_cast<size_t>(n));
  EXPECT_EQ(WorkPoints(layout, "pin").size(), static_cast<size_t>(4 * n));
  const Eigen::Vector3d frame(layout.tube.axis_x, layout.tube.plain_end_y, layout.tube.axis_z);
  const WorkPoint last_rail = WorkPoints(layout, "rail_set").back();
  EXPECT_NEAR(last_rail.pos.y(), frame.y() + bay::RailY(n), 1e-9);
  const WorkPoint last_hole = WorkPoints(layout, "locate").back();
  EXPECT_EQ(last_hole.item, "locate " + std::to_string(n - 1) + "/3");
  EXPECT_EQ(last_hole.rail, n);
  CheckOptions options;
  options.checks = {"time"};
  const CheckReport report = CheckLayout(layout, ModelPaths::FromEnvironment(), options);
  ASSERT_TRUE(report.error.empty()) << report.error;
  std::map<std::string, int> kinds;
  for (const BayStep& s : report.steps) ++kinds[s.kind];
  EXPECT_EQ(kinds["rail_set"], n + 1);
  EXPECT_EQ(kinds["strap_bolt"], n + 1);
  EXPECT_EQ(kinds["module_take"], n);
  EXPECT_EQ(kinds["module_set"], n);
  for (const char* k : {"locate", "pin", "swage"}) EXPECT_EQ(kinds[k], 4 * n) << k;
  std::printf("%d modules: %zu steps, bay %.2f s\n", n, report.steps.size(), report.bay_time_s);
}

// The committed variants of the chosen layout (tools/r1_141/mk_variants.py).
TEST(BayCountLayout, ChosenLayoutsVariantsLoad) {
  for (const auto& [name, n] : std::map<std::string, int>{{"rover_cell_v4_m8", 8},
                                                          {"rover_cell_v4_m10", 10}}) {
    std::string error;
    const std::optional<Layout> l = LoadLayout(Dir() + "/" + name + ".json", &error);
    ASSERT_TRUE(l.has_value()) << error;
    EXPECT_EQ(l->bay_modules, n);
    EXPECT_EQ(PointCount(*l, "rail_set"), n + 1);
    EXPECT_EQ(PointCount(*l, "swage"), 4 * n);
    EXPECT_EQ(StageModules(StagesOf(*l).back(), n).back(), n - 1);
    EXPECT_EQ(StageRails(StagesOf(*l).back(), n).back(), n);
  }
}

}  // namespace
}  // namespace cell::layout
