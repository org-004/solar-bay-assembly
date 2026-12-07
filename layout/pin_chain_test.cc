// The module's pin chain (layout/pin_chain.h, layout/layout_pin_chain.h, task
// 277): the rule, the layout's opt-in field order.pin_chain and the needs the
// planner, the verifier and the critical path read from it. The verifier's
// refusal of a V1 order without the field is in plan_replay_committed_test.cc.

#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <optional>
#include <sstream>
#include <string>
#include <utility>
#include <vector>

#include <gtest/gtest.h>

#include "bay/bay_hardware.h"
#include "layout/layout.h"
#include "layout/layout_check.h"
#include "layout/layout_pin_chain.h"
#include "layout/pin_chain.h"

namespace cell::layout {
namespace {

using Needs = std::vector<std::pair<std::string, int>>;

TEST(PinChain, V1LocatesH3AndH1AfterH2AndSwagesAfterBoth) {
  // Module 2: holes 8..11; the locate order is h0, h2, h3, h1.
  EXPECT_EQ(V1Needs("locate", 8, bay::kLocateOrder), Needs{});
  EXPECT_EQ(V1Needs("pin", 8, bay::kLocateOrder), (Needs{{"locate", 8}}));
  EXPECT_EQ(V1Needs("locate", 10, bay::kLocateOrder), (Needs{{"pin", 8}}));
  EXPECT_EQ(V1Needs("locate", 11, bay::kLocateOrder), (Needs{{"pin", 10}}));
  EXPECT_EQ(V1Needs("locate", 9, bay::kLocateOrder), (Needs{{"pin", 10}}));
  for (int h = 8; h < 12; ++h) {
    EXPECT_EQ(V1Needs("swage", h, bay::kLocateOrder), (Needs{{"pin", 11}, {"pin", 9}}));
  }
  EXPECT_EQ(V1LocateAfter(3, 4), std::vector<int>{1});
  EXPECT_EQ(V1SwageAfter(4), (std::vector<int>{2, 3}));
}

// One module's hole steps in the checker's order, numbered from 10.
std::vector<BayStep> Steps(int m) {
  std::vector<BayStep> s;
  auto add = [&](const std::string& kind, int h) {
    BayStep b;
    b.number = 10 + static_cast<int>(s.size());
    b.kind = kind;
    b.index = 4 * m + h;
    s.push_back(b);
  };
  for (int h : bay::kLocateOrder) {
    add("locate", h);
    add("pin", h);
  }
  for (int h : bay::kSwageOrder) add("swage", h);
  return s;
}

TEST(PinChain, HoleStepNeedsSerialAndV1) {
  Layout l;
  l.swage_after_pins = true;
  const std::vector<BayStep> s = Steps(1);  // locate 1/0 is step 10, pin 1/1 step 17.
  // Serial: locate 1/1 (step 16) waits for pin 1/3 (15); a swage for the last pin (17).
  EXPECT_EQ(HoleStepNeeds(l, s, 6), std::vector<int>{15});
  EXPECT_EQ(HoleStepNeeds(l, s, 10), std::vector<int>{17});
  EXPECT_FALSE(PinChainV1(l));
  l.order.pin_chain = kPinChainV1;
  ASSERT_TRUE(PinChainV1(l));
  EXPECT_EQ(HoleStepNeeds(l, s, 6), std::vector<int>{13});         // pin 1/2.
  EXPECT_EQ(HoleStepNeeds(l, s, 4), std::vector<int>{13});         // locate 1/3: pin 1/2.
  EXPECT_EQ(HoleStepNeeds(l, s, 10), (std::vector<int>{15, 17}));  // pins 1/3 and 1/1.
  EXPECT_EQ(HoleStepNeeds(l, s, 0), std::vector<int>{});
  // Wherever the steps stand in the list (borrowed_last moves another arm's to the end).
  std::vector<BayStep> moved = s;
  std::swap(moved[4], moved[11]);
  EXPECT_EQ(HoleStepNeeds(l, moved, 6), std::vector<int>{13});
  EXPECT_EQ(HoleStepNeeds(l, moved, 4), (std::vector<int>{15, 17}));
}

std::string Read(const std::string& path) {
  std::ifstream in(path, std::ios::binary);
  std::stringstream s;
  s << in.rdbuf();
  return s.str();
}

// v44's layout with each (from, to) replaced, loaded.
std::optional<Layout> Edited(const std::vector<std::pair<std::string, std::string>>& edits,
                             std::string* error) {
  const char* dir = std::getenv("LAYOUT_DIR");
  std::string text = Read(std::string(dir != nullptr ? dir : "rover_cell/layouts") +
                          "/rover_cell_v15_legs.json");
  for (const auto& [from, to] : edits) {
    const size_t at = text.find(from);
    if (at == std::string::npos) {
      *error = "no " + from;
      return std::nullopt;
    }
    text.replace(at, from.size(), to);
  }
  const char* tmp = std::getenv("TEST_TMPDIR");
  const std::string path = std::string(tmp != nullptr ? tmp : "/tmp") + "/rover_cell_v15_legs.json";
  std::ofstream(path) << text;
  return LoadLayout(path, error);
}

TEST(PinChain, TheFieldIsOptInAndChecked) {
  const std::string tools = "\"pin_tools\"";
  auto chain = [&](const std::string& v) { return "\"pin_chain\": \"" + v + "\", " + tools; };
  std::string error;
  std::optional<Layout> l = Edited({}, &error);
  ASSERT_TRUE(l.has_value()) << error;
  EXPECT_EQ(l->order.pin_chain, kPinChainSerial);
  l = Edited({{tools, chain("h0_h2_then_h3_h1")}}, &error);
  ASSERT_TRUE(l.has_value()) << error;
  EXPECT_TRUE(PinChainV1(*l));
  l = Edited({{tools, chain("serial")}}, &error);
  ASSERT_TRUE(l.has_value()) << error;
  EXPECT_FALSE(PinChainV1(*l));
  l = Edited({{tools, chain("h3_h1_first")}}, &error);
  EXPECT_FALSE(l.has_value());
  std::printf("refused: %s\n", error.c_str());
  EXPECT_NE(error.find("pin_chain"), std::string::npos);
  // V1 without swage_after_pins is refused.
  l = Edited({{tools, chain("h0_h2_then_h3_h1")},
              {"\"swage_after_pins\": true", "\"swage_after_pins\": false"}},
             &error);
  EXPECT_FALSE(l.has_value());
  EXPECT_NE(error.find("without swage_after_pins"), std::string::npos) << error;
}

}  // namespace
}  // namespace cell::layout
