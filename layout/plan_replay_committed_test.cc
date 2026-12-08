// The committed plan of the chosen layout, verified whole without planning
// anything (R20), broken and tampered with in ways the verifier must find,
// and, once it is a plan of several bays (layout/layout_bays.h), doctored
// between its bays. The tests fail until rover_cell/plans/<chosen>.json exists for a
// chosen layout of the rover cell: passing only with a real plan is what they
// are for. The chosen layout is the one rover_cell/versions.json names
// (layout/layout.h, ChosenLayout). The tests of the bays are skipped while the
// committed plan has one bay. The replay's pieces are
// layout/plan_replay_test.cc's. The checker's report the verifier needs is
// read once from the file the layout's check_report rule in BUILD.bazel made
// (layout/layout_report_file.h, run 039), as VerifyPlan would compute it; only
// the plan made for another version of the layout goes to VerifyPlan itself.

#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <optional>
#include <sstream>
#include <string>
#include <vector>

#include <gtest/gtest.h>

#include "layout/layout.h"
#include "layout/layout_check.h"
#include "layout/layout_model.h"
#include "layout/layout_plan.h"
#include "layout/layout_plan_stages.h"
#include "layout/layout_report_file.h"

namespace cell::layout {
namespace {

std::string LayoutDir() {
  const char* dir = std::getenv("LAYOUT_DIR");
  return dir != nullptr ? dir : "rover_cell/layouts";
}

std::string PlanDir() {
  const char* dir = std::getenv("PLAN_DIR");
  return dir != nullptr ? dir : "rover_cell/plans";
}

std::string ReadFile(const std::string& path) {
  std::ifstream in(path, std::ios::binary);
  std::stringstream s;
  s << in.rdbuf();
  return s.str();
}

// ----------------------------------------------------- the committed plan

struct Committed {
  std::string error;  // Why there is nothing to replay.
  Layout layout;
  std::string layout_path, plan_path, text, sha256;
  Plan plan;
  CheckReport report;  // The checker's, which VerifyPlan would compute.
};

const Committed& TheCommitted() {
  static const Committed* c = [] {
    auto* c = new Committed;
    std::string why;
    const std::optional<std::string> chosen = ReferenceLayout(VersionsPath(), &why);
    if (!chosen) {
      c->error = "no layout is chosen: " + why;
      return c;
    }
    std::optional<Layout> l = LoadLayout(LayoutDir() + "/" + *chosen + ".json", &why);
    if (!l) {
      c->error = "the chosen layout does not load: " + why;
      return c;
    }
    c->layout = *l;
    if (c->layout.base != "rover_lane") {
      c->error = "the chosen layout, " + c->layout.name +
                 ", is not of the rover cell: no plan of it is replayed";
      return c;
    }
    c->layout_path = LayoutDir() + "/" + c->layout.name + ".json";
    c->plan_path = PlanDir() + "/" + c->layout.name + ".json";
    c->text = ReadFile(c->plan_path);
    if (c->text.empty()) {
      c->error = "the chosen layout " + c->layout.name + " has no committed plan " +
                 c->plan_path;
      return c;
    }
    std::string error;
    std::optional<Plan> p = PlanFromJson(c->text, &error);
    if (!p) {
      c->error = c->plan_path + ": " + error;
      return c;
    }
    c->plan = *p;
    c->sha256 = Sha256OfFile(c->layout_path);
    std::optional<CheckReport> report =
        CheckReportOf(c->layout, c->sha256, ModelPaths::FromEnvironment(), ReportDir(), &why);
    if (!report) {
      c->error = "no checker report of " + c->layout.name + ": " + why;
      return c;
    }
    c->report = *report;
    return c;
  }();
  return *c;
}

std::string Faults(const VerifyReport& r) {
  std::string s;
  for (const std::string& f : r.faults) s += "  " + f + "\n";
  return s;
}

bool AnyFault(const VerifyReport& r, const std::vector<std::string>& words) {
  for (const std::string& f : r.faults) {
    bool all = true;
    for (const std::string& w : words) all = all && f.find(w) != std::string::npos;
    if (all) {
      std::printf("found: %s\n", f.c_str());
      return true;
    }
  }
  return false;
}

// VerifyPlan of the plan `p`, with the committed layout's checker report.
VerifyReport Verify(const Committed& c, const Plan& p, const VerifyOptions& o = {}) {
  return VerifyPlanWithReport(c.layout, ModelPaths::FromEnvironment(), p, c.sha256, c.report, o);
}

#define NEED_COMMITTED(c)                                                       \
  const Committed& c = TheCommitted();                                          \
  if (!c.error.empty()) FAIL() << c.error;

TEST(Committed, PassesTheVerifier) {
  NEED_COMMITTED(c);
  const VerifyReport r =
      Verify(c, c.plan);
  EXPECT_TRUE(r.ok) << r.faults.size() << " faults:\n" << Faults(r);
  EXPECT_TRUE(r.faults.empty());
  const double floor = c.plan.figures.clearance_m - VerifyOptions{}.tolerance_m;
  EXPECT_GE(r.least_clearance_m, floor);
  EXPECT_GE(r.least_arm_to_arm_m, floor);
  EXPECT_GT(r.queries, 0);
  EXPECT_FALSE(r.least.empty());
  EXPECT_EQ(r.joint_margins.size(), 5u);
  std::printf("least clearance %.4f m, least arm to arm %.4f m, least joint margin %.2f deg, "
              "%d waits %.1f s, %lld queries\n",
              r.least_clearance_m, r.least_arm_to_arm_m, r.least_joint_margin_deg, r.waits,
              r.wait_s, static_cast<long long>(r.queries));
}

// Clearance between the plan's own samples: the committed plan replayed at a
// reference interval much finer than its sample_s, the probe of
// //:clearance_dips (docs/layout.md, sample_s), with every distance the
// verifier measures at every sample looked at. No sample of a pair not near
// by design may be below the plan's clearance (clearance_m; a pair in a
// working zone, Closest::zone, below work_clearance_m, run 173): the test above holds
// the plan at its own samples, this one between them, from `from_s` to
// `to_s` (to_s < 0: to the end).
void HoldsItsClearanceBetweenItsSamples(const Committed& c, double from_s, double to_s) {
  constexpr double kReferenceS = 0.002;
  ASSERT_LT(kReferenceS, c.plan.figures.sample_s);
  const double clearance = c.plan.figures.clearance_m;
  const double work = c.layout.margins.work_clearance_m;  // 0: no zones.
  Closest least, least_zone;
  long samples = 0, below = 0;
  VerifyOptions o;
  o.edges = false;
  o.sample_s = kReferenceS;
  o.from_s = from_s;
  o.to_s = to_s;
  o.on_sample = [&](double t, const std::vector<Closest>& measured) {
    ++samples;
    bool any = false;
    for (const Closest& m : measured) {
      if (m.by_design) continue;
      Closest& l = m.zone ? least_zone : least;
      any = any || m.distance < (m.zone ? work : clearance);
      if (m.distance < l.distance) {
        l = m;
        l.t = t;
      }
    }
    if (any) ++below;
  };
  const VerifyReport r =
      Verify(c, c.plan, o);
  std::printf("from %.3f to %.3f s at %g s: %ld samples, %ld below %.3f m; least %.6f m at step "
              "%d, t %.3f: %s to %s\n",
              from_s, to_s, kReferenceS, samples, below, clearance, least.distance, least.step,
              least.t, least.a.c_str(), least.b.c_str());
  const double span = to_s < 0.0 ? c.plan.bay_planned_s : to_s - from_s;
  EXPECT_GT(samples, static_cast<long>(span / kReferenceS) - 2);
  if (least_zone.distance < kSceneFar) {
    std::printf("in working zones: least %.6f m at step %d, t %.3f: %s to %s\n",
                least_zone.distance, least_zone.step, least_zone.t, least_zone.a.c_str(),
                least_zone.b.c_str());
  }
  EXPECT_EQ(below, 0);
  EXPECT_GE(least.distance, clearance);
  EXPECT_GE(least_zone.distance, work);
}

// On every push, the middle bay: from the first start to the last end of its
// steps, which takes in the bay before it going out and the bay after it
// coming in (run 177: the whole plan took 348.5 s of the suite after a change
// to layout/; this about a third of it).
TEST(Committed, HoldsItsClearanceBetweenItsSamplesInTheMiddleBay) {
  NEED_COMMITTED(c);
  int bays = 0;
  for (const StepTime& s : c.plan.steps) bays = std::max(bays, s.bay + 1);
  const int middle = bays / 2;
  double from_s = 1e300, to_s = 0.0;
  for (const StepTime& s : c.plan.steps) {
    if (s.bay != middle) continue;
    from_s = std::min(from_s, s.start);
    to_s = std::max(to_s, s.end);
  }
  ASSERT_LT(from_s, to_s) << "bay " << middle << " has no steps";
  HoldsItsClearanceBetweenItsSamples(c, from_s, to_s);
}

// The whole plan: in the weekly run only (layout/BUILD.bazel,
// plan_replay_committed_weekly_test).
TEST(Committed, HoldsItsClearanceBetweenItsSamples) {
  NEED_COMMITTED(c);
  HoldsItsClearanceBetweenItsSamples(c, 0.0, -1.0);
}

TEST(Committed, AnotherLayoutFileIsRefused) {
  NEED_COMMITTED(c);
  const VerifyReport r = VerifyPlan(c.layout, ModelPaths::FromEnvironment(), c.plan,
                                    std::string(64, '0'));
  EXPECT_FALSE(r.ok);
  ASSERT_EQ(r.faults.size(), 1u);
  EXPECT_NE(r.faults[0].find("the plan was made for another version of the layout"),
            std::string::npos);
}

TEST(Committed, JsonRoundTripIsByteIdentical) {
  NEED_COMMITTED(c);
  EXPECT_EQ(PlanToJson(c.plan), c.text);
}

// The breakages: each one gives a fault that names the thing broken.
VerifyOptions Quick(bool edges) {
  VerifyOptions o;
  o.schedule = false;
  o.edges = edges;
  return o;
}

// The arm that sets the modules, and the index of its plan.
int ModuleArmPlan(const Committed& c) {
  const Work* w = FindWork(c.layout, "module_set");
  if (w == nullptr) return -1;
  for (size_t k = 0; k < c.plan.arms.size(); ++k) {
    if (c.plan.arms[k].name == w->arm) return static_cast<int>(k);
  }
  return -1;
}

TEST(Committed, BreakagesAreFound) {
  NEED_COMMITTED(c);
  const ModelPaths paths = ModelPaths::FromEnvironment();
  const int ma = ModuleArmPlan(c);
  ASSERT_GE(ma, 0);
  const std::string arm = c.plan.arms[ma].name;
  const std::vector<Segment>& segs = c.plan.arms[ma].segments;

  {
    // A waypoint pushed 0.3 rad into joint 2: an edge is not free, or the
    // waypoint is out of range. A push need not bring every move into
    // something, so up to four moves are tried, those that carry a module
    // and have a waypoint inside first; the first that faults is the case.
    std::vector<int> moves;
    for (int pass = 0; pass < 3; ++pass) {
      for (size_t i = 0; i < segs.size(); ++i) {
        const Segment& g = segs[i];
        if (g.kind != "move" || g.path.size() < 2) continue;
        const bool inner = g.path.size() >= 3, module = g.held == "module";
        if ((pass == 0 && inner && module) || (pass == 1 && inner && !module) ||
            (pass == 2 && !inner)) {
          moves.push_back(static_cast<int>(i));
        }
      }
    }
    ASSERT_FALSE(moves.empty()) << "the module arm has no move";
    bool found = false;
    std::string faults;
    for (size_t m = 0; m < moves.size() && m < 4 && !found; ++m) {
      Plan p = c.plan;
      std::vector<Config>& path = p.arms[ma].segments[moves[m]].path;
      const size_t k = path.size() >= 3 ? path.size() / 2 : path.size() - 1;
      path[k][1] += 0.3;
      const VerifyReport r = Verify(c, p, Quick(true));
      found = AnyFault(r, {"arm " + arm, "not free"}) || AnyFault(r, {"arm " + arm, "outside"}) ||
              (k + 1 == path.size() && AnyFault(r, {"arm " + arm, "move ends"}));
      faults += Faults(r);
    }
    EXPECT_TRUE(found) << faults;
  }
  {
    // A work segment's end 1 s earlier, the segments after it left alone.
    Plan p = c.plan;
    int g = -1;
    for (size_t i = 0; i + 1 < segs.size() && g < 0; ++i) {
      if (segs[i].kind == "work") g = static_cast<int>(i);
    }
    ASSERT_GE(g, 0);
    p.arms[ma].segments[g].t1 -= 1.0;
    const VerifyReport r = Verify(c, p, Quick(false));
    EXPECT_FALSE(r.ok);
    EXPECT_TRUE(AnyFault(r, {"arm " + arm, "gap"})) << Faults(r);
  }
  {
    // A strap bolt started before its rail is set: the bolting arm's
    // segments of the rail phase moved earlier together, to 1 s before the
    // set's end. The steps are found by their names in the plan's step times;
    // the bolt is the first one whose wait before it is long enough for the
    // move (run 043: in v17's plan the first bolt waits only 0.25 s).
    Plan p = c.plan;
    const StepTime* bolt = nullptr;
    int rail = -1;
    int pa = -1;
    int first = -1;
    double shift = 0.0;
    for (const StepTime& b : p.steps) {
      int r = -1;
      if (std::sscanf(b.what.c_str(), "bolt rail %d", &r) != 1) continue;
      int set_step = -1;
      for (const StepTime& s : p.steps) {
        if (set_step < 0 && s.what == "set rail " + std::to_string(r)) set_step = s.number;
      }
      int arm_index = -1;
      for (size_t k = 0; k < p.arms.size(); ++k) {
        if (p.arms[k].name == b.arm) arm_index = static_cast<int>(k);
      }
      if (set_step < 0 || arm_index < 0) continue;
      double set_end = -1.0;
      for (const ArmPlan& a : p.arms) {
        for (const Segment& s : a.segments) {
          if (s.step == set_step && s.kind == "work") set_end = s.t1;
        }
      }
      if (set_end <= 0.0) continue;
      const std::vector<Segment>& segments = p.arms[arm_index].segments;
      int f = -1;
      for (size_t i = 0; i < segments.size() && f < 0; ++i) {
        if (segments[i].step == b.number && segments[i].kind != "wait") f = static_cast<int>(i);
      }
      if (f <= 0 || segments[f - 1].kind != "wait") continue;
      const double sh = segments[f].t0 - set_end + 1.0;
      if (sh >= segments[f - 1].t1 - segments[f - 1].t0) continue;
      bolt = &b;
      rail = r;
      pa = arm_index;
      first = f;
      shift = sh;
      break;
    }
    ASSERT_NE(bolt, nullptr) << "no strap bolt with a wait before it long enough to move it before its rail's set ends";
    std::vector<Segment>& bs = p.arms[pa].segments;
    bs[first - 1].t1 -= shift;
    int last = first;
    while (last < static_cast<int>(bs.size()) && bs[last].kind != "wait") {
      bs[last].t0 -= shift;
      bs[last].t1 -= shift;
      ++last;
    }
    if (last < static_cast<int>(bs.size())) bs[last].t0 -= shift;
    const VerifyReport r = Verify(c, p, Quick(false));
    EXPECT_FALSE(r.ok);
    EXPECT_TRUE(AnyFault(r, {bolt->what, "rail " + std::to_string(rail) + "'s set has ended"}))
        << Faults(r);
  }
  {
    // A move's last waypoint 0.05 rad off: not at the step's pose.
    Plan p = c.plan;
    int g = -1;
    for (size_t i = 0; i < segs.size() && g < 0; ++i) {
      if (segs[i].kind == "move" && segs[i].path.size() >= 2) g = static_cast<int>(i);
    }
    ASSERT_GE(g, 0);
    p.arms[ma].segments[g].path.back()[0] += 0.05;
    const VerifyReport r = Verify(c, p, Quick(false));
    EXPECT_FALSE(r.ok);
    EXPECT_TRUE(AnyFault(r, {"arm " + arm, "move ends", "off"})) << Faults(r);
  }
  {
    // A held module made "".
    Plan p = c.plan;
    int g = -1;
    for (size_t i = 0; i < segs.size() && g < 0; ++i) {
      if (segs[i].held == "module") g = static_cast<int>(i);
    }
    ASSERT_GE(g, 0);
    p.arms[ma].segments[g].held = "";
    const VerifyReport r = Verify(c, p, Quick(false));
    EXPECT_FALSE(r.ok);
    EXPECT_TRUE(AnyFault(r, {"arm " + arm, "holding \"\"", "holding \"module\""})) << Faults(r);
  }
  {
    // A wait's reason emptied.
    Plan p = c.plan;
    int pa = -1, g = -1;
    for (size_t k = 0; k < p.arms.size() && g < 0; ++k) {
      for (size_t i = 0; i < p.arms[k].segments.size() && g < 0; ++i) {
        if (p.arms[k].segments[i].kind == "wait") {
          pa = static_cast<int>(k);
          g = static_cast<int>(i);
        }
      }
    }
    ASSERT_GE(g, 0);
    p.arms[pa].segments[g].reason = "";
    const VerifyReport r = Verify(c, p, Quick(false));
    EXPECT_FALSE(r.ok);
    EXPECT_TRUE(AnyFault(r, {"arm " + p.arms[pa].name, "wait with no reason"})) << Faults(r);
  }
}


const StepTime* StepOf(const Plan& p, int number) {
  for (const StepTime& t : p.steps) {
    if (t.number == number) return &t;
  }
  return nullptr;
}

bool Begins(const std::string& s, const std::string& with) { return s.rfind(with, 0) == 0; }

TEST(Committed, TamperingIsFound) {
  NEED_COMMITTED(c);
  const ModelPaths paths = ModelPaths::FromEnvironment();
  const int ma = ModuleArmPlan(c);
  ASSERT_GE(ma, 0);
  const std::string arm = c.plan.arms[ma].name;
  const std::vector<Segment>& segs = c.plan.arms[ma].segments;
  {
    // Figures of the plan's own that would loosen the checks.
    Plan p = c.plan;
    p.figures.sample_s = 10.0;
    p.figures.edge_resolution = 5.0;
    const VerifyReport r = Verify(c, p, Quick(false));
    EXPECT_TRUE(AnyFault(r, {"figure sample_s is 10"})) << Faults(r);
    EXPECT_TRUE(AnyFault(r, {"figure edge_resolution is 5"})) << Faults(r);
  }
  {
    // One move's world emptied.
    Plan p = c.plan;
    int g = -1;
    for (size_t i = 0; i < segs.size(); ++i) {
      if (segs[i].kind == "move" && !segs[i].built.modules.empty()) g = static_cast<int>(i);
    }
    ASSERT_GE(g, 0);
    p.arms[ma].segments[g].built = Built{};
    const VerifyReport r = Verify(c, p, Quick(false));
    EXPECT_TRUE(AnyFault(r, {"arm " + arm, "its move", "planned in a bay without"})) << Faults(r);
  }
  {
    // A middle sample of a leg moved 0.05 rad.
    Plan p = c.plan;
    int g = -1;
    for (size_t i = 0; i < segs.size() && g < 0; ++i) {
      if (segs[i].kind == "approach" && segs[i].path.size() >= 3) g = static_cast<int>(i);
    }
    ASSERT_GE(g, 0);
    std::vector<Config>& path = p.arms[ma].segments[g].path;
    path[path.size() / 2][1] += 0.05;
    const VerifyReport r = Verify(c, p, Quick(false));
    EXPECT_TRUE(AnyFault(r, {"arm " + arm, "its approach", "at sample"})) << Faults(r);
  }
  {
    // A wait that stands neither at the wait pose nor where a retreat ended:
    // the first wait of the module arm put at the next move's second waypoint.
    Plan p = c.plan;
    std::vector<Segment>& ps = p.arms[ma].segments;
    int g = -1;
    for (size_t i = 0; i + 1 < ps.size() && g < 0; ++i) {
      if (ps[i].kind == "wait" && ps[i + 1].kind == "move" && ps[i + 1].path.size() >= 2) {
        g = static_cast<int>(i);
      }
    }
    ASSERT_GE(g, 0);
    ps[g].path[0] = ps[g + 1].path[1];
    ps[g + 1].path[0] = ps[g + 1].path[1];
    const VerifyReport r = Verify(c, p, Quick(false));
    EXPECT_TRUE(AnyFault(r, {"arm " + arm, "its wait", "stands neither"})) << Faults(r);
  }
  // R22 along the schedule, in a short stretch of it.
  {
    // A pin arm's longest wait before a locate put at that locate's work pose: the
    // tool's nose then stands 5 to 10 mm from the rail outside its work. Measured
    // in the wait's last second, when its module is set and its rails are on
    // (run 142: rover_cell_v7's longest such wait begins before them).
    Plan p = c.plan;
    int pa = -1, g = -1, w = -1;
    double longest = 0.0;
    for (size_t k = 0; k < p.arms.size(); ++k) {
      if (static_cast<int>(k) == ma) continue;
      const std::vector<Segment>& as = p.arms[k].segments;
      for (size_t i = 0; i < as.size(); ++i) {
        if (as[i].kind != "wait" || as[i].t1 - as[i].t0 <= longest) continue;
        for (size_t j = i + 1; j < as.size(); ++j) {
          if (as[j].kind != "work") continue;
          // Only a wait whose next work is the locate.
          const StepTime* st = StepOf(p, as[j].step);
          if (st != nullptr && Begins(st->what, "locate ")) {
            pa = static_cast<int>(k);
            g = static_cast<int>(i);
            w = static_cast<int>(j);
            longest = as[i].t1 - as[i].t0;
          }
          break;
        }
      }
    }
    ASSERT_GE(g, 0);
    Segment& wait = p.arms[pa].segments[g];
    wait.path[0] = p.arms[pa].segments[w].path[0];
    VerifyOptions o = Quick(false);
    o.schedule = true;
    o.from_s = std::max(wait.t0, wait.t1 - 1.0);
    o.to_s = wait.t1;
    const VerifyReport r = Verify(c, p, o);
    const std::string name = p.arms[pa].name;
    EXPECT_TRUE(AnyFault(r, {"(step " + std::to_string(wait.step) + ") arm " + name, " to ",
                             "below"}))
        << Faults(r);
  }
  {
    // A locate and the pin after it at the same hole exchanged in time.
    Plan p = c.plan;
    int pa = -1, a = -1, b = -1;
    for (size_t k = 0; k < p.arms.size() && pa < 0; ++k) {
      const std::vector<Segment>& as = p.arms[k].segments;
      for (size_t i = 0; i + 1 < as.size() && pa < 0; ++i) {
        const StepTime* s0 = StepOf(p, as[i].step);
        const StepTime* s1 = StepOf(p, as[i + 1].step);
        if (as[i].kind == "work" && as[i + 1].kind == "work" && s0 && s1 &&
            Begins(s0->what, "locate ") && Begins(s1->what, "pin ")) {
          pa = static_cast<int>(k);
          a = as[i].step;
          b = as[i + 1].step;
        }
      }
    }
    ASSERT_GE(pa, 0);
    double t = 0.0;
    for (Segment& g : p.arms[pa].segments) {
      if (g.step == a && g.kind != "wait") {
        g.step = b;
        t = g.t0;
      } else if (g.step == b && g.kind != "wait") {
        g.step = a;
      }
    }
    VerifyOptions o = Quick(false);
    o.schedule = true;
    o.from_s = t;
    o.to_s = t + 0.2;
    const VerifyReport r = Verify(c, p, o);
    const StepTime* sa = StepOf(p, a);
    EXPECT_TRUE(AnyFault(r, {"before step " + std::to_string(a) + " (" + sa->what +
                             ") has ended"}))
        << Faults(r);
  }
}

// ----------------------------------------------------- bays back to back

// The committed plan of several bays doctored between its bays: each change
// must fault. Skipped while the committed plan has one bay.
BayEvent* EventOf(Plan& p, int bay, const std::string& kind) {
  for (BayEvent& e : p.events) {
    if (e.bay == bay && e.kind == kind) return &e;
  }
  return nullptr;
}

// One rover takes both ways, which share their zone: bay 1's tube comes in
// once bay 0's bay out has ended, so a tube_in moved 10 s earlier starts
// before it ends. With two rovers (run 173; the chosen layout since run 193)
// the second follows the first in: the tube_in then starts before the bay
// out does.
TEST(Bays, TheNextTubeBeforeTheBayIsOutIsFound) {
  const Committed& c = TheCommitted();
  ASSERT_TRUE(c.error.empty()) << c.error;
  if (c.plan.bays < 2) GTEST_SKIP() << "the committed plan has one bay";
  Plan p = c.plan;
  BayEvent* in = EventOf(p, 1, "tube_in");
  const BayEvent* out = EventOf(p, 0, "bay_out");
  ASSERT_NE(in, nullptr);
  ASSERT_NE(out, nullptr);
  in->t0 -= 10.0;
  in->t1 -= 10.0;
  const VerifyReport r = Verify(c, p, Quick(false));
  EXPECT_TRUE(AnyFault(r, {"bay 1: tube_in starts", "before bay 0's bay_out ends"}) ||
              AnyFault(r, {"bay 1: tube_in starts", "before bay 0's bay_out starts",
                           "the second rover follows the first in"}))
      << Faults(r);
}

// Every arm stands at its wait pose through bay out, so an arm moved off it
// is found.
TEST(Bays, AnArmOffItsWaitPoseDuringABayOutIsFound) {
  const Committed& c = TheCommitted();
  ASSERT_TRUE(c.error.empty()) << c.error;
  if (c.plan.bays < 2) GTEST_SKIP() << "the committed plan has one bay";
  Plan p = c.plan;
  const BayEvent* out = EventOf(p, 0, "bay_out");
  const BayEvent* release = EventOf(p, 0, "release");
  ASSERT_NE(out, nullptr);
  ASSERT_NE(release, nullptr);
  const double mid = 0.5 * (out->t0 + out->t1);
  // The last arm that waits through it (task 248: under ways_when_clear an
  // arm may still be on its way back to wait while the bay goes out).
  ArmPlan* arm = nullptr;
  Segment* held = nullptr;
  for (ArmPlan& b : p.arms) {
    for (Segment& g : b.segments) {
      if (g.kind == "wait" && g.t0 < mid && mid < g.t1 && !g.path.empty()) {
        arm = &b;
        held = &g;
      }
    }
  }
  ASSERT_NE(held, nullptr);
  held->path[0][0] += 0.2;
  const ArmPlan& a = *arm;
  const VerifyReport r = Verify(c, p, Quick(false));
  EXPECT_TRUE(AnyFault(r, {"bay 0: arm " + a.name, "is not at its wait pose", "during bay_out"}))
      << Faults(r);
}

TEST(Bays, AnArmOfTheNextBayBeforeItsClampEndsIsFound) {
  const Committed& c = TheCommitted();
  ASSERT_TRUE(c.error.empty()) << c.error;
  if (c.plan.bays < 2) GTEST_SKIP() << "the committed plan has one bay";
  // Bay 1's tube and clamp 30 s later: its arms now start before its clamp
  // has ended.
  Plan p = c.plan;
  for (const char* kind : {"tube_in", "clamp"}) {
    BayEvent* e = EventOf(p, 1, kind);
    ASSERT_NE(e, nullptr);
    e->t0 += 30.0;
    e->t1 += 30.0;
  }
  const VerifyReport r = Verify(c, p, Quick(false));
  EXPECT_TRUE(AnyFault(r, {"bay 1: arm", "before the bay's clamp ends"})) << Faults(r);
  // The first such step touches the bay: a set, never a take (R10).
  for (const std::string& f : r.faults) {
    if (f.find("before the bay's clamp ends") == std::string::npos) continue;
    const size_t at = f.find(" of step ");
    ASSERT_NE(at, std::string::npos) << f;
    const long step = std::strtol(f.c_str() + at + 9, nullptr, 10);
    for (const StepTime& t : p.steps) {
      if (t.number == step) EXPECT_FALSE(Begins(t.what, "take ")) << f;
    }
  }
}

TEST(Bays, AnEarlyTakeBeforeTheClampVerifies) {
  const Committed& c = TheCommitted();
  ASSERT_TRUE(c.error.empty()) << c.error;
  if (c.plan.bays < 2) GTEST_SKIP() << "the committed plan has one bay";
  // R10: a later bay's first take of a rail may run while its tube comes in.
  const BayEvent* clamp = nullptr;
  for (const BayEvent& e : c.plan.events) {
    if (e.bay == 1 && e.kind == "clamp") clamp = &e;
  }
  ASSERT_NE(clamp, nullptr);
  const StepTime* take = nullptr;
  for (const StepTime& t : c.plan.steps) {
    if (t.bay == 1 && take == nullptr && Begins(t.what, "take rail ")) take = &t;
  }
  ASSERT_NE(take, nullptr);
  if (take->start >= clamp->t1) GTEST_SKIP() << "the committed plan has no early take";
  const VerifyReport r = Verify(c, c.plan, Quick(false));
  EXPECT_TRUE(r.ok) << Faults(r);
}

TEST(Bays, ATakeAtTheFirstBaysPalletPointIsFound) {
  const Committed& c = TheCommitted();
  ASSERT_TRUE(c.error.empty()) << c.error;
  if (c.plan.bays < 2) GTEST_SKIP() << "the committed plan has one bay";
  // Bay 1's first take done at pallet point k, bay 0's, not at 9 + k.
  Plan p = c.plan;
  const int ma = ModuleArmPlan(c);
  ASSERT_GE(ma, 0);
  const int n = static_cast<int>(p.steps.size()) / p.bays;
  int take = -1, per_bay = 0;
  for (const StepTime& s : p.steps) {
    if (s.bay != 0 || !Begins(s.what, "take module ")) continue;
    if (take < 0) take = s.number;
    ++per_bay;
  }
  ASSERT_GT(take, 0);
  std::vector<Segment>& segs = p.arms[ma].segments;
  int copied = 0;
  for (Segment& later : segs) {
    if (later.step != take + n || later.kind == "wait" || later.kind == "move") continue;
    for (const Segment& first : c.plan.arms[ma].segments) {
      if (first.step == take && first.kind == later.kind) {
        later.path = first.path;
        ++copied;
      }
    }
  }
  ASSERT_GT(copied, 0);
  const VerifyReport r = Verify(c, p, Quick(false));
  EXPECT_TRUE(AnyFault(r, {"step " + std::to_string(take + n),
                           "pose of module_take " + std::to_string(per_bay)}))
      << Faults(r);
}

}  // namespace
}  // namespace cell::layout
