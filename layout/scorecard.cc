// The scorecard of a layout (layout/scorecard.h): the counting rules, the
// operations of a plan, the gates and the text (the committed file and
// its reading are layout/scorecard_file.cc).
//
// Every figure that the checker or the planner computes is taken from
// CheckLayout, VerifyPlan and TransportMassParts; nothing here computes one
// a second time. Each double is rounded where it is made (Round, Sig6), so
// ScorecardToJson gives the same text on every run.
#include "layout/scorecard.h"

#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <iterator>
#include <optional>
#include <map>
#include <set>
#include <string>
#include <utility>
#include <vector>

#include <nlohmann/json.hpp>

#include "bay/flat_rack.h"
#include "layout/cell_mass.h"
#include "layout/layout.h"
#include "layout/layout_bays.h"
#include "layout/layout_check.h"
#include "layout/layout_model.h"
#include "layout/layout_plan.h"
#include "layout/layout_plan_stages.h"
#include "layout/layout_rows.h"
#include "physics/physics_record.h"

namespace cell::layout {

namespace {

using OJson = nlohmann::ordered_json;

double Round(double v, int decimals) {
  const double scale = std::pow(10.0, decimals);
  const double r = std::round(v * scale) / scale;
  return r == 0.0 ? 0.0 : r;
}

// Six significant digits.
double Sig6(double v) {
  char buffer[64];
  std::snprintf(buffer, sizeof(buffer), "%.5e", v);
  return std::strtod(buffer, nullptr);
}

std::string ReadFile(const std::string& path) {
  std::ifstream file(path, std::ios::binary);
  return std::string((std::istreambuf_iterator<char>(file)),
                     std::istreambuf_iterator<char>());
}

// A number as text: integers without decimals, others as the shortest text
// that reads back the same.
std::string Num(double v) {
  if (std::floor(v) == v && std::fabs(v) < 1e15) {
    char buffer[64];
    std::snprintf(buffer, sizeof(buffer), "%.0f", v);
    return buffer;
  }
  return OJson(v).dump();
}

// Rows of text, each column padded to its widest cell except the last.
std::string Aligned(const std::vector<std::vector<std::string>>& rows) {
  std::vector<size_t> width;
  for (const auto& row : rows) {
    for (size_t i = 0; i < row.size(); ++i) {
      if (width.size() <= i) width.resize(i + 1, 0);
      width[i] = std::max(width[i], row[i].size());
    }
  }
  std::string out;
  for (const auto& row : rows) {
    std::string line;
    for (size_t i = 0; i < row.size(); ++i) {
      std::string cell = row[i];
      if (i + 1 < row.size()) cell.resize(width[i], ' ');
      if (i > 0) line += "  ";
      line += cell;
    }
    out += line + "\n";
  }
  return out;
}

// The first word of a step's text, or its whole text for the steps of
// several words.
std::string StepHead(const std::string& what) {
  for (const char* whole : {"tube in", "tool change", "back to wait", "bay out"}) {
    if (what == whole) return what;
  }
  return what.substr(0, what.find(' '));
}

Count MakeCount(const std::string& kind, int count) {
  Count c;
  c.kind = kind;
  c.count = count;
  return c;
}

bool HasStand(const Tool& tool) {
  return tool.wait_size[0] != 0.0 || tool.wait_size[1] != 0.0 ||
         tool.wait_size[2] != 0.0;
}

bool IsLeftOut(const MassPart& part) { return part.component == "stocks inside"; }

const char* const kLeftOutWhy =
    "infed parts: pin magazines with their pins, which the owner's "
    "definition leaves out";

int RowsFailed(const CheckReport& report) {
  int failed = 0;
  for (const CheckRow& row : report.rows) failed += row.pass ? 0 : 1;
  return failed;
}

Measure MakeMeasure(const std::string& name, const std::string& rank,
                    std::optional<double> value, const std::string& unit,
                    const std::string& better, const std::string& known,
                    const std::string& basis) {
  Measure m;
  m.name = name;
  m.rank = rank;
  m.value = value;
  m.unit = unit;
  m.better = better;
  m.known = known;
  m.basis = basis;
  return m;
}

int Total(const std::vector<Count>& counts) {
  int sum = 0;
  for (const Count& c : counts) sum += c.count;
  return sum;
}

std::string Percent(double part, double whole) {
  char buffer[32];
  std::snprintf(buffer, sizeof(buffer), "%.0f%%",
                whole > 0.0 ? 100.0 * part / whole : 0.0);
  return buffer;
}

}  // namespace

const Measure* FindMeasure(const Scorecard& card, const std::string& name) {
  for (const Measure& m : card.measures) {
    if (m.name == name) return &m;
  }
  return nullptr;
}

std::optional<std::vector<Rate>> LoadRates(const std::string& path,
                                           std::string* error) {
  const std::string text = ReadFile(path);
  if (text.empty()) {
    *error = "cannot read " + path;
    return std::nullopt;
  }
  try {
    const nlohmann::json j = nlohmann::json::parse(text);
    std::vector<Rate> rates;
    std::set<std::string> seen;
    for (const nlohmann::json& k : j.at("kinds")) {
      Rate r;
      r.kind = k.at("kind").get<std::string>();
      r.what = k.at("what").get<std::string>();
      r.rate = k.at("rate").get<double>();
      r.basis = k.at("basis").get<std::string>();
      r.source = k.at("source").get<std::string>();
      r.reasoning = k.at("reasoning").get<std::string>();
      if (!(r.rate >= 0.0 && r.rate <= 1.0)) {
        *error = path + ": the rate of " + r.kind + " is outside [0, 1]";
        return std::nullopt;
      }
      if (r.basis != "source" && r.basis != "ours") {
        *error = path + ": the basis of " + r.kind +
                 " is neither source nor ours";
        return std::nullopt;
      }
      if (r.basis == "source" && r.source.empty()) {
        *error = path + ": " + r.kind + " has basis source and no source";
        return std::nullopt;
      }
      if (!seen.insert(r.kind).second) {
        *error = path + ": the kind " + r.kind + " is there twice";
        return std::nullopt;
      }
      rates.push_back(r);
    }
    return rates;
  } catch (const nlohmann::json::exception& e) {
    *error = path + ": " + e.what();
    return std::nullopt;
  }
}

std::vector<std::string> OperationKinds(const StepTime& step) {
  const std::string head = StepHead(step.what);
  if (head == "tube in") return {"tube_in"};
  if (head == "clamp") return {"clamp"};
  if (head == "release") return {"unclamp"};
  if (head == "bay out") return {"bay_out"};
  if (head == "back to wait") return {"arm_move"};
  if (head == "tool change") return {"tool_change", "arm_move"};
  if (head == "take") return {"grip", "arm_move"};
  if (head == "set") return {"set_down", "arm_move"};
  if (head == "bolt") return {"bolt_run", "arm_move"};
  if (head == "locate") return {"locate", "arm_move"};
  if (head == "pin") return {"pin_set", "arm_move"};
  if (head == "swage") return {"swage", "arm_move"};
  if (head == "rivet") return {"swage", "arm_move"};  // A blind rivet pulled from below (run 304).
  // A staged layout's transfer: the holder lets the tube go, the infeed and
  // outfeed units move it by whole pitches and seat it, and the holder grips
  // it again.
  if (step.what.rfind("move the tube to stage ", 0) == 0) {
    return {"unclamp", "tube_in", "clamp"};
  }
  return {};
}

std::optional<std::vector<OperationCount>> CountOperations(
    const Plan& plan, const std::vector<Rate>& rates, std::string* error) {
  std::vector<OperationCount> out;
  for (const Rate& r : rates) {
    OperationCount o;
    o.kind = r.kind;
    o.rate = Sig6(r.rate);
    o.basis = r.basis;
    out.push_back(o);
  }
  for (const StepTime& step : plan.steps) {
    if (step.bay != 0) continue;  // One bay's operations.
    const std::vector<std::string> kinds = OperationKinds(step);
    const std::string where =
        "step " + std::to_string(step.number) + " \"" + step.what + "\"";
    if (kinds.empty()) {
      *error = where + " maps to no kind of operation";
      return std::nullopt;
    }
    for (const std::string& kind : kinds) {
      OperationCount* found = nullptr;
      for (OperationCount& o : out) {
        if (o.kind == kind) found = &o;
      }
      if (found == nullptr) {
        *error = where + " maps to " + kind + ", which rates.json does not hold";
        return std::nullopt;
      }
      ++found->count;
    }
  }
  for (OperationCount& o : out) o.expected = Sig6(o.count * o.rate);
  return out;
}

std::vector<Count> PartCount(const Layout& layout) {
  int arms = 0, tracks = 0, tools = 0, stands = 0, magazines = 0;
  for (const ArmUse& a : layout.arms) {
    ++arms;
    tracks += a.track ? 1 : 0;
    for (const Tool& t : a.tools) {
      ++tools;
      stands += HasStand(t) ? 1 : 0;
    }
  }
  for (const Stock& s : layout.stocks) {
    if (!s.outside && s.part == "pin magazine") magazines += s.holds;
  }
  const int grips = static_cast<int>(layout.holder.grips.size());
  std::vector<Count> out = {MakeCount("arm", arms),
          MakeCount("track", tracks),
          MakeCount("tool", tools),
          MakeCount("tool_stand", stands),
          MakeCount("holder_stand", grips),
          MakeCount("holder_grip", grips),
          MakeCount("holder_end_unit", 1),
          MakeCount("item", static_cast<int>(layout.items.size())),
          MakeCount("pin_magazine", magazines)};
  return out;
}

std::vector<Count> DrivenAxes(const Layout& layout) {
  int joints = 0, tracks = 0, tools = 0;
  for (const ArmUse& a : layout.arms) {
    joints += 6;
    tracks += a.track ? 1 : 0;
    tools += static_cast<int>(a.tools.size());
  }
  return {MakeCount("arm_joint", joints), MakeCount("track", tracks),
          MakeCount("tool", tools),
          MakeCount("holder_grip", static_cast<int>(layout.holder.grips.size())),
          MakeCount("holder_angle_pin", 1)};
}

std::vector<MassPart> MassInTransit(const Layout& layout) {
  std::vector<MassPart> parts;
  for (MassPart p : TransportMassParts(layout)) {
    if (IsLeftOut(p)) continue;
    p.mass_kg = Round(p.mass_kg, 1);
    parts.push_back(p);
  }
  return parts;
}

std::vector<MassLeftOut> MassLeftOutOfTransit(const Layout& layout) {
  std::vector<MassLeftOut> parts;
  for (MassPart p : TransportMassParts(layout)) {
    if (!IsLeftOut(p)) continue;
    p.mass_kg = Round(p.mass_kg, 1);
    MassLeftOut left;
    left.part = p;
    left.why = kLeftOutWhy;
    parts.push_back(left);
  }
  return parts;
}

namespace {

// physics_share: 0 without a record or with one that does not agree with the
// committed plan, else the planned seconds that count over one_bay_s.
Measure PhysicsShare(const std::string& name, const Plan& plan, double one_bay_s,
                     const std::string& plan_sha256,
                     const PhysicsRecord* physics) {
  if (physics == nullptr) {
    return MakeMeasure("physics_share", "P0", 0.0, "1", "higher", "counted",
                       "no committed, repeatable run in physics of this "
                       "layout's arms and parts");
  }
  const std::string file = "physics/" + name + ".json";
  const std::vector<std::string> faults =
      CheckPhysicsRecord(*physics, plan, plan_sha256);
  if (physics->plan_sha256 != plan_sha256 || !faults.empty()) {
    return MakeMeasure(
        "physics_share", "P0", 0.0, "1", "higher", "counted",
        file + " does not agree with the committed plan: " +
            (faults.empty() ? "plan_sha256 differs" : faults.front()));
  }
  std::string steps;
  for (const int n : CountedSteps(*physics)) {
    steps += (steps.empty() ? "" : ", ") + std::to_string(n);
  }
  if (!physics->arm_steps.empty()) {
    // Every arm's steps (run 204): how many count of each arm's, not their
    // numbers (the record lists them).
    std::map<std::string, std::pair<int, int>> by_arm;  // counted, run
    const std::vector<int> counted = CountedSteps(*physics);
    const std::set<int> in(counted.begin(), counted.end());
    auto add = [&](const PhysicsStep& s) {
      std::pair<int, int>& c = by_arm[s.arm];
      c.first += in.count(s.number) ? 1 : 0;
      ++c.second;
    };
    for (const PhysicsTake& take : physics->takes) {
      for (const PhysicsStep& s : take.steps) add(s);
    }
    for (const PhysicsRailSet& set : physics->rails) add(set.step);
    for (const PhysicsStep& s : physics->arm_steps) add(s);
    steps.clear();
    for (const auto& [arm, c] : by_arm) {
      steps += (steps.empty() ? "" : ", ") + arm + " " + std::to_string(c.first) + " of " +
               std::to_string(c.second);
    }
    steps = std::to_string(counted.size()) + " (" + steps + ")";
  }
  // One take: the basis as it was before records held several.
  std::string modules;
  const std::vector<int> counted = CountedModules(*physics);
  if (physics->takes.size() == 1) {
    modules = "module " + std::to_string(physics->takes.front().module);
  } else {
    modules = counted.size() == 1 ? "module " : "modules ";
    for (size_t i = 0; i < counted.size(); ++i) {
      modules += (i == 0 ? "" : ", ") + std::to_string(counted[i]);
    }
    if (counted.empty()) modules = "no module";
    modules += " (" + std::to_string(counted.size()) + " of the record's " +
               std::to_string(physics->takes.size()) + " takes of one bay)";
  }
  if (!physics->rails.empty()) modules += " and " + RailsText(*physics);
  char seconds[64];
  std::snprintf(seconds, sizeof(seconds), "%.6f s of one bay's %.6f s counted",
                CountedSeconds(*physics), one_bay_s);
  return MakeMeasure(
      "physics_share", "P0",
      Round(CountedSeconds(*physics) / one_bay_s, 6), "1", "higher",
      "measured",
      file + ": " + (steps.empty() ? "no step" : "steps " + steps) +
          " of " + modules + " carried out in physics, " + seconds);
}

}  // namespace

std::optional<Scorecard> ComputeScorecard(
    const Layout& layout, const Plan& plan, const std::vector<Rate>& rates,
    const ModelPaths& paths, const std::string& layout_sha256,
    const std::string& plan_sha256, const std::string& rates_sha256,
    const PhysicsRecord* physics, std::string* error) {
  return ComputeScorecardWithReport(layout, plan, rates, paths, layout_sha256, plan_sha256,
                                    rates_sha256, physics, CheckLayout(layout, paths), error);
}

std::optional<Scorecard> ComputeScorecardWithReport(
    const Layout& layout, const Plan& plan, const std::vector<Rate>& rates,
    const ModelPaths& paths, const std::string& layout_sha256,
    const std::string& plan_sha256, const std::string& rates_sha256,
    const PhysicsRecord* physics, const CheckReport& report, std::string* error) {
  Scorecard card;
  card.layout = layout.name;
  card.layout_sha256 = layout_sha256;
  card.plan_sha256 = plan_sha256;
  card.rates_sha256 = rates_sha256;
  const std::optional<std::vector<OperationCount>> ops =
      CountOperations(plan, rates, error);
  if (!ops) return std::nullopt;
  card.operations = *ops;
  card.process = ComputeProcessSeconds(layout, plan, 0, error);
  if (!card.process) return std::nullopt;
  if (!report.error.empty()) {
    *error = "the model cannot be built: " + report.error;
    return std::nullopt;
  }
  // VerifyPlan with the report given: a plan of another version of the
  // layout is refused before the report is looked at.
  const VerifyReport verify = VerifyPlanWithReport(layout, paths, plan, layout_sha256, report, {});
  card.part_count = PartCount(layout);
  card.driven_axes = DrivenAxes(layout);
  card.mass_in_transit = MassInTransit(layout);
  card.mass_left_out = MassLeftOutOfTransit(layout);

  double failures = 0.0, on_ours = 0.0;
  for (const OperationCount& o : card.operations) {
    failures += o.expected;
    if (o.basis == "ours") on_ours += o.expected;
  }
  double mass = 0.0;
  for (const MassPart& p : card.mass_in_transit) mass += p.mass_kg;
  mass = Round(mass, 1);
  const int arms = static_cast<int>(layout.arms.size());

  const CycleFigures cycle = CycleFiguresOf(plan);
  const double one_bay = cycle.bays > 0 ? cycle.one_bay_s : plan.bay_planned_s;
  const int bays = std::max(1, cycle.bays);
  char how[256];
  std::snprintf(how, sizeof(how),
                "the committed plan's %d bays back to back: (end of bay %d's bay_out - "
                "start of bay 0's tube_in) / %d; kinematic, on assumed speeds and "
                "process times",
                bays, bays - 1, bays);
  card.measures = {
      MakeMeasure("cycle_s", "P0", Round(cycle.bays > 0 ? cycle.cycle_s : one_bay, 6), "s",
                  "lower", "planned",
                  bays > 1 ? std::string(how)
                           : "the committed plan's one bay, from tube in to bay out: "
                             "kinematic, on assumed speeds and process times"),
      MakeMeasure("failures_per_bay", "P0", Sig6(failures), "1", "lower",
                  "modelled",
                  "count of operations by kind x rates of scores/rates.json; " +
                      Percent(on_ours, failures) +
                      " of it on rates of basis ours"),
      PhysicsShare(layout.name, plan, one_bay, plan_sha256, physics),
      MakeMeasure("part_count", "P1", Total(card.part_count), "1", "lower",
                  "counted", "pieces of equipment by the rule of "
                             "layout/scorecard.md"),
      MakeMeasure("arms", "P1", arms, "1", "lower", "counted",
                  "arms of the layout"),
      MakeMeasure("driven_axes", "P1", Total(card.driven_axes), "1", "lower",
                  "counted",
                  "arm joints, tracks, driven tools and grips by the rule of "
                  "layout/scorecard.md"),
      MakeMeasure("placement_mm", "P1", std::nullopt, "mm", "lower", "none",
                  "nothing is held or sensed in this cell; the stand-in "
                  "cell's figure is another cell's"),
      MakeMeasure("mass_in_transit_kg", "beside", mass, "kg", "gate", "counted",
                  "the transport row's parts less infed parts (owner's "
                  "definition)"),
      MakeMeasure("input_tolerance", "P2", std::nullopt, "mm", "higher", "none",
                  "nothing is sensed in this cell, so no error of the infed "
                  "parts is measured or corrected"),
      MakeMeasure("plan_s", "P2", std::nullopt, "s", "lower", "none",
                  "the committed plan does not hold the time plan_layout "
                  "took"),
  };

  card.figures = {
      {"one_bay_s", Round(one_bay, 6), "s", "planned",
       "bay 0 of the committed plan alone, from the start of its tube_in to the end of "
       "its bay_out"},
      bays > 1 ? Figure{"interval_s", Round(cycle.interval_s, 6), "s", "planned",
                        "from the end of bay " + std::to_string(bays - 2) +
                            "'s bay_out to the end of bay " + std::to_string(bays - 1) + "'s"}
               : Figure{"interval_s", std::nullopt, "s", "none",
                        "the committed plan holds one bay"},
  };

  Gate rows;
  rows.name = "check_rows_failed";
  rows.figure = RowsFailed(report);
  rows.limit = 0.0;
  rows.unit = "rows";
  rows.holds = "<=";
  rows.pass = rows.figure <= rows.limit;
  rows.basis = "rows of check_layout that do not pass, of " +
               std::to_string(report.rows.size());
  Gate clearance;
  clearance.name = "least_clearance_m";
  clearance.limit = layout.margins.clearance_m;
  clearance.unit = "m";
  clearance.holds = ">=";
  if (verify.ok) {
    // Held against the limit unrounded; rounded only for the output.
    clearance.pass = verify.least_clearance_m >= clearance.limit;
    clearance.figure = Round(verify.least_clearance_m, 4);
    clearance.basis =
        "least distance over the plan's schedule, from VerifyPlan";
  } else {
    clearance.pass = false;
    clearance.basis = "the plan does not verify: " +
                      (verify.faults.empty() ? std::string("no reason given")
                                             : verify.faults.front());
  }
  // C16 (layout/layout_parts.h, Margins): with work_clearance_m the gate
  // above is the pairs outside working zones, and a second gate holds the
  // pairs inside them; each names its pair, step and instant. Without the
  // field the card is as it was.
  const bool zones = ZoneRelief(layout.margins) > 0.0;
  auto where = [](const std::vector<Closest>& least) {
    if (least.empty()) return std::string("; no pair");
    const Closest& c = least.front();
    return "; " + c.a + " to " + c.b + " (arm " + c.arm +
           (c.other_arm.empty() ? std::string() : ", against arm " + c.other_arm) +
           "), step " + std::to_string(c.step) + " at " + Num(c.t) + " s";
  };
  Gate work;
  if (zones) {
    clearance.basis = (verify.ok ? "least distance outside working zones over the "
                                   "plan's schedule, from VerifyPlan" +
                                       where(verify.least)
                                 : clearance.basis);
    work.name = "least_work_clearance_m";
    work.limit = layout.margins.work_clearance_m;
    work.unit = "m";
    work.holds = ">=";
    if (verify.ok) {
      work.pass = verify.least_work_clearance_m >= work.limit;
      work.figure = Round(verify.least_work_clearance_m, 4);
      work.basis = "least distance inside working zones (a tool and its part at a "
                   "still workpiece) over the plan's schedule, from VerifyPlan" +
                   where(verify.least_zone);
    } else {
      work.pass = false;
      work.basis = clearance.basis;
    }
  }
  Gate load;
  load.name = "mass_in_transit_kg";
  load.figure = mass;
  load.limit = flat_rack::kTransitMassLimitKg;
  load.unit = "kg";
  load.holds = "<=";
  load.pass = load.figure <= load.limit;
  load.basis = "the owner's gate for one platform on its own truck, 10,700 kg (2026-12-09; run 413: "
               "a tandem low-deck rollback's drive tandem)";
  const std::optional<std::vector<ArmTorque>> torque = ComputeArmTorque(layout, plan, paths, error);
  if (!torque) return std::nullopt;
  card.torque = *torque;
  card.gates = {rows, clearance, load, TorqueGate(card.torque)};
  if (zones) card.gates.insert(card.gates.begin() + 2, work);
  card.pass = true;
  for (const Gate& g : card.gates) card.pass = card.pass && g.pass;
  return card;
}

std::string ScorecardText(const Scorecard& card) {
  std::string out = "# scorecard of " + card.layout + ": layout sha256 " +
                    card.layout_sha256.substr(0, 12) + ", plan sha256 " +
                    card.plan_sha256.substr(0, 12) + "\n";
  std::vector<std::vector<std::string>> table = {
      {"rank", "name", "value", "unit", "better", "known", "basis"}};
  for (const Measure& m : card.measures) {
    table.push_back({m.rank, m.name, m.value ? Num(*m.value) : "none", m.unit,
                     m.better, m.known, m.basis});
  }
  out += Aligned(table) + "\n";
  if (!card.figures.empty()) {
    table = {{"figure", "value", "unit", "known", "basis"}};
    for (const Figure& f : card.figures) {
      table.push_back({f.name, f.value ? Num(*f.value) : "none", f.unit, f.known, f.basis});
    }
    out += "# beside cycle_s, not ranked\n" + Aligned(table) + "\n";
  }
  if (card.mix) out += MixText(*card.mix) + "\n";
  if (card.process) out += ProcessText(*card.process, card.layout) + "\n";
  if (card.mix && card.mix->process_m8) {
    out += ProcessText(*card.mix->process_m8, card.mix->layout_m8) + "\n";
  }
  table = {{"gate", "figure", "limit", "unit", "pass", "basis"}};
  for (const Gate& g : card.gates) {
    table.push_back({g.name, Num(g.figure), g.holds + " " + Num(g.limit), g.unit,
                     g.pass ? "pass" : "FAIL", g.basis});
  }
  out += Aligned(table);
  if (!card.torque.empty()) out += "\n" + TorqueText(card.torque);
  const std::pair<const char*, const std::vector<Count>*> lists[] = {
      {"part_count", &card.part_count}, {"driven_axes", &card.driven_axes}};
  for (const auto& [title, counts] : lists) {
    table = {{"kind", "count"}};
    for (const Count& c : *counts) table.push_back({c.kind, Num(c.count)});
    out += std::string("\n# ") + title + " by kind\n" + Aligned(table);
  }
  table = {{"component", "name", "kg", "why"}};
  for (const MassPart& p : card.mass_in_transit) {
    table.push_back({p.component, p.name, Num(p.mass_kg), ""});
  }
  for (const MassLeftOut& p : card.mass_left_out) {
    table.push_back({p.part.component, p.part.name, Num(p.part.mass_kg),
                     "left out: " + p.why});
  }
  out += "\n# mass_in_transit_kg by part" + std::string(card.cell_mass.empty() ? "" : " (robotics_in_transit_kg)") +
         "\n" + Aligned(table) + CellMassText(card);
  table = {{"kind", "count", "rate", "basis", "expected"}};
  for (const OperationCount& o : card.operations) {
    table.push_back({o.kind, Num(o.count), Num(o.rate), o.basis, Num(o.expected)});
  }
  out += "\n# operations by kind\n" + Aligned(table);
  return out;
}

std::string ScorecardsTable(const std::vector<Scorecard>& cards) {
  // Columns: every measure of any card in first-seen order (a card counted
  // whole has more, layout/cell_mass.h), the figures right after cycle_s.
  std::vector<std::string> names;
  for (const Scorecard& c : cards) {
    for (const Measure& m : c.measures) {
      if (std::find(names.begin(), names.end(), m.name) == names.end()) names.push_back(m.name);
    }
  }
  std::vector<std::vector<std::string>> table;
  std::vector<std::string> head = {"layout"};
  for (const std::string& n : names) {
    head.push_back(n);
    if (n != "cycle_s" || cards.empty()) continue;
    for (const Figure& f : cards.front().figures) head.push_back(f.name);
  }
  head.push_back("gates");
  table.push_back(head);
  for (const Scorecard& c : cards) {
    std::vector<std::string> row = {c.layout};
    for (const std::string& n : names) {
      const Measure* m = FindMeasure(c, n);
      row.push_back(m == nullptr ? "-" : m->value ? Num(*m->value) : "none");
      if (n != "cycle_s") continue;
      for (const Figure& f : c.figures) row.push_back(f.value ? Num(*f.value) : "none");
    }
    std::string failing;
    for (const Gate& g : c.gates) {
      if (!g.pass) failing += (failing.empty() ? "" : ", ") + g.name;
    }
    row.push_back(failing.empty() ? "pass" : "FAIL: " + failing);
    table.push_back(row);
  }
  return Aligned(table);
}

std::optional<std::vector<Version>> LoadVersions(const std::string& path,
                                                 std::string* error) {
  const std::string text = ReadFile(path);
  if (text.empty()) {
    *error = "cannot read " + path;
    return std::nullopt;
  }
  try {
    const nlohmann::json j = nlohmann::json::parse(text);
    std::vector<Version> versions;
    auto string_of = [](const nlohmann::json& e, const char* key) {
      return e.contains(key) && e.at(key).is_string()
                 ? e.at(key).get<std::string>()
                 : std::string();
    };
    auto file_of = [&](const nlohmann::json& e, const char* key) {
      std::optional<VersionFile> f;
      if (e.contains(key)) {
        f = VersionFile{e.at(key).at("path").get<std::string>(),
                        e.at(key).at("sha256").get<std::string>()};
      }
      return f;
    };
    for (const nlohmann::json& e : j.at("versions")) {
      Version v;
      v.id = e.at("id").get<std::string>();
      v.date = string_of(e, "date");
      v.commit = string_of(e, "commit");
      v.title = string_of(e, "title");
      v.direction = string_of(e, "direction");
      v.status = string_of(e, "status");
      v.recording = string_of(e, "recording");
      v.layout = file_of(e, "layout");
      v.plan = file_of(e, "plan");
      v.scores = string_of(e, "scores");
      versions.push_back(v);
    }
    return versions;
  } catch (const nlohmann::json::exception& e) {
    *error = path + ": " + e.what();
    return std::nullopt;
  }
}


// ------------------------------------------------------- //layout:score_layout

namespace {


std::string Env(const char* name, const char* fallback) {
  const char* value = std::getenv(name);
  return value != nullptr && value[0] != '\0' ? value : fallback;
}

bool Exists(const std::string& path) {
  std::ifstream file(path, std::ios::binary);
  return file.good();
}

// Sets card->process by ComputeProcessSeconds and card->mix by ComputeMix;
// false (with a note) on a fault.
bool WithMix(Scorecard* card) {
  std::string error;
  const std::optional<Layout> layout =
      LoadLayout(Env("LAYOUT_DIR", "rover_cell/layouts") + "/" + card->layout + ".json", &error);
  if (!layout) {
    std::fprintf(stderr, "score_layout: %s\n", error.c_str());
    return false;
  }
  const std::string plan_path = Env("PLAN_DIR", "rover_cell/plans") + "/" + card->layout + ".json";
  const std::optional<Plan> plan = PlanFromJson(ReadFile(plan_path), &error);
  if (plan) card->process = ComputeProcessSeconds(*layout, *plan, 0, &error);
  if (!plan || !card->process) {
    std::fprintf(stderr, "score_layout: the process seconds of %s: %s\n", card->layout.c_str(),
                 error.c_str());
    return false;
  }
  card->mix = ComputeMix(*card, BayModules(*layout), &error);
  if (!error.empty()) std::fprintf(stderr, "score_layout: the mix of %s: %s\n", card->layout.c_str(), error.c_str());
  if (error.empty() && !ApplyCellMassFile(card, &error)) {
    std::fprintf(stderr, "score_layout: the cell mass of %s: %s\n", card->layout.c_str(), error.c_str());
  }
  return error.empty();
}

// Sets card->torque and its motor_torque_ratio gate afresh from the layout and
// the plan (inverse dynamics, seconds, no checker), the gate last when the
// card had none; false (with a note) on a fault.
bool WithTorque(Scorecard* card) {
  std::string error;
  const std::optional<Layout> layout =
      LoadLayout(Env("LAYOUT_DIR", "rover_cell/layouts") + "/" + card->layout + ".json", &error);
  const std::optional<Plan> plan =
      layout ? PlanFromJson(ReadFile(Env("PLAN_DIR", "rover_cell/plans") + "/" + card->layout +
                                     ".json"),
                            &error)
             : std::nullopt;
  const std::optional<std::vector<ArmTorque>> torque =
      plan ? ComputeArmTorque(*layout, *plan, ModelPaths::FromEnvironment(), &error)
           : std::nullopt;
  if (!torque) {
    std::fprintf(stderr, "score_layout: the torque of %s: %s\n", card->layout.c_str(),
                 error.c_str());
    return false;
  }
  card->torque = *torque;
  const Gate gate = TorqueGate(card->torque);
  auto it = std::find_if(card->gates.begin(), card->gates.end(),
                         [](const Gate& g) { return g.name == kTorqueGateName; });
  if (it == card->gates.end()) {
    card->gates.push_back(gate);
  } else {
    *it = gate;
  }
  card->pass = true;
  for (const Gate& g : card->gates) card->pass = card->pass && g.pass;
  return true;
}

bool HasTorque(const Scorecard& card) {
  return !card.torque.empty() &&
         std::any_of(card.gates.begin(), card.gates.end(),
                     [](const Gate& g) { return g.name == kTorqueGateName; });
}

// The scorecard of `name` from its file when that is fresh, else computed
// afresh (with a note on stderr). Nothing when it cannot be had. With
// `refresh`, a card whose files are fresh has its torque gate made afresh
// (and its mix and process seconds, as always), and a stale card is refused.
std::optional<Scorecard> Get(const std::string& name, bool compute, bool refresh = false) {
  const std::string layout_path = Env("LAYOUT_DIR", "rover_cell/layouts") + "/" + name + ".json";
  const std::string plan_path = Env("PLAN_DIR", "rover_cell/plans") + "/" + name + ".json";
  const std::string scores_dir = Env("SCORES_DIR", "rover_cell/scores");
  const std::string rates_path = scores_dir + "/rates.json";
  const std::string layout_sha = Sha256OfFile(layout_path);
  const std::string plan_sha = Sha256OfFile(plan_path);
  const std::string rates_sha = Sha256OfFile(rates_path);
  const std::string physics_path =
      Env("PHYSICS_DIR", "rover_cell/physics") + "/" + name + ".json";
  const std::string physics_sha =
      Exists(physics_path) ? Sha256OfFile(physics_path) : "";
  std::string error;
  if (!compute) {
    const std::string text = ReadFile(scores_dir + "/" + name + ".json");
    const std::optional<Scorecard> card =
        text.empty() ? std::nullopt : ScorecardFromJson(text, &error);
    if (card && card->layout_sha256 == layout_sha &&
        card->plan_sha256 == plan_sha && card->rates_sha256 == rates_sha &&
        card->physics_sha256 == physics_sha) {
      // The mix reads the 8-module twin's plan and two bound files, and the
      // process seconds the layout and the plan, not the checker: a card whose
      // mix or process seconds are stale is printed with them made afresh.
      std::optional<Scorecard> fresh = card;
      if (!WithMix(&*fresh)) return std::nullopt;
      if (ScorecardToJson(*fresh) != ScorecardToJson(*card)) {
        std::fprintf(stderr, "rover_cell/scores/%s.json: its mix or process seconds are stale; made afresh (write "
                     "it with --refresh)\n", name.c_str());
      }
      // The torque gate needs no checker but takes seconds: it is made afresh
      // only when the card has none (task 199) or with --refresh.
      if (refresh || !HasTorque(*fresh)) {
        if (!WithTorque(&*fresh)) return std::nullopt;
        if (!refresh) {
          std::fprintf(stderr, "rover_cell/scores/%s.json has no motor torque gate; made afresh "
                       "(write it with --refresh)\n", name.c_str());
        }
      }
      return fresh;
    }
    if (refresh) {
      std::fprintf(stderr, "rover_cell/scores/%s.json is missing or stale: --refresh writes only a "
                   "fresh card; write it with --write\n", name.c_str());
      return std::nullopt;
    }
    std::fprintf(stderr,
                 "rover_cell/scores/%s.json is missing or stale; computed afresh (write "
                 "it with --write)\n",
                 name.c_str());
  }
  const std::optional<Layout> layout =
      LoadLayout(layout_path, &error);
  if (!layout) {
    std::fprintf(stderr, "score_layout: %s\n", error.c_str());
    return std::nullopt;
  }
  const std::optional<Plan> plan =
      PlanFromJson(ReadFile(plan_path), &error);
  if (!plan) {
    std::fprintf(stderr, "score_layout: %s: %s\n", plan_path.c_str(), error.c_str());
    return std::nullopt;
  }
  const auto rates = LoadRates(rates_path, &error);
  if (!rates) {
    std::fprintf(stderr, "score_layout: %s\n", error.c_str());
    return std::nullopt;
  }
  std::optional<PhysicsRecord> record;
  if (!physics_sha.empty()) {
    record = PhysicsRecordFromJson(ReadFile(physics_path), &error);
    if (!record) {
      std::fprintf(stderr, "score_layout: %s: %s\n", physics_path.c_str(),
                   error.c_str());
      return std::nullopt;
    }
  }
  std::optional<Scorecard> card = ComputeScorecard(
      *layout, *plan, *rates, ModelPaths::FromEnvironment(),
      layout_sha, plan_sha, rates_sha, record ? &*record : nullptr, &error);
  if (!card) {
    std::fprintf(stderr, "score_layout: %s: %s\n", name.c_str(), error.c_str());
  } else {
    card->physics_sha256 = physics_sha;
    if (!WithMix(&*card)) return std::nullopt;
  }
  return card;
}

bool Write(const Scorecard& card) {
  const std::string dir =
      Env("BUILD_WORKSPACE_DIRECTORY", "").empty()
          ? Env("SCORES_DIR", "rover_cell/scores")
          : Env("BUILD_WORKSPACE_DIRECTORY", "") + "/" + Env("SCORES_DIR", "rover_cell/scores");
  const std::string path = dir + "/" + card.layout + ".json";
  std::ofstream file(path, std::ios::binary);
  file << ScorecardToJson(card);
  file.close();
  if (!file) {
    std::fprintf(stderr, "score_layout: cannot write %s\n", path.c_str());
    return false;
  }
  std::fprintf(stderr, "wrote %s\n", path.c_str());
  return true;
}

int Usage() {
  std::fprintf(stderr,
               "usage: score_layout <name> [--json | --write | --refresh]\n"
               "       score_layout --all [--write | --refresh]\n");
  return 2;
}

// The layouts that have a scorecard file, from SCORES_DIR, or with --write
// every layout that has a plan.
std::vector<std::string> AllNames(bool write) {
  std::vector<std::string> names;
  for (const std::string& n :
       ListLayouts(write ? Env("PLAN_DIR", "rover_cell/plans")
                                       : Env("SCORES_DIR", "rover_cell/scores"))) {
    if (n != "rates") names.push_back(n);
  }
  return names;
}

int All(bool write, bool refresh, std::string* out) {
  std::vector<Scorecard> cards;
  for (const std::string& name : AllNames(write)) {
    const std::optional<Scorecard> card = Get(name, write, refresh);
    if (!card) return 2;
    if ((write || refresh) && !Write(*card)) return 2;
    cards.push_back(*card);
  }
  *out += ScorecardsTable(cards);
  for (const Scorecard& c : cards) {
    if (!c.pass) return 1;
  }
  return 0;
}

}  // namespace


int RunScoreLayout(const std::vector<std::string>& args, std::string* out) {
  std::string name;
  bool json = false, write = false, all = false, refresh = false;
  for (const std::string& a : args) {
    if (a == "--json") {
      json = true;
    } else if (a == "--write") {
      write = true;
    } else if (a == "--refresh") {
      refresh = true;
    } else if (a == "--all") {
      all = true;
    } else if ((!a.empty() && a[0] == '-') || !name.empty()) {
      return Usage();
    } else {
      name = a;
    }
  }
  if (write && refresh) return Usage();
  if (all) return name.empty() && !json ? All(write, refresh, out) : Usage();
  if (name.empty()) return Usage();
  const std::string plan = Env("PLAN_DIR", "rover_cell/plans") + "/" + name + ".json";
  if (!Exists(plan)) {
    *out += name + ": no committed plan, so no scorecard (rover_cell/plans/" + name +
            ".json does not exist)\n";
    return 2;
  }
  if (!Exists(Env("LAYOUT_DIR", "rover_cell/layouts") + "/" + name + ".json")) {
    *out += name + ": no such layout (rover_cell/layouts/" + name +
            ".json does not exist)\n";
    return 2;
  }
  const std::optional<Scorecard> card = Get(name, write, refresh);
  if (!card) return 2;
  if ((write || refresh) && !Write(*card)) return 2;
  *out += json ? ScorecardToJson(*card)
              : ScorecardText(*card);
  return card->pass ? 0 : 1;
}

}  // namespace cell::layout
