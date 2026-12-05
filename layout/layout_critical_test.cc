// The critical chains of layout/layout_critical.h on two committed rover
// plans, rover_cell_v1 (three bays, the module arm, two pin arms and the
// bolt arm) and rover_cell_v4 (three bays, two module arms, built in three
// stages with two transfers a bay).
// Every link's times join the one before with no gap but its named wait,
// each chain runs from the bay before's release (bay 0: the tube_in) to its
// own release, and where the scheduler wrote that a block waited for a step,
// the chain names the same step. Part of //:plan_replay_test.
//
// The flat rack's test pinned one small plan's chain link by link (one bay,
// one pin arm, worked out by hand) and the infeed layout's bay 2 span; no
// rover plan has such a hand-derived chain, so the links are held to the
// properties those figures stood for: the chain starts with the tube coming
// in, its clamp and the module arm's first rail, ends with a pin arm's swage
// and the release, and a later bay's chain spans the time between the two
// releases' ends.

#include <cmath>
#include <cstdlib>
#include <fstream>
#include <memory>
#include <optional>
#include <sstream>
#include <string>
#include <vector>

#include <gtest/gtest.h>

#include "layout/layout.h"
#include "layout/layout_check.h"
#include "layout/layout_critical.h"
#include "layout/layout_model.h"
#include "layout/layout_plan.h"
#include "layout/layout_report_file.h"
#include "layout/layout_scene.h"

namespace cell::layout {
namespace {

constexpr double kTol = 1e-6;

std::string Env(const char* name, const char* fallback) {
  const char* value = std::getenv(name);
  return value != nullptr && value[0] != '\0' ? value : fallback;
}

struct Chains {
  std::string error;
  Layout layout;
  Plan plan;
  std::vector<CriticalChain> chains;
};

Chains Load(const std::string& name) {
  Chains c;
  const std::optional<Layout> layout =
      LoadLayout(Env("LAYOUT_DIR", "rover_cell/layouts") + "/" + name + ".json", &c.error);
  if (!layout) return c;
  c.layout = *layout;
  std::ifstream in(Env("PLAN_DIR", "rover_cell/plans") + "/" + name + ".json", std::ios::binary);
  std::stringstream text;
  text << in.rdbuf();
  const std::optional<Plan> plan = PlanFromJson(text.str(), &c.error);
  if (!plan) return c;
  c.plan = *plan;
  const ModelPaths paths = ModelPaths::FromEnvironment();
  const std::string path = Env("LAYOUT_DIR", "rover_cell/layouts") + "/" + name + ".json";
  const std::optional<CheckReport> checked =
      CheckReportOf(c.layout, Sha256OfFile(path), paths, ReportDir(), &c.error);
  if (!checked) return c;
  const CheckReport& check = *checked;
  const std::unique_ptr<LayoutScene> scene =
      LayoutScene::Load(c.layout, paths, check.joint_margin_deg, &c.error);
  if (!scene) return c;
  const PlanPlayer player(*scene, check, c.plan);
  c.chains = CriticalChains(c.layout, check, *scene, player, &c.error);
  return c;
}

const Chains& Small() {
  static const Chains* c = new Chains(Load("rover_cell_v1"));
  return *c;
}

// A staged plan (every rover layout from v1 on is staged).
const Chains& Chosen() {
  static const Chains* c = new Chains(Load("rover_cell_v4"));
  return *c;
}

const BayEvent* EventOf(const Plan& p, const std::string& kind, int bay) {
  for (const BayEvent& e : p.events) {
    if (e.kind == kind && e.bay == bay) return &e;
  }
  return nullptr;
}

// The links join: each starts where the one before hands over plus its
// wait, the chain's seconds are its span, and a block's split adds up.
void ExpectJoined(const CriticalChain& c) {
  ASSERT_FALSE(c.links.empty());
  double at = c.from_s, total = 0.0;
  for (const ChainLink& l : c.links) {
    EXPECT_NEAR(l.start - l.wait_s, at, kTol) << l.what;
    EXPECT_GE(l.wait_s, 0.0) << l.what;
    EXPECT_NEAR(l.way_s + l.hold_s, l.wait_s, kTol) << l.what;
    if (l.wait_s > 0.0) {
      EXPECT_FALSE(l.wait_cause.empty()) << l.what;
    }
    EXPECT_GE(l.end, l.start - kTol) << l.what;
    EXPECT_NEAR(l.motion_s + l.work_s + l.inner_wait_s, l.end - l.start, kTol) << l.what;
    total += l.wait_s + (l.end - l.start);
    at = l.end;
  }
  EXPECT_NEAR(at, c.to_s, kTol);
  EXPECT_NEAR(total, c.to_s - c.from_s, kTol);
  EXPECT_EQ(c.links.back().what, "release " + std::to_string(c.bay));
}

TEST(LayoutCritical, SmallPlansChainIsKnown) {
  const Chains& s = Small();
  ASSERT_EQ(s.chains.size(), 3u) << s.error;
  const CriticalChain& c = s.chains[0];
  ExpectJoined(c);
  EXPECT_NEAR(c.from_s, 0.0, kTol);
  const BayEvent* release = EventOf(s.plan, "release", 0);
  ASSERT_NE(release, nullptr);
  EXPECT_NEAR(c.to_s, release->t1, kTol);
  ASSERT_GE(c.links.size(), 4u);
  EXPECT_EQ(c.links[0].what, "tube_in 0");
  EXPECT_EQ(c.links[1].what, "clamp 0");
  EXPECT_EQ(c.links[2].what, "take rail 0");
  EXPECT_EQ(c.links[2].arm, "module_arm");
  EXPECT_EQ(c.links[2].cause, "clamp");
  const ChainLink& last = c.links[c.links.size() - 2];
  EXPECT_EQ(last.what.rfind("swage ", 0), 0u) << last.what;
  EXPECT_EQ(last.arm.rfind("pin_arm", 0), 0u) << last.arm;
  // What each arm spends on it: the events first, then the arms.
  ASSERT_GE(c.arms.size(), 2u);
  EXPECT_GT(c.arms[0].work_s, 0.0);
  // The other arms' ends.
  EXPECT_FALSE(c.next.empty());
}

// Where the scheduler wrote "for step N" on the wait just before a block
// on a chain that starts at its ready time, the chain names step N (by
// what it does).
int CheckNeeds(const Chains& s) {
  int checked = 0;
  for (const CriticalChain& c : s.chains) {
    for (const ChainLink& l : c.links) {
      if (l.event || l.wait_s > 0.0) continue;
      for (const ArmPlan& a : s.plan.arms) {
        if (a.name != l.arm) continue;
        for (const Segment& g : a.segments) {
          if (g.kind != "wait" || std::abs(g.t1 - l.start) > kTol) continue;
          if (g.reason.rfind("for step ", 0) != 0) continue;
          // A later bay's reasons carry bay 0's step numbers (the bays
          // are planned alone and joined), so the step is matched by what
          // it does.
          const size_t open = g.reason.find('(');
          const std::string named = g.reason.substr(open, g.reason.find(')') - open + 1);
          EXPECT_EQ(l.cause, "need") << l.what << ": " << g.reason;
          EXPECT_NE(l.text.find(named), std::string::npos) << l.text << " / " << g.reason;
          ++checked;
        }
      }
    }
  }
  return checked;
}

TEST(LayoutCritical, AgreesWithTheSchedulersNeeds) {
  ASSERT_EQ(Small().chains.size(), 3u) << Small().error;
  ASSERT_EQ(Chosen().chains.size(), 3u) << Chosen().error;
  EXPECT_GE(CheckNeeds(Small()) + CheckNeeds(Chosen()), 3);
}

TEST(LayoutCritical, ChosenLayoutsLaterBaysSpanTheTimeBetweenReleases) {
  const Chains& s = Chosen();
  ASSERT_EQ(s.chains.size(), 3u) << s.error;
  for (const CriticalChain& c : s.chains) ExpectJoined(c);
  std::vector<double> releases;
  for (int b = 0; b < 3; ++b) {
    const BayEvent* e = EventOf(s.plan, "release", b);
    ASSERT_NE(e, nullptr) << b;
    releases.push_back(e->t1);
  }
  // A later bay's chain runs from the bay before's release to its own.
  for (int b = 1; b < 3; ++b) {
    EXPECT_NEAR(s.chains[b].from_s, releases[b - 1], 1e-3) << b;
    EXPECT_NEAR(s.chains[b].to_s - s.chains[b].from_s, releases[b] - releases[b - 1], 1e-3) << b;
  }
  for (const CriticalChain& c : s.chains) {
    EXPECT_EQ(c.links[c.links.size() - 2].what.rfind("swage ", 0), 0u) << c.bay;
    EXPECT_FALSE(c.next.empty()) << c.bay;
  }
}

// Staged work: each bay's chain runs through both of its transfers, in
// order, each one reached from the stages before it (its cause "stage"),
// and the links still join with no gap.
TEST(LayoutCritical, StagedChainsRunThroughTheTransfers) {
  for (const Chains* s : {&Small(), &Chosen()}) {
    ASSERT_EQ(s->chains.size(), 3u) << s->error;
    ASSERT_TRUE(s->layout.staging.has_value());
    for (const CriticalChain& c : s->chains) {
      ExpectJoined(c);
      std::vector<std::string> moves;
      for (const ChainLink& l : c.links) {
        if (l.event && l.what.rfind("transfer ", 0) == 0) {
          moves.push_back(l.what);
          EXPECT_EQ(l.cause, "stage") << l.what;
        }
      }
      const std::string b = std::to_string(c.bay);
      EXPECT_EQ(moves, (std::vector<std::string>{"transfer " + b + " to stage 2",
                                                 "transfer " + b + " to stage 3"}))
          << s->layout.name << " bay " << b;
    }
  }
}

// modules_start "take_ahead" (run 192, rover_cell_v6_two_ta_sw): the
// chains still join and agree with the scheduler's needs, and a module set
// whose motion waits for a strap bolt is on a chain by that need (the time
// model's rule is the planner's: the set, not the take, after its two rails'
// bolts).
TEST(LayoutCritical, TakeAheadSetsNeedTheirRailsBolts) {
  const Chains s = Load("rover_cell_v6_two_ta_sw");
  ASSERT_EQ(s.chains.size(), 3u) << s.error;
  for (const CriticalChain& c : s.chains) ExpectJoined(c);
  EXPECT_GE(CheckNeeds(s), 1);
  int set_after_bolt = 0;
  for (const CriticalChain& c : s.chains) {
    for (const ChainLink& l : c.links) {
      set_after_bolt += l.what.rfind("set module ", 0) == 0 && l.cause == "need" &&
                        l.text.find("bolt rail") != std::string::npos;
      EXPECT_FALSE(l.what.rfind("take module ", 0) == 0 && l.cause == "need" &&
                   l.text.find("bolt rail") != std::string::npos)
          << l.text;
    }
  }
  EXPECT_GE(set_after_bolt, 1);
}

}  // namespace
}  // namespace cell::layout
