// line_bound_test: the line's lower bound (rover_cell/bound/line_bound.h, run
// 291) on a small line computed by hand, one bay and two back to back, and on
// line F's two files (below their plans; pinned). A plain test as bound_test.

#include "rover_cell/bound/line_bound.h"

#include <cmath>
#include <cstdio>
#include <stdexcept>
#include <string>

namespace {

int failures = 0;

void Check(bool ok, const std::string& what) {
  if (!ok) {
    std::printf("FAILED: %s\n", what.c_str());
    ++failures;
  }
}

void Near(double got, double want, const std::string& what) {
  Check(std::fabs(got - want) < 1e-3,
        what + ": got " + std::to_string(got) + ", want " + std::to_string(want));
}

std::string V(double x) { return "{\"value\": " + std::to_string(x) + ", \"basis\": \"test\"}"; }
std::string L(const std::string& xs) { return "{\"value\": [" + xs + "], \"basis\": \"test\"}"; }

std::string Kind(double process) {
  return "{\"process_s\": " + V(process) + ", \"approach_m\": " + V(0) +
         ", \"retreat_m\": " + V(0) + "}";
}

std::string Arm(const std::string& name, const std::string& sets, const std::string& parts) {
  return "{\"name\": \"" + name + "\", \"sets\": \"" + sets + "\", \"parts\": " + L(parts) +
         ", \"leg_time_optimal\": " + V(0) + ", \"motion\": {\"tool_speed_m_s\": " + V(1) +
         ", \"to_full_speed_s\": " + V(0) + ", \"stock_bay_m\": " + V(0) + "}}";
}

// One module on two rails: stop 1 sets and bolts both rails, stop 2 sets the
// module; legs of 0 m, settle 0.5 s, no takes.
std::string Small(int bays) {
  return std::string("{\"name\": \"small\", \"form\": \"line\", \"bay\": {\"bays\": ") + V(bays) +
         ", \"modules\": " + V(1) + "}, \"time_model\": {\"settle_s\": " + V(0.5) +
         ", \"leg_speed\": " + V(1) + ", \"leg_accel\": " + V(1) + ", \"retreat_speed\": " + V(1) +
         ", \"retreat_accel\": " + V(1) + "}, \"exchange\": {\"tube_in_s\": " + V(1) +
         ", \"align_s\": " + V(2) + ", \"index_s\": " + V(3) + ", \"bay_out_s\": " + V(4) +
         "}, \"kinds\": {\"rail_take\": " + Kind(1) + ", \"rail_set\": " + Kind(1) +
         ", \"strap_bolt\": " + Kind(2) + ", \"module_take\": " + Kind(1) +
         ", \"module_set\": " + Kind(5) + "}, \"arms\": [" + Arm("r", "rail_set", "0, 1") + ", " +
         Arm("n", "strap_bolt", "0, 1") + ", " + Arm("m", "module_set", "0") +
         "], \"stops\": [{\"name\": \"1\", \"rails\": " + L("0, 1") + ", \"modules\": " + L("") +
         "}, {\"name\": \"2\", \"rails\": " + L("") + ", \"modules\": " + L("0") + "}]}";
}

// By hand. One bay: arrival 3; rail 0 3-4, its bolt 4.5-6.5 (the nutrunner
// free at 7); rail 1 4.5-5.5, its bolt 7-9; index 9-12; the module 12-17;
// bay_out 17-21. Two bays: bay 1's tube at 12 (bay 0 at its last stop),
// arrival 15; rail 0 15-16, bolt 16.5-18.5; rail 1 16.5-17.5, bolt 19-21;
// the index once bay 0 is out (21) 21-24; the module 24-29; out 33.
void TestSmallByHand() {
  const bound::LineResult one = bound::ComputeLine(bound::ParseLineParams(Small(1)));
  Near(one.span_s, 21.0, "one bay's span");
  Near(one.bound_s, 21.0, "one bay's bound");
  Near(one.stop_s.at(0), 6.0, "stop 1's dwell");
  const bound::LineResult two = bound::ComputeLine(bound::ParseLineParams(Small(2)));
  Near(two.span_s, 33.0, "two bays' span");
  Near(two.bound_s, 16.5, "two bays' bound");
  Near(two.interval_s, 12.0, "the interval");
  double sum = 0;
  for (const bound::LinePiece& p : two.chain) sum += p.s;
  Near(sum, two.span_s, "the chain adds up to the span");
}

// Line F (run 284's v47) at 9 and 8: below the committed plans' cycle_s, and
// the bound of run 291.
void TestLineF() {
  for (const char* n : {"rover_cell_line_f", "rover_cell_line_f_m8"}) {
    const std::string path = std::string("rover_cell/bound/") + n + ".json";
    const bound::LineParams p = bound::ReadLineParams(path);
    const bound::LineResult r = bound::ComputeLine(p);
    Check(r.bound_s < p.reference_cycle_s, std::string(n) + ": the bound is below the plan");
    Near(bound::BoundOfFile(path), r.bound_s, std::string(n) + ": BoundOfFile reads a line");
    Near(r.bound_s, 84.992, std::string(n) + ": bound_s");
  }
}

// Line H (run 293's v49, line G with its small arms timed by move_servo_inertia)
// at 9 and 8: below the committed plans' cycle_s.
void TestLineH() {
  for (const char* n : {"rover_cell_line_h", "rover_cell_line_h_m8"}) {
    const std::string path = std::string("rover_cell/bound/") + n + ".json";
    const bound::LineParams p = bound::ReadLineParams(path);
    const bound::LineResult r = bound::ComputeLine(p);
    Check(r.bound_s < p.reference_cycle_s, std::string(n) + ": the bound is below the plan");
    Near(bound::BoundOfFile(path), r.bound_s, std::string(n) + ": BoundOfFile reads a line");
    Near(r.bound_s, 84.999424, std::string(n) + ": bound_s");
  }
}

// Line J (task 304: rivet arms; each module's set carries one rivet's work, the
// hold, as the bound's module term) at 9 and 8, and line K (task 319: four rivet
// arms, the hold one tack rivet's work) and line L (task 331: a stop's two modules
// in one visit) and line M (task 368: KR 10 rivet arms) and N (task 385: M's KR 210 at 0.86) and O
// (task 387: N's pallets moved) and P (task 409: K's module station, M's rivet station) and Q (task
// 430: P under a canopy): below the committed plans' cycle_s.
void TestLineJ() {
  for (const char* n : {"rover_cell_line_j",
                        "rover_cell_line_j_m8",
                        "rover_cell_line_k",
                        "rover_cell_line_k_m8",
                        "rover_cell_line_l",
                        "rover_cell_line_l_m8",
                        "rover_cell_line_m",
                        "rover_cell_line_m_m8",
                        "rover_cell_line_n",
                        "rover_cell_line_n_m8",
                        "rover_cell_line_o",
                        "rover_cell_line_o_m8",
                        "rover_cell_line_p",
                        "rover_cell_line_p_m8",
                        "rover_cell_line_q",
                        "rover_cell_line_q_m8",
                        "rover_cell_line_q_saxm",
                        "rover_cell_line_q_saxm_m8",
                        "rover_cell_line_q_dock",
                        "rover_cell_line_q_dock_m8",
                        "rover_cell_line_q_shaded",
                        "rover_cell_line_q_shaded_m8",
                        "rover_cell_line_q_shaded_dock_seat_rails_hover",
                        "rover_cell_line_q_shaded_dock_seat_rails_hover_m8",
                        "rover_cell_line_q_shaded_dock_seat_rails_hover_held",
                        "rover_cell_line_q_shaded_dock_seat_rails_hover_held_m8",
                        "rover_cell_line_q_strap",
                        "rover_cell_line_q_strap_m8"}) {
    const std::string path = std::string("rover_cell/bound/") + n + ".json";
    const bound::LineParams p = bound::ReadLineParams(path);
    const bound::LineResult r = bound::ComputeLine(p);
    Check(r.bound_s < p.reference_cycle_s, std::string(n) + ": the bound is below the plan");
    Near(bound::BoundOfFile(path), r.bound_s, std::string(n) + ": BoundOfFile reads a line");
  }
}

void TestRefusals() {
  std::string s = Small(1);
  s.replace(s.find("[0, 1]"), 6, "[0, 0]");  // Arm r's rails: rail 0 twice, rail 1 never.
  bool threw = false;
  try {
    bound::ParseLineParams(s);
  } catch (const std::runtime_error&) {
    threw = true;
  }
  Check(threw, "a rail set twice is refused");
}

}  // namespace

int main() {
  TestSmallByHand();
  TestLineF();
  TestLineH();
  TestLineJ();
  TestRefusals();
  if (failures == 0) std::printf("line_bound_test: ok\n");
  return failures == 0 ? 0 : 1;
}
