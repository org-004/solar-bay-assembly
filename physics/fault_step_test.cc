// The fault count's row of a fastener waiting at its work point while its
// part comes down (task 476, physics/fault_step.h): a seat_clearance fault
// below C16's working clearance, its margin, and the step's clearance not
// counted again for the same pair.

#include "physics/fault_step.h"

#include <string>
#include <vector>

#include <gtest/gtest.h>

#include "physics/fault_table.h"

namespace cell::layout {
namespace {

FaultTables Tables() {
  std::string error;
  const std::optional<FaultTables> t = ReadFaultTables("rover_cell/faults", &error);
  EXPECT_TRUE(t.has_value()) << error;
  return t.value_or(FaultTables{});
}

std::vector<std::string> Kinds(const std::vector<Fault>& faults) {
  std::vector<std::string> out;
  for (const Fault& f : faults) out.push_back(f.kind);
  return out;
}

// Line K's margins: clearance 50 mm, a working zone's 15 mm (relief 35 mm).
std::vector<Fault> Step(double clearance_m, std::optional<double> seat_m, FaultMargins* margins) {
  static const FaultTables tables = Tables();
  std::vector<Fault> out;
  StepFaults(tables, 0, "rover_cell_line_k_seat", 40, "set module 2", "module_arm_a", clearance_m, 0.050, 0.5,
             {}, &out, margins, seat_m, 0.015);
  return out;
}

TEST(SeatFault, TheTableHasTheKind) {
  const FaultTables t = Tables();
  ASSERT_NE(t.Kind("seat_clearance"), nullptr);
  EXPECT_EQ(t.Kind("seat_clearance")->outcome, "recovered");
}

TEST(SeatFault, AToolInsideFifteenMillimetresOfTheDescendingModuleIsAFault) {
  FaultMargins margins;
  // The seat pair is the step's least clearance too: 12 mm + 35 mm relief.
  const std::vector<Fault> out = Step(0.047, 0.012, &margins);
  EXPECT_EQ(Kinds(out), std::vector<std::string>{"seat_clearance"});
  ASSERT_EQ(out.size(), 1u);
  EXPECT_NEAR(out[0].value, 12.0, 1e-9);
  EXPECT_NEAR(out[0].limit, 15.0, 1e-9);
  ASSERT_EQ(margins.count("seat tool"), 1u);
  EXPECT_NEAR(margins.at("seat tool").room, -3.0, 1e-9);
}

TEST(SeatFault, AnotherPairUnderC16IsCountedBeside) {
  const std::vector<Fault> out = Step(0.040, 0.012, nullptr);
  EXPECT_EQ(Kinds(out), (std::vector<std::string>{"seat_clearance", "clearance_c16"}));
}

TEST(SeatFault, ClearOfTheZoneNoFaultButItsMargin) {
  FaultMargins margins;
  EXPECT_TRUE(Step(0.0530, 0.0189, &margins).empty());
  EXPECT_NEAR(margins.at("seat tool").room, 3.9, 1e-9);
  // The nose into the part (near by design): a collision, once.
  EXPECT_EQ(Kinds(Step(-0.001, -0.001, nullptr)), std::vector<std::string>{"collision"});
}

TEST(SeatFault, WithoutASeatAsBefore) {
  FaultMargins margins;
  EXPECT_EQ(Kinds(Step(0.045, std::nullopt, &margins)), std::vector<std::string>{"clearance_c16"});
  EXPECT_EQ(margins.count("seat tool"), 0u);
}

}  // namespace
}  // namespace cell::layout
