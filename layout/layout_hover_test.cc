// A wait at the approach pose (layout/layout_hover.h): which steps may wait
// there, the block split at its approach, R21's wait before an approach,
// and the scheduler's choice between the block whole and the block split, in
// a world of windows in time: the way down taken until an instant, the move
// or the place above taken for a while.

#include "layout/layout_hover.h"

#include <algorithm>
#include <string>
#include <vector>

#include <gtest/gtest.h>

#include "layout/layout.h"
#include "layout/layout_line.h"
#include "layout/layout_plan_data.h"

namespace cell::layout {
namespace {

const double kShift = 0.25;

Config At(double q) {
  Config c{};
  c[0] = q;
  return c;
}

Segment Seg(const std::string& kind, double t0, double t1, const std::string& held,
            std::vector<Config> path) {
  Segment s;
  s.kind = kind;
  s.step = 47;
  s.t0 = t0;
  s.t1 = t1;
  s.tool = "module_gripper";
  s.held = held;
  s.path = std::move(path);
  return s;
}

// A set as the planner builds it: a carry of 2.0 s, an approach leg of
// 0.3 s, a work of 3.0 s, from the block's start.
struct Block {
  std::vector<Segment> segs;
};

Block Set(const std::string& held = "module") {
  return {{Seg("move", 0.0, 2.0, held, {At(0.0), At(1.0)}),
           Seg("approach", 2.0, 2.3, held, {At(1.0), At(1.2)}),
           Seg("work", 2.3, 5.3, held, {At(1.2)})}};
}

// The scheduler's answer for a block at a start.
struct Conflict {
  bool any = false;
  double t = 0.0;
};

// What is in the way: the way down (the approach leg and the work) until
// `down_free`; the move during [move0, move1); the approach pose, for an arm
// standing there, during [pose0, pose1).
struct World {
  double down_free = 0.0;
  double move0 = 0.0, move1 = 0.0;
  double pose0 = 0.0, pose1 = 0.0;
  mutable int asked =
      0;  // Calls, counted by a const call (HoverAtApproach takes it by const reference).

  Conflict operator()(const Block& b, double s) const {
    ++asked;
    Conflict out;
    auto hit = [&](double t) {
      if (!out.any || t < out.t) out = {true, t};
    };
    for (const Segment& g : b.segs) {
      const double t0 = s + g.t0, t1 = s + g.t1;
      if (g.kind == "move" && t0 < move1 && t1 > move0) hit(std::max(t0, move0));
      if (g.kind == "wait" && t0 < pose1 && t1 > pose0) hit(std::max(t0, pose0));
      if ((g.kind == "approach" || g.kind == "work") && t0 < down_free) hit(t0);
    }
    return out;
  }
};

std::string Why(const Conflict& c) {
  return "for the other arm to pass: at " + std::to_string(c.t);
}

// The block whole: the first start, ready plus a number of shifts, that is free.
double Whole(World* w, const Block& b, double ready) {
  double s = ready;
  while ((*w)(b, s).any) s += kShift;
  return s;
}

TEST(Hover, OnlyASetThatCarriesAPartUnderTheField) {
  Layout l;
  EXPECT_FALSE(HoversAt(l, "module_set"));
  l.line = Line{};
  EXPECT_FALSE(WaitsAtApproach(l));
  EXPECT_FALSE(HoversAt(l, "module_set"));
  l.line->wait_at_approach = true;
  EXPECT_TRUE(HoversAt(l, "module_set"));
  EXPECT_TRUE(HoversAt(l, "rail_set"));
  for (const char* kind : {"module_take", "rail_take", "rivet", "strap_bolt", "pins_take", ""}) {
    EXPECT_FALSE(HoversAt(l, kind)) << kind;
  }
}

TEST(Hover, TheApproachAfterAMoveThatHoldsThePart) {
  EXPECT_EQ(HoverApproach(Set().segs), 1);
  EXPECT_EQ(HoverApproach(Set("").segs), -1);  // Nothing held: a take, a fastening.
  Block no_move = Set();
  no_move.segs.erase(no_move.segs.begin());
  EXPECT_EQ(HoverApproach(no_move.segs),
            -1);  // A second work at one pose: no move, no approach pose to stand at.
  Block took = Set();
  took.segs[0].held = "";
  EXPECT_EQ(HoverApproach(took.segs), -1);
  EXPECT_EQ(HoverApproach({}), -1);
}

TEST(Hover, TheWaitStandsAtTheApproachPoseAndEveryLaterSegmentIsAsMuchLater) {
  const Block b = Set();
  const std::vector<Segment> h = WithHover(b.segs, 1, 1.5);
  ASSERT_EQ(h.size(), 4u);
  EXPECT_EQ(h[0].kind, "move");
  EXPECT_EQ(h[0].t1, 2.0);
  EXPECT_EQ(h[1].kind, "wait");
  EXPECT_EQ(h[1].t0, 2.0);
  EXPECT_EQ(h[1].t1, 3.5);
  EXPECT_EQ(h[1].step, 47);
  EXPECT_EQ(h[1].held, "module");
  EXPECT_EQ(h[1].tool, "module_gripper");
  ASSERT_EQ(h[1].path.size(), 1u);
  EXPECT_EQ(h[1].path[0], At(1.0));
  EXPECT_EQ(h[2].kind, "approach");
  EXPECT_EQ(h[2].t0, 3.5);
  EXPECT_EQ(h[2].t1, 3.8);
  EXPECT_EQ(h[3].t0, 3.8);
  EXPECT_EQ(h[3].t1, 6.8);

  // R21's wait before its approach: that one, and no other.
  EXPECT_TRUE(WaitBeforeItsApproach(h, 1));
  EXPECT_FALSE(WaitBeforeItsApproach(h, 0));
  EXPECT_FALSE(WaitBeforeItsApproach(h, 2));
  std::vector<Segment> elsewhere = h;
  elsewhere[1].path = {At(0.5)};  // Not where the move ended.
  EXPECT_FALSE(WaitBeforeItsApproach(elsewhere, 1));
  std::vector<Segment> empty_handed = h;
  empty_handed[1].held = "";
  EXPECT_FALSE(WaitBeforeItsApproach(empty_handed, 1));
  std::vector<Segment> other_step = h;
  other_step[0].step = 46;
  EXPECT_FALSE(WaitBeforeItsApproach(other_step, 1));
  // A wait before the move is the scheduler's ordinary one.
  std::vector<Segment> before_move = b.segs;
  before_move.insert(before_move.begin(), Seg("wait", -1.0, 0.0, "module", {At(0.0)}));
  EXPECT_FALSE(WaitBeforeItsApproach(before_move, 0));
}

TEST(Hover, TheWayDownTakenTheArmCarriesAtOnceAndWaitsAbove) {
  // The neighbour's grip lets go at 17.1 s. Whole, the block starts at the
  // first quarter second from 10 s whose approach begins after it: 15.25 s,
  // and the work 17.55 s.
  World w;
  w.down_free = 17.1;
  const Block b = Set();
  const double whole = Whole(&w, b, 10.0);
  EXPECT_DOUBLE_EQ(whole, 15.25);
  Block out;
  std::string before = "kept";
  const double s = HoverAtApproach(b, 10.0, whole, kShift, w, Why, &out, &before);
  EXPECT_DOUBLE_EQ(s, 10.0);
  EXPECT_EQ(before, "");
  ASSERT_EQ(out.segs.size(), 4u);
  const Segment& wait = out.segs[1];
  EXPECT_EQ(wait.kind, "wait");
  // The approach starts within 1/64 s after the way is free.
  const double down = s + out.segs[2].t0;
  EXPECT_GE(down, 17.1);
  EXPECT_LE(down, 17.1 + kShift / (1 << kHoverHalvings));
  EXPECT_LT(s + out.segs[3].t0, whole + b.segs[2].t0);  // The work earlier than whole.
  EXPECT_EQ(wait.reason.rfind("for the other arm to pass: at ", 0), 0u) << wait.reason;
  // The split block is free where the world says so.
  EXPECT_FALSE(w(out, s).any);
}

TEST(Hover, AMoveInTheWayIsMadeLaterAndTheRestOfTheWaitIsAbove) {
  // The first 0.6 s after ready the carry would cross another arm's: the
  // move starts three quarter seconds late, named by what it crossed.
  World w;
  w.down_free = 17.1;
  w.move0 = 9.0;
  w.move1 = 10.6;
  const Block b = Set();
  const double whole = Whole(&w, b, 10.0);
  Block out;
  std::string before;
  const double s = HoverAtApproach(b, 10.0, whole, kShift, w, Why, &out, &before);
  EXPECT_DOUBLE_EQ(s, 10.75);
  EXPECT_EQ(before.rfind("for the other arm to pass: at ", 0), 0u) << before;
  ASSERT_EQ(out.segs.size(), 4u);
  EXPECT_GE(s + out.segs[2].t0, 17.1);
  EXPECT_LE(s + out.segs[2].t0, 17.1 + kShift / (1 << kHoverHalvings));
  EXPECT_FALSE(w(out, s).any);
}

TEST(Hover, AnArmThatCannotStandAboveWaitsBeforeTheMove) {
  // The approach pose itself is taken from 13 s to 15 s: a carry that
  // would stand there then is not made; the first that arrives after is.
  World w;
  w.down_free = 17.1;
  w.pose0 = 13.0;
  w.pose1 = 15.0;
  const Block b = Set();
  const double whole = Whole(&w, b, 10.0);
  Block out;
  std::string before;
  const double s = HoverAtApproach(b, 10.0, whole, kShift, w, Why, &out, &before);
  EXPECT_DOUBLE_EQ(s, 13.0);  // Arrives at 15.0 s.
  EXPECT_FALSE(before.empty());
  EXPECT_FALSE(w(out, s).any);
  EXPECT_LE(s + out.segs[2].t0, 17.1 + kShift / (1 << kHoverHalvings));
}

TEST(Hover, NoGainNoSplit) {
  // The way down is free exactly when the whole block's approach begins:
  // the block is placed whole and nothing is written.
  World w;
  w.down_free = 17.25;
  const Block b = Set();
  const double whole = Whole(&w, b, 10.0);
  EXPECT_DOUBLE_EQ(whole, 15.25);
  Block out;
  std::string before = "kept";
  EXPECT_DOUBLE_EQ(HoverAtApproach(b, 10.0, whole, kShift, w, Why, &out, &before), whole);
  EXPECT_TRUE(out.segs.empty());
  EXPECT_EQ(before, "kept");
  // A block that may start when it is ready has nothing to split, and one
  // that holds nothing is never split.
  World free;
  EXPECT_DOUBLE_EQ(HoverAtApproach(b, 10.0, 10.0, kShift, free, Why, &out, &before), 10.0);
  EXPECT_EQ(free.asked, 0);
  EXPECT_DOUBLE_EQ(HoverAtApproach(Set(""), 10.0, whole, kShift, w, Why, &out, &before), whole);
  EXPECT_TRUE(out.segs.empty());
}

TEST(Hover, TheSearchAsksOncePerQuarterSecondNotPerPair) {
  // 21 quarter seconds of wait: one test each while the way down is taken,
  // then the halvings and the one that names the wait.
  World w;
  w.down_free = 17.1;
  const Block b = Set();
  const double whole = Whole(&w, b, 10.0);
  w.asked = 0;
  Block out;
  std::string before;
  HoverAtApproach(b, 10.0, whole, kShift, w, Why, &out, &before);
  EXPECT_LE(w.asked, 21 + kHoverHalvings + 1);
}

}  // namespace
}  // namespace cell::layout
