// The mix of 8 and 9 module bays on a scorecard (layout/scorecard.h, Mix;
// task 197 R2): from the committed card of the chosen layout of 9 modules and
// its twin's plan and bound files, without the checker.

#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <iterator>
#include <optional>
#include <string>

#include <gtest/gtest.h>

#include "layout/layout.h"
#include "layout/scorecard.h"

namespace cell::layout {
namespace {

std::string Dir(const char* variable, const char* fallback) {
  const char* dir = std::getenv(variable);
  return dir != nullptr && dir[0] != '\0' ? dir : fallback;
}

std::optional<Scorecard> Committed(const std::string& name) {
  std::ifstream file(Dir("SCORES_DIR", "rover_cell/scores") + "/" + name + ".json",
                     std::ios::binary);
  const std::string text((std::istreambuf_iterator<char>(file)), std::istreambuf_iterator<char>());
  std::string error;
  std::optional<Scorecard> card = ScorecardFromJson(text, &error);
  EXPECT_TRUE(card.has_value()) << name << ": " << error;
  return card;
}

double Value(const Mix& mix, const std::string& name) {
  for (const Measure& m : mix.measures) {
    if (m.name == name && m.value) return *m.value;
  }
  ADD_FAILURE() << "no value of " << name;
  return 0.0;
}

TEST(Mix, TheChosenLayoutAndItsTwin) {
  std::string error;
  const std::optional<std::string> chosen = ReferenceLayout(VersionsPath(), &error);
  ASSERT_TRUE(chosen.has_value()) << error;
  const std::optional<Scorecard> card = Committed(*chosen);
  const std::optional<Scorecard> twin = Committed(*chosen + "_m8");
  ASSERT_TRUE(card && twin);
  const std::optional<Mix> mix = ComputeMix(*card, 9, &error);
  ASSERT_TRUE(mix.has_value()) << error;
  EXPECT_TRUE(error.empty()) << error;
  // The committed card holds a mix. Task 509: a branch that edits a bound file, the twin's plan or
  // the mix's code does not compute the card again (the Scores workflow does on main when run by
  // hand), so a card whose mix is not the one computed now is named, not failed; the figures below
  // are the mix computed now.
  ASSERT_TRUE(card->mix.has_value()) << "rover_cell/scores/" << *chosen << ".json has no mix";
  if (ScorecardToJson(*card) != [&] {
        Scorecard c = *card;
        c.mix = mix;
        return ScorecardToJson(c);
      }()) {
    std::printf(
        "rover_cell/scores/%s.json: its mix predates a file it is computed from; the Scores workflow "
        "computes it again when run\n",
        chosen->c_str());
  }
  // Five measures, and three of the changeover when a mixed run is committed (run 206).
  ASSERT_EQ(mix->measures.size(), mix->plan_mix_sha256.empty() ? 5u : 8u);
  EXPECT_EQ(mix->measures[0].name, "s_per_module");
  EXPECT_EQ(mix->measures[0].rank, "P0");
  const double c9 = *FindMeasure(*card, "cycle_s")->value,
               c8 = *FindMeasure(*twin, "cycle_s")->value;
  EXPECT_NEAR(mix->cycle_s_m9, c9, 1e-6);
  EXPECT_NEAR(mix->cycle_s_m8, c8, 1e-6);
  EXPECT_NEAR(Value(*mix, "s_per_module"), (c8 + c9) / 17.0, 1e-5);
  EXPECT_NEAR(Value(*mix, "s_per_module"), (8 * c8 / 8 + 9 * c9 / 9) / 17.0, 1e-5);
  EXPECT_NEAR(Value(*mix, "s_per_module_m9"), c9 / 9.0, 1e-5);
  EXPECT_NEAR(Value(*mix, "s_per_module_m8"), c8 / 8.0, 1e-5);
  EXPECT_EQ(Value(*mix, "s_per_module_worse"),
            std::max(Value(*mix, "s_per_module_m8"), Value(*mix, "s_per_module_m9")));
  ASSERT_TRUE(mix->bound_s_m8 && mix->bound_s_m9);
  EXPECT_NEAR(Value(*mix, "s_per_module_bound"), (*mix->bound_s_m8 + *mix->bound_s_m9) / 17.0,
              1e-5);
  EXPECT_LT(*mix->bound_s_m8, c8);
  EXPECT_LT(*mix->bound_s_m9, c9);
  EXPECT_LT(Value(*mix, "s_per_module_bound"), Value(*mix, "s_per_module"));
  if (!mix->plan_mix_sha256.empty()) {
    // The changeover from the committed mixed run: each direction's seconds, and its first
    // six bays over 51 modules near the two-plan figure (it overlaps one fill and one drain).
    EXPECT_EQ(mix->measures[5].name, "changeover_s_9to8");
    EXPECT_EQ(mix->measures[6].name, "changeover_s_8to9");
    EXPECT_LT(std::abs(Value(*mix, "changeover_s_9to8")), c8 / 4);
    EXPECT_LT(std::abs(Value(*mix, "changeover_s_8to9")), c9 / 4);
    EXPECT_NEAR(Value(*mix, "s_per_module_six"), Value(*mix, "s_per_module"), 1.0);
  }
}

TEST(Mix, NoneWithoutATwinOrForABayOfEight) {
  std::string error;
  const std::optional<Scorecard> v7 = Committed("rover_cell_v7");  // No rover_cell_v7_m8.
  ASSERT_TRUE(v7.has_value());
  EXPECT_FALSE(ComputeMix(*v7, 9, &error).has_value());
  EXPECT_TRUE(error.empty()) << error;
  EXPECT_FALSE(v7->mix.has_value());
  const std::optional<Scorecard> m8 = Committed("rover_cell_v8_m8");
  ASSERT_TRUE(m8.has_value());
  EXPECT_FALSE(ComputeMix(*m8, 8, &error).has_value());
  EXPECT_TRUE(error.empty()) << error;
  // A card of 9 modules whose twin is not of 8 is an error.
  Scorecard odd = *m8;
  odd.layout = "rover_cell_v8";
  EXPECT_TRUE(ComputeMix(odd, 9, &error).has_value());
  odd.layout = "rover_cell_v4_m8";  // Its "twin" rover_cell_v4_m8_m8 does not exist.
  EXPECT_FALSE(ComputeMix(odd, 9, &error).has_value());
  EXPECT_TRUE(error.empty()) << error;
}

}  // namespace
}  // namespace cell::layout
