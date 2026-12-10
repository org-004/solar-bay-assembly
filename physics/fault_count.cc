// The fault count: the bays in physics and their faults. See
// physics/fault_count.h.

#include "physics/fault_count.h"

#include <algorithm>
#include <atomic>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <functional>
#include <numbers>
#include <regex>
#include <set>
#include <sstream>
#include <thread>

#include <nlohmann/json.hpp>

#include "bay/bay_hardware.h"
#include "bay/rivet.h"
#include "layout/layout_pair.h"
#include "layout/layout_sha256.h"

namespace cell::layout {
namespace {

constexpr double kDeg = std::numbers::pi / 180.0;
// A set part on its seat, by design, into it by less than the contact's
// softness (the solimp width of physics/physics_run.cc's contacts) is resting.
constexpr double kRestingContactM = 0.0005;

std::string Env(const char* name, const char* fallback) {
  const char* value = std::getenv(name);
  return value != nullptr && value[0] != '\0' ? value : fallback;
}

std::string LayoutPath(const std::string& name) {
  return Env("LAYOUT_DIR", "rover_cell/layouts") + "/" + name + ".json";
}
std::string PlanPath(const std::string& name) {
  return Env("PLAN_DIR", "rover_cell/plans") + "/" + name + ".json";
}

// Runs job(i) for i in [0, n) on `threads` threads.
void ForEach(size_t n, int threads, const std::function<void(size_t)>& job) {
  std::atomic<size_t> next{0};
  auto work = [&]() {
    for (size_t i = next++; i < n; i = next++) job(i);
  };
  const int count = std::max(1, std::min<int>(threads, static_cast<int>(n)));
  std::vector<std::thread> pool;
  for (int t = 1; t < count; ++t) pool.emplace_back(work);
  work();
  for (std::thread& t : pool) t.join();
}

const BayStep* StepOf(const CheckReport& report, const std::string& kind, int index) {
  for (const BayStep& s : report.steps) {
    if (s.kind == kind && s.index == index) return &s;
  }
  return nullptr;
}

double Sum(const std::vector<std::pair<std::string, double>>& terms) {
  double s = 0.0;
  for (const auto& [id, v] : terms) s += v;
  return s;
}

int RackPlatform(const Layout& layout, const std::string& arm, std::string* rack) {
  for (size_t i = 0; i < layout.arms.size(); ++i) {
    if (layout.arms[i].name == arm) {
      *rack = layout.arms[i].rack;
      return static_cast<int>(i);
    }
  }
  *rack = "";
  return -1;
}

// A fault of a kind the table counts, its terms sorted, the largest first.
void Add(const FaultTables& tables, Fault f, std::vector<Fault>* out) {
  const FaultKindRow* k = tables.Kind(f.kind);
  if (k == nullptr || k->status != "counted") return;
  f.outcome = k->outcome;
  std::vector<std::pair<std::string, double>> terms;
  for (const auto& t : f.terms) {
    if (t.second != 0.0) terms.push_back(t);
  }
  std::stable_sort(terms.begin(), terms.end(), [](const auto& a, const auto& b) {
    return std::abs(a.second) > std::abs(b.second);
  });
  f.terms = terms;
  f.cause = terms.empty() ? "" : terms.front().first;
  out->push_back(std::move(f));
}

}  // namespace

std::string LayoutSlots(const std::string& layout_path) {
  std::ifstream in(layout_path);
  if (!in) return "";
  const nlohmann::json j = nlohmann::json::parse(in, nullptr, false);
  if (j.is_discarded() || !j.contains("line") || !j["line"].contains("rail")) return "";
  const nlohmann::json& rail = j["line"]["rail"];
  if (rail.contains("slots") && rail["slots"].is_string()) {
    std::string s = rail["slots"].get<std::string>();
    s.erase(std::remove(s.begin(), s.end(), ' '), s.end());
    return s;
  }
  if (!rail.contains("source") || !rail["source"].is_string()) return "";
  std::smatch m;
  const std::string source = rail["source"].get<std::string>();
  if (std::regex_search(source, m, std::regex(R"(slots (\d+\.\d+) x (\d+\.\d+))"))) {
    return m[1].str() + "x" + m[2].str();
  }
  return "";
}

std::unique_ptr<BayType> LoadBayType(const std::string& name, const ModelPaths& paths,
                                     int threads, std::string* error) {
  auto t = std::make_unique<BayType>();
  t->name = name;
  const std::string layout_path = LayoutPath(name);
  const std::string plan_path = PlanPath(name);
  const std::optional<Layout> layout = LoadLayout(layout_path, error);
  if (!layout) return nullptr;
  t->layout = *layout;
  t->modules = BayModules(t->layout);
  std::ifstream in(plan_path);
  if (!in) {
    *error = "no committed plan " + plan_path;
    return nullptr;
  }
  std::stringstream text;
  text << in.rdbuf();
  const std::optional<Plan> plan = PlanFromJson(text.str(), error);
  if (!plan) return nullptr;
  t->plan = *plan;
  t->layout_sha256 = Sha256OfFile(layout_path);
  t->plan_sha256 = Sha256OfFile(plan_path);
  if (t->plan.layout_sha256 != t->layout_sha256) {
    *error = "the plan was made for another version of " + layout_path;
    return nullptr;
  }
  t->world = LoadPhysicsWorld(t->layout, paths, error);
  if (!t->world) return nullptr;
  t->takes = BayTakes(t->world->report, error);
  if (!t->takes.empty()) t->rails = BayRails(t->world->report, error);
  if (error->empty()) t->chains = BayChains(t->layout, t->plan, t->world->report, error);
  if (t->takes.empty() || !error->empty()) return nullptr;
  t->chain_results.resize(t->chains.size());
  ForEach(t->chains.size(), threads, [&](size_t i) {
    t->chain_results[i] =
        RunArmChain(t->layout, t->plan, *t->world, paths, PhysicsOptions{}, t->chains[i]);
  });
  for (const ArmChainResult& r : t->chain_results) {
    if (!r.ok) {
      *error = name + ": " + r.error;
      return nullptr;
    }
    for (const PhysicsFigures& f : r.segments) {
      if (f.kind != "work") continue;
      double& e = t->work_error_mm[f.step];
      e = std::max(e, f.frame_error_mm);
    }
  }
  return t;
}

PhysicsOptions RunOptions(const BayType& type, const Draws& draws, int bay, int take, int rail,
                          std::vector<std::pair<std::string, double>>* used) {
  PhysicsOptions o;
  o.touch_m = kRestingContactM;
  o.take = take;
  o.rail = rail;
  const BayStep* step = take >= 0 ? StepOf(type.world->report, "module_take", take)
                                  : StepOf(type.world->report, "rail_set", rail);
  const std::string arm = step != nullptr ? step->arm : "";
  std::string rack;
  RackPlatform(type.layout, arm, &rack);
  const std::string op = take >= 0 ? "take" + std::to_string(take) : "rail" + std::to_string(rail);
  const std::map<std::string, std::string> inst = {{"module", op},
                                                   {"operation", op},
                                                   {"arm_bay", arm},
                                                   {"pallet", "pallet:" + arm},
                                                   {"platform", "platform:" + rack}};
  auto terms = [&](const std::string& enters, int axis, const std::string& tag) {
    const auto t = draws.Terms(enters, bay, inst, axis);
    for (const auto& [id, v] : t) {
      if (v != 0.0) used->emplace_back(id + tag, v);
    }
    return Sum(t) * kDeg;  // The physics rows are in degrees.
  };
  if (take >= 0) {
    o.module_lean = terms("physics:module_lean", 0, "");
    o.pallet_tilt = {terms("physics:module_tilt", 0, " (about x)"),
                     terms("physics:module_tilt", 1, " (about y)"), 0.0};
  }
  o.arm_tilt = {terms("physics:arm_tilt", 0, " (about x)"),
                terms("physics:arm_tilt", 1, " (about y)"), 0.0};
  if (take >= 0) WindAndCups(draws, bay, op, &o, used);
  return o;
}

std::vector<std::vector<FaultRun>> RunBays(const std::vector<const BayType*>& types,
                                         const std::vector<std::pair<int, int>>& bays,
                                         const Draws& draws, const ModelPaths& paths,
                                         int threads) {
  struct Job {
    size_t bay_slot;
    int take, rail;
  };
  std::vector<Job> jobs;
  std::vector<std::vector<FaultRun>> out(bays.size());
  for (size_t b = 0; b < bays.size(); ++b) {
    const BayType& type = *types[bays[b].second];
    for (const int k : type.takes) {
      if (PairToolFor(type.layout, "module_take", k) != nullptr &&
          PairFrameOfTake(type.layout, k) == 2) {
        continue;  // Run with its pair's first (physics/physics_pair.cc).
      }
      jobs.push_back({b, k, -1});
    }
    for (const int k : type.rails) jobs.push_back({b, -1, k});
  }
  std::vector<FaultRun> done(jobs.size());
  ForEach(jobs.size(), threads, [&](size_t i) {
    const Job& job = jobs[i];
    const BayType& type = *types[bays[job.bay_slot].second];
    const int bay = bays[job.bay_slot].first;
    FaultRun& r = done[i];
    r.take = job.take;
    r.rail = job.rail;
    const PhysicsOptions o = RunOptions(type, draws, bay, job.take, job.rail, &r.physics_draws);
    const PhysicsResult result =
        RunPhysics(type.layout, type.plan, *type.world, paths, o, type.layout_sha256,
                   type.plan_sha256);
    r.arm = result.arm;
    r.ok = result.ok;
    r.error = result.error;
    r.record = result.record;
  });
  for (size_t i = 0; i < jobs.size(); ++i) out[jobs[i].bay_slot].push_back(std::move(done[i]));
  return out;
}

void NoteMargin(FaultMargins* margins, const std::string& check, double value, double limit, double room,
                const std::string& unit, const std::string& where) {
  if (margins == nullptr) return;
  FaultMargin& m = (*margins)[check];
  ++m.checks;
  if (room >= m.room) return;
  m.value = value;
  m.limit = limit;
  m.room = room;
  m.unit = unit;
  m.where = where;
}

namespace {

// The faults of one step's figures: its motors and its clearance.
void StepFaults(const FaultTables& tables, int bay, const std::string& type, int number,
                const std::string& what, const std::string& arm, double clearance_m,
                double clearance_limit_m, double ratio,
                const std::vector<std::pair<std::string, double>>& draws,
                std::vector<Fault>* out, FaultMargins* margins = nullptr) {
  const std::string where = type + " bay " + std::to_string(bay) + " step " + std::to_string(number) + " (" + what + ")";
  NoteMargin(margins, "motor " + arm, ratio, 1.0, 1.0 - ratio, "of the motor's limit", where);
  NoteMargin(margins, "clearance", clearance_m * 1e3, clearance_limit_m * 1e3, (clearance_m - clearance_limit_m) * 1e3,
             "mm", where + ", " + arm);
  Fault f;
  f.bay = bay;
  f.type = type;
  f.step = number;
  f.operation = what;
  f.arm = arm;
  f.terms = draws;
  if (ratio >= 1.0) {
    Fault c = f;
    c.kind = "motor_clip";
    c.value = ratio;
    c.limit = 1.0;
    c.unit = "of the motor's limit";
    Add(tables, c, out);
  }
  if (clearance_m < clearance_limit_m) {
    Fault c = f;
    c.kind = clearance_m < 0.0 ? "collision" : "clearance_c16";
    c.value = clearance_m * 1e3;
    c.limit = clearance_m < 0.0 ? 0.0 : clearance_limit_m * 1e3;
    c.unit = "mm";
    Add(tables, c, out);
  }
}

double MaxRatio(const std::optional<std::array<double, 7>>& r) {
  if (!r) return 0.0;
  return *std::max_element(r->begin(), r->end());
}

}  // namespace

std::vector<Fault> BayFaults(const BayType& type, int bay, const std::vector<FaultRun>& runs,
                             const Draws& draws, double joint_capture_mm, FaultMargins* margins,
                             JointFigures* joints, JointClosure* largest, JointClosure* across) {
  const FaultTables& tables = draws.tables();
  const CheckReport& report = type.world->report;
  std::vector<Fault> out;
  std::map<int, const BayStep*> by_number;
  for (const BayStep& s : report.steps) by_number[s.number] = &s;
  auto what = [&](int number) {
    const auto it = by_number.find(number);
    return it == by_number.end() ? std::string() : it->second->what;
  };
  const double limit = type.layout.margins.clearance_m;

  // What each run of the bay showed in physics.
  std::map<int, SetDown> set_down;           // By module.
  std::map<int, std::string> module_arm;     // By module.
  std::map<int, double> module_gust;         // By module, a windy run's gust.
  std::map<int, double> planned_along;       // By module, bay 0 as planned.
  for (const FaultRun& run : type.nominal) {
    for (const PhysicsTake& t : run.record.takes) planned_along[t.module] = t.set_down.along_mm;
  }
  // The set-down along the tube as a fault's terms: in a windy run, what
  // the bay as planned gave and the rest, the wind's (with the run's tilts).
  auto along_terms = [&](int m, double along, const std::string& label,
                         std::vector<std::pair<std::string, double>>* terms) {
    if (module_gust.count(m) && planned_along.count(m)) {
      terms->emplace_back("physics: module " + std::to_string(m) + " along as planned", planned_along[m]);
      terms->emplace_back("wind_gust (with the run's tilts in physics)", along - planned_along[m]);
    } else {
      terms->emplace_back(label, along);
    }
  };
  std::map<int, RailSetPose> rail_pose;      // By rail.
  std::map<int, std::string> rail_arm;
  for (const FaultRun& run : runs) {
    if (!run.ok) {
      Fault f;
      f.bay = bay;
      f.type = type.name;
      const BayStep* s = run.take >= 0 ? StepOf(report, "module_take", run.take)
                                       : StepOf(report, "rail_set", run.rail);
      f.step = s != nullptr ? s->number : 0;
      f.operation = s != nullptr ? s->what : "";
      f.arm = s != nullptr ? s->arm : run.arm;
      f.rail = run.rail;
      f.kind = run.error.find("grip") != std::string::npos ? "grip_failed" : "run_failed";
      f.unit = run.error;
      f.terms = run.physics_draws;
      if (f.kind == "run_failed") {
        f.outcome = "line_stops";
        f.cause = run.error;
        out.push_back(f);  // Not a kind of the table: CountFaults stops on it.
      } else {
        Add(tables, f, &out);
      }
      continue;
    }
    for (const PhysicsTake& t : run.record.takes) {
      for (const PhysicsStep& s : t.steps) {
        StepFaults(tables, bay, type.name, s.number, s.what, s.arm, s.least_clearance_m, limit,
                   MaxRatio(s.torque_ratio), run.physics_draws, &out, margins);
      }
      set_down[t.module] = t.set_down;
      module_arm[t.module] = run.arm;
      for (const auto& [id, v] : run.physics_draws) {
        if (id == "wind_gust") module_gust[t.module] = v;
      }
    }
    for (const PhysicsRailSet& r : run.record.rails) {
      const double ratio = std::max(MaxRatio(r.step.torque_ratio),
                                    *std::max_element(r.torque_ratio.begin(), r.torque_ratio.end()));
      StepFaults(tables, bay, type.name, r.step.number, r.step.what, r.step.arm,
                 r.step.least_clearance_m, limit, ratio, run.physics_draws, &out, margins);
      rail_pose[r.rail] = r.pose;
      rail_arm[r.rail] = run.arm;
    }
    for (const PhysicsStep& s : run.record.arm_steps) {  // A rail's take.
      StepFaults(tables, bay, type.name, s.number, s.what, s.arm, s.least_clearance_m, limit,
                 MaxRatio(s.torque_ratio), run.physics_draws, &out, margins);
    }
  }
  // The grips (task 419): a held module slips in its cups when the friction
  // its load needs reaches the glass's (dry, or wet in a wet bay), or a cup's
  // pull its holding force. Its later faults are not counted: the line stops.
  std::set<int> slipped;
  {
    const bool wet = draws.Of("glass_wet", bay, "bay", 0) > 0.5;
    const double mu = wet ? CaptureOr(tables, "cup_friction_wet", 0.25) +
                                draws.Of("cup_friction_wet", bay, "bay", 0)
                          : CaptureOr(tables, "cup_friction_dry", 0.5);
    const double mu_dry = CaptureOr(tables, "cup_friction_dry", 0.5);
    std::map<int, PhysicsTake::Grip> planned;  // By module, the bay as planned.
    for (const FaultRun& run : type.nominal) {
      for (const PhysicsTake& t : run.record.takes) planned[t.module] = t.grip;
    }
    for (const FaultRun& run : runs) {
      for (const PhysicsTake& t : run.record.takes) {
        const PhysicsTake::Grip& g = t.grip;
        if (!g.measured) continue;
        const bool by_peel = g.peel >= 1.0;
        if (!by_peel && g.friction < mu) continue;
        const PhysicsTake::Grip p = planned.count(t.module) ? planned[t.module] : g;
        Fault f;
        f.bay = bay;
        f.type = type.name;
        f.step = by_peel ? g.peel_step : g.friction_step;
        f.operation = what(f.step);
        f.arm = run.arm;
        f.module = t.module;
        f.kind = "grip_slip";
        f.value = by_peel ? g.peel : std::min(g.friction, 1e3);
        f.limit = by_peel ? 1.0 : mu;
        f.unit = by_peel ? "of a cup's holding force, pulled" : "friction the cups need, against the glass's";
        // What made it, in the fault's unit: the load as planned, what the
        // wind added, and (by friction) what wet glass took away.
        const double base = by_peel ? p.peel : std::min(p.friction, 1e3);
        f.terms.emplace_back("physics: the grip's load as planned", base);
        f.terms.emplace_back("wind_gust", f.value - base);
        if (!by_peel && wet) f.terms.emplace_back("glass_wet", mu_dry - mu);
        slipped.insert(t.module);
        const size_t before = out.size();
        Add(tables, f, &out);
        // The cause: wet glass when dry glass would have held, else the wind
        // when the load as planned would have held, else the load itself.
        if (out.size() > before) {
          const double limit = by_peel ? 1.0 : mu;
          out.back().cause = !by_peel && wet && g.friction < mu_dry ? "glass_wet"
                             : base < limit                          ? "wind_gust"
                                                                     : "physics: the grip's load as planned";
        }
      }
    }
  }

  // The chains, as planned: the same every bay.
  for (const ArmChainResult& c : type.chain_results) {
    for (const auto& [number, f] : c.steps) {
      StepFaults(tables, bay, type.name, number, what(number), c.chain.name, f.clearance_m, limit,
                 *std::max_element(f.torque_ratio.begin(), f.torque_ratio.end()), {}, &out, margins);
    }
  }

  // The rails: the tab in its hole, and where each rail's slot is.
  const RailGate play = RailPlay();
  std::map<int, double> rail_y, rail_yaw, rail_x;  // mm, rad, mm.
  std::map<int, std::vector<std::pair<std::string, double>>> rail_x_terms;
  std::map<int, std::vector<std::pair<std::string, double>>> rail_terms;
  for (const auto& [k, pose] : rail_pose) {
    const std::string arm = rail_arm[k];
    const std::map<std::string, std::string> inst = {{"operation", "rail" + std::to_string(k)},
                                                     {"arm_bay", arm},
                                                     {"rail", "rail" + std::to_string(k)}};
    const auto look_x = draws.Terms("outcome:rail_xy", bay, inst, 0);
    const auto look_y = draws.Terms("outcome:rail_xy", bay, inst, 1);
    const auto hole_x = draws.Terms("outcome:tube_hole_across", bay, inst, 0);
    const auto hole_y = draws.Terms("outcome:tube_hole_along", bay, inst, 1);
    const auto slot = draws.Terms("outcome:rail_slot", bay, inst, 1);
    const double tab_x = pose.across_mm + Sum(look_x) - Sum(hole_x);
    const double tab_y = pose.along_mm + Sum(look_y) - Sum(hole_y);
    rail_y[k] = pose.along_mm + Sum(look_y) + Sum(slot);
    rail_yaw[k] = pose.yaw_deg * kDeg;
    rail_x[k] = pose.across_mm + Sum(look_x);
    rail_x_terms[k].emplace_back("physics: rail " + std::to_string(k) + " across", pose.across_mm);
    for (const auto& t : look_x) rail_x_terms[k].emplace_back(t.first + " (rail " + std::to_string(k) + ")", t.second);
    auto& rt = rail_terms[k];
    rt.emplace_back("physics: rail " + std::to_string(k) + " along", pose.along_mm);
    for (const auto& t : look_y) rt.emplace_back(t.first + " (rail " + std::to_string(k) + ")", t.second);
    for (const auto& t : slot) rt.emplace_back(t.first + " (rail " + std::to_string(k) + ")", t.second);
    const std::string rail_where = type.name + " bay " + std::to_string(bay) + " rail " + std::to_string(k);
    NoteMargin(margins, "rail tab along", tab_y, play.along_mm, play.along_mm - std::abs(tab_y), "mm", rail_where);
    NoteMargin(margins, "rail tab across", tab_x, play.across_mm, play.across_mm - std::abs(tab_x), "mm", rail_where);
    NoteMargin(margins, "rail round", pose.round_deg, play.round_deg, play.round_deg - std::abs(pose.round_deg), "deg",
               rail_where);
    NoteMargin(margins, "rail yaw", pose.yaw_deg, play.yaw_deg, play.yaw_deg - std::abs(pose.yaw_deg), "deg", rail_where);
    Fault f;
    f.bay = bay;
    f.type = type.name;
    const BayStep* s = StepOf(report, "rail_set", k);
    f.step = s != nullptr ? s->number : 0;
    f.operation = s != nullptr ? s->what : "";
    f.arm = arm;
    f.rail = k;
    f.kind = "rail_tab_unseated";
    if (std::abs(tab_y) > play.along_mm) {
      f.value = tab_y;
      f.limit = play.along_mm;
      f.unit = "mm along the tube";
      f.terms.emplace_back("physics: rail along", pose.along_mm);
      for (const auto& t : look_y) f.terms.push_back(t);
      for (const auto& t : hole_y) f.terms.emplace_back(t.first, -t.second);
    } else if (std::abs(tab_x) > play.across_mm) {
      f.value = tab_x;
      f.limit = play.across_mm;
      f.unit = "mm across the tube";
      f.terms.emplace_back("physics: rail across", pose.across_mm);
      for (const auto& t : look_x) f.terms.push_back(t);
      for (const auto& t : hole_x) f.terms.emplace_back(t.first, -t.second);
    } else if (std::abs(pose.round_deg) > play.round_deg || std::abs(pose.yaw_deg) > play.yaw_deg) {
      const bool round = std::abs(pose.round_deg) > play.round_deg;
      f.value = round ? pose.round_deg : pose.yaw_deg;
      f.limit = round ? play.round_deg : play.yaw_deg;
      f.unit = round ? "deg round the tube" : "deg of yaw";
      f.terms.emplace_back(round ? "physics: rail round" : "physics: rail yaw", f.value);
    } else {
      continue;
    }
    Add(tables, f, &out);
  }

  // The modules: the joint at each side, the rivets' tips, the gate, the gaps.
  const double span_mm = (type.layout.line && type.layout.line->rail_span_m > 0.0
                              ? type.layout.line->rail_span_m
                              : bay::kHolePairSpacing) * 1e3;
  // A bowed tube (task 419): a parabola over the section, its sag drawn by
  // tube_bow (for the reference 10.616 m section, scaled by the section's
  // length as A500's rule is) in a direction round the tube; what is
  // sideways turns the tube where each rail and module is. Every look sees
  // the tube where it looks, in place and direction (the rover's stop and
  // heading are corrected rows): a rail is set square to the tube at its
  // hole, a module square to the tube at its centre, so what is left at a
  // joint is the turn between the module's centre and its rail.
  const double section_mm = bay::SectionLength(type.modules) * 1e3;
  const double bow_mm = draws.Of("tube_bow", bay, "tube", 0) * section_mm /
                        (CaptureOr(tables, "tube_bow_length", bay::kSectionLength) * 1e3);
  const double bow_side_mm =
      bow_mm * std::cos(0.5 * std::numbers::pi * (1.0 + draws.Uniform("tube_bow", bay, "tube", 1)));
  auto slope = [&](double s_mm) {  // rad
    return 4.0 * bow_side_mm / section_mm * (1.0 - 2.0 * s_mm / section_mm);
  };
  auto rail_at = [](int k) { return (bay::kFirstRailY + k * bay::kModulePitch) * 1e3; };
  const CaptureRow* tip = tables.Capture("rivet_tip");
  const CaptureRow* socket = tables.Capture("nut_socket");
  std::map<int, double> final_y, final_yaw, width;
  for (const auto& [m, sd] : set_down) {
    if (slipped.count(m)) continue;
    const std::string arm = module_arm[m];
    const std::string mm = "m" + std::to_string(m);
    const std::map<std::string, std::string> inst = {{"operation", "set" + std::to_string(m)},
                                                     {"arm_bay", arm},
                                                     {"module", mm}};
    const auto look_x = draws.Terms("outcome:set_xy", bay, inst, 0);
    const auto look_y = draws.Terms("outcome:set_xy", bay, inst, 1);
    const auto look_yaw = draws.Terms("outcome:set_yaw", bay, inst, 0);
    const auto rows = draws.Terms("outcome:hole_rows", bay, inst, 0);
    const auto outline = draws.Terms("outcome:outline", bay, inst, 0);
    const double x = sd.across_mm + Sum(look_x);
    const double y = sd.along_mm + Sum(look_y);
    const double yaw_deg = sd.yaw_deg + Sum(look_yaw);
    final_y[m] = y;
    final_yaw[m] = yaw_deg * kDeg;
    const std::string module_where = type.name + " bay " + std::to_string(bay) + " module " + std::to_string(m);
    NoteMargin(margins, "set-down along, physics", sd.along_mm, joint_capture_mm, joint_capture_mm - std::abs(sd.along_mm),
               "mm", module_where);
    NoteMargin(margins, "set-down across, physics", sd.across_mm, bay::kGateOffset * 1e3,
               bay::kGateOffset * 1e3 - std::abs(sd.across_mm), "mm", module_where);
    width[m] = Sum(outline);
    bool stopped = false;
    for (int side = 0; side < 2; ++side) {
      const int rail = m + side;
      if (!rail_y.count(rail)) continue;
      const std::map<std::string, std::string> side_inst = {
          {"module_side", mm + "s" + std::to_string(side)}};
      const auto edge = draws.Terms("outcome:hole_edge", bay, side_inst, 0);
      const double row = (side == 0 ? -0.5 : 0.5) * Sum(rows);
      double worst = 0.0;
      int worst_hole = -1;
      double worst_x = 0.0;
      for (int i = side * 2; i < side * 2 + 2; ++i) {
        const double xh = (i % 2 == 0 ? -0.5 : 0.5) * span_mm;
        const double bow = xh * (slope(0.5 * (rail_at(m) + rail_at(m + 1))) - slope(rail_at(rail)));
        const double e = y + xh * final_yaw[m] + row + Sum(edge) - rail_y[rail] - xh * rail_yaw[rail] + bow;
        if (worst_hole < 0 || std::abs(e) > std::abs(worst)) {
          worst = e;
          worst_hole = 4 * m + i;
          worst_x = xh;
        }
      }
      // The joint's terms at its worst hole, in mm (a fault's, and the closure's).
      auto joint_terms = [&]() {
        std::vector<std::pair<std::string, double>> t;
        along_terms(m, sd.along_mm, "physics: module " + std::to_string(m) + " along", &t);
        for (const auto& x : look_y) t.push_back(x);
        t.emplace_back("physics and set_yaw: module yaw x hole", worst_x * final_yaw[m]);
        for (const auto& x : rows) t.emplace_back(x.first, (side == 0 ? -0.5 : 0.5) * x.second);
        for (const auto& x : edge) t.push_back(x);
        for (const auto& x : rail_terms[rail]) t.emplace_back(x.first, -x.second);
        t.emplace_back("physics: rail yaw x hole", -worst_x * rail_yaw[rail]);
        t.emplace_back("tube_bow", worst_x * (slope(0.5 * (rail_at(m) + rail_at(m + 1))) - slope(rail_at(rail))));
        return t;
      };
      NoteMargin(margins, "joint", worst, joint_capture_mm, joint_capture_mm - std::abs(worst), "mm",
                 type.name + " bay " + std::to_string(bay) + " module " + std::to_string(m) + " side " +
                     std::to_string(side));
      if (joints != nullptr) {
        ++joints->joints;
        if (std::abs(worst) > std::abs(joints->worst_mm)) {
          joints->worst_mm = worst;
          joints->bay = bay;
          joints->module = m;
          joints->type = type.name;
        }
        for (const double xh : {-0.5 * span_mm, 0.5 * span_mm}) {
          const double b = std::abs(xh * (slope(0.5 * (rail_at(m) + rail_at(m + 1))) - slope(rail_at(rail))));
          joints->bow_largest_mm = std::max(joints->bow_largest_mm, b);
        }
      }
      // Across the tube (task 438, R4; no fault kind): the hole row's place
      // across, turned by the module's yaw at its distance along, against
      // its rail's slot, which lies on the rail's centre line.
      const double yh = bay::HolePlace(side * 2).y() * 1e3;
      const double ex = x - yh * final_yaw[m] - rail_x[rail];
      if (across != nullptr && rail_x.count(rail) && std::abs(ex) > std::abs(across->value)) {
        across->bay = bay;
        across->type = type.name;
        across->module = m;
        across->rail = rail;
        across->hole = 4 * m + side * 2;
        across->value = ex;
        across->limit = bay::kModuleJointAcrossTube * 1e3;
        across->terms = {{"physics: module " + std::to_string(m) + " across", sd.across_mm}};
        for (const auto& t : look_x) across->terms.push_back(t);
        across->terms.emplace_back("physics and set_yaw: module yaw x hole row", -yh * final_yaw[m]);
        for (const auto& t : rail_x_terms[rail]) across->terms.emplace_back(t.first, -t.second);
      }
      if (largest != nullptr && std::abs(worst) > std::abs(largest->value)) {
        largest->bay = bay;
        largest->type = type.name;
        largest->module = m;
        largest->rail = rail;
        largest->hole = worst_hole;
        largest->value = worst;
        largest->limit = joint_capture_mm;
        largest->terms = joint_terms();
      }
      if (std::abs(worst) > joint_capture_mm) {
        stopped = true;
        Fault f;
        f.bay = bay;
        f.type = type.name;
        const BayStep* s = StepOf(report, "rivet", worst_hole);
        f.step = s != nullptr ? s->number : 0;
        f.operation = s != nullptr ? s->what : "";
        f.arm = s != nullptr ? s->arm : "";
        f.module = m;
        f.rail = rail;
        f.hole = worst_hole;
        f.kind = "joint_closed";
        f.value = worst;
        f.limit = joint_capture_mm;
        f.unit = "mm along the tube, hole row to rail slot";
        f.terms = joint_terms();
        Add(tables, f, &out);
        continue;
      }
      // The rivets' tips, at an open joint.
      for (int i = side * 2; i < side * 2 + 2 && tip != nullptr; ++i) {
        const int hole = 4 * m + i;
        const BayStep* s = StepOf(report, "rivet", hole);
        if (s == nullptr) continue;
        const std::map<std::string, std::string> rinst = {
            {"operation", "rivet" + std::to_string(hole)}, {"arm_bay", s->arm}};
        const auto rx = draws.Terms("outcome:rivet_xy", bay, rinst, 0);
        const auto ry = draws.Terms("outcome:rivet_xy", bay, rinst, 1);
        const auto it = type.work_error_mm.find(s->number);
        const double tracking = it == type.work_error_mm.end() ? 0.0 : it->second;
        const double miss = std::hypot(Sum(rx), Sum(ry)) + tracking;
        NoteMargin(margins, "rivet tip", miss, tip->value, tip->value - miss, "mm",
                   type.name + " bay " + std::to_string(bay) + " hole " + std::to_string(hole));
        if (miss <= tip->value) continue;
        stopped = true;
        Fault f;
        f.bay = bay;
        f.type = type.name;
        f.step = s->number;
        f.operation = s->what;
        f.arm = s->arm;
        f.module = m;
        f.rail = rail;
        f.hole = hole;
        f.kind = "rivet_nose_miss";
        f.value = miss;
        f.limit = tip->value;
        f.unit = "mm, tip to passage";
        f.terms.emplace_back("physics: the arm's work point against the plan", tracking);
        for (const auto& t : rx) f.terms.emplace_back(t.first + " (x)", t.second);
        for (const auto& t : ry) f.terms.emplace_back(t.first + " (y)", t.second);
        Add(tables, f, &out);
      }
    }
    // The gate, for a module whose rivets go in.
    const double offset = std::hypot(x, y);
    NoteMargin(margins, "gate offset", offset, bay::kGateOffset * 1e3, bay::kGateOffset * 1e3 - offset, "mm",
               type.name + " bay " + std::to_string(bay) + " module " + std::to_string(m));
    NoteMargin(margins, "gate yaw", yaw_deg, bay::kGateYaw / kDeg, bay::kGateYaw / kDeg - std::abs(yaw_deg), "deg",
               type.name + " bay " + std::to_string(bay) + " module " + std::to_string(m));
    const bool outside = offset > bay::kGateOffset * 1e3 || std::abs(yaw_deg) > bay::kGateYaw / kDeg;
    if (outside && !stopped) {
      Fault f;
      f.bay = bay;
      f.type = type.name;
      const BayStep* s = StepOf(report, "module_set", m);
      f.step = s != nullptr ? s->number : 0;
      f.operation = s != nullptr ? s->what : "";
      f.arm = arm;
      f.module = m;
      f.kind = "module_gate";
      const bool by_yaw = offset <= bay::kGateOffset * 1e3;
      f.value = by_yaw ? yaw_deg : offset;
      f.limit = by_yaw ? bay::kGateYaw / kDeg : bay::kGateOffset * 1e3;
      f.unit = by_yaw ? "deg of yaw" : "mm in the rails' plane";
      if (by_yaw) {
        f.terms.emplace_back("physics: set-down yaw", sd.yaw_deg);
        for (const auto& t : look_yaw) f.terms.push_back(t);
      } else {
        f.terms.emplace_back("physics: set-down across", sd.across_mm);
        along_terms(m, sd.along_mm, "physics: set-down along", &f.terms);
        for (const auto& t : look_x) f.terms.emplace_back(t.first + " (x)", t.second);
        for (const auto& t : look_y) f.terms.emplace_back(t.first + " (y)", t.second);
      }
      Add(tables, f, &out);
    }
  }
  // Neighbours' gaps.
  const double half_length_mm = bay::kModuleLength / 2.0 * 1e3;
  for (const auto& [m, y] : final_y) {
    if (!final_y.count(m + 1)) continue;
    const double gap = bay::kModuleGap * 1e3 + (final_y[m + 1] - y) - (width[m] + width[m + 1]) / 2.0 -
                       (std::abs(final_yaw[m]) + std::abs(final_yaw[m + 1])) * half_length_mm;
    NoteMargin(margins, "modules' gap", gap, 0.0, gap, "mm",
               type.name + " bay " + std::to_string(bay) + " modules " + std::to_string(m) + "/" + std::to_string(m + 1));
    if (gap >= 0.0) continue;
    Fault f;
    f.bay = bay;
    f.type = type.name;
    const BayStep* s = StepOf(report, "module_set", m + 1);
    f.step = s != nullptr ? s->number : 0;
    f.operation = s != nullptr ? s->what : "";
    f.arm = module_arm[m + 1];
    f.module = m + 1;
    f.kind = "modules_touching";
    f.value = gap;
    f.limit = 0.0;
    f.unit = "mm of gap";
    f.terms = {{"modules' along", final_y[m + 1] - y}, {"module_outline", -(width[m] + width[m + 1]) / 2.0}};
    Add(tables, f, &out);
  }
  // The strap bolts' sockets.
  for (const BayStep& s : report.steps) {
    if (s.kind != "strap_bolt" || socket == nullptr) continue;
    const std::map<std::string, std::string> inst = {{"operation", "nut" + std::to_string(s.index)},
                                                     {"arm_bay", s.arm}};
    const auto nx = draws.Terms("outcome:nut_xy", bay, inst, 0);
    const auto ny = draws.Terms("outcome:nut_xy", bay, inst, 1);
    const auto it = type.work_error_mm.find(s.number);
    const double tracking = it == type.work_error_mm.end() ? 0.0 : it->second;
    const double miss = std::hypot(Sum(nx), Sum(ny)) + tracking;
    NoteMargin(margins, "nut socket", miss, socket->value, socket->value - miss, "mm",
               type.name + " bay " + std::to_string(bay) + " nut " + std::to_string(s.index));
    if (miss <= socket->value) continue;
    Fault f;
    f.bay = bay;
    f.type = type.name;
    f.step = s.number;
    f.operation = s.what;
    f.arm = s.arm;
    f.rail = s.index;
    f.kind = "nut_socket_miss";
    f.value = miss;
    f.limit = socket->value;
    f.unit = "mm, socket to nut";
    f.terms.emplace_back("physics: the arm's work point against the plan", tracking);
    for (const auto& t : nx) f.terms.emplace_back(t.first + " (x)", t.second);
    for (const auto& t : ny) f.terms.emplace_back(t.first + " (y)", t.second);
    Add(tables, f, &out);
  }
  return out;
}

namespace {

std::map<std::string, int> ByKind(const std::vector<Fault>& faults) {
  std::map<std::string, int> out;
  for (const Fault& f : faults) ++out[f.kind];
  return out;
}

}  // namespace

namespace {

// Wall seconds since the count began, for the machine time on stderr (never in the record).
double Since(const std::chrono::steady_clock::time_point& t0) {
  return std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
}

}  // namespace

static std::string Fmt1(double v) {
  char b[32];
  std::snprintf(b, sizeof(b), "%.1f m/s", v);
  return b;
}

FaultCount CountFaults(const FaultCountOptions& options, const ModelPaths& paths) {
  const auto t0 = std::chrono::steady_clock::now();
  FaultCount out;
  out.seed = options.seed;
  out.zero = options.zero;
  out.scale = options.scale;
  out.fixed = options.fixed;
  out.command = options.command;
  std::string error;
  const std::optional<FaultTables> tables = ReadFaultTables(options.tables_dir, &error);
  if (!tables) {
    out.error = error;
    return out;
  }
  out.tables_sha256 = tables->sha256;
  std::map<std::string, double> named = options.scale;
  named.insert(options.fixed.begin(), options.fixed.end());
  for (const std::string& id : options.sensitivity_rows) named[id] = 1.0;
  for (const auto& [id, k] : named) {
    if (tables->Row(id) == nullptr) {
      out.error = "no row " + id + " in the table";
      return out;
    }
  }
  std::string name = options.layout;
  if (name.empty()) {
    const std::optional<std::string> chosen = ChosenLayout(VersionsPath(), &error);
    if (!chosen) {
      out.error = error;
      return out;
    }
    name = *chosen;
  }
  out.layout = name;
  std::vector<std::string> names = {name};
  const std::string suffix = "_m8";
  if (name.size() > suffix.size() && name.compare(name.size() - suffix.size(), suffix.size(), suffix) == 0) {
    names.push_back(name.substr(0, name.size() - suffix.size()));
  } else if (std::filesystem::exists(LayoutPath(name + suffix))) {
    names.push_back(name + suffix);
  }
  out.slots = options.slots.empty() ? LayoutSlots(LayoutPath(name)) : options.slots;
  if (out.slots.empty()) {
    out.error = name + ": its rail's slots are not in the layout (line.rail.slots or \"slots A x B\" "
                "in line.rail.source): name them with --slots";
    return out;
  }
  const CaptureRow* joint = tables->Capture("joint_along_" + out.slots);
  if (joint == nullptr) {
    out.error = "no capture joint_along_" + out.slots + " in rover_cell/faults/captures.csv";
    return out;
  }
  out.joint_capture_mm = joint->value;
  std::vector<std::unique_ptr<BayType>> loaded;
  std::vector<const BayType*> types;
  for (const std::string& n : names) {
    loaded.push_back(LoadBayType(n, paths, options.threads, &error));
    if (!loaded.back()) {
      out.error = n + ": " + error;
      return out;
    }
    types.push_back(loaded.back().get());
    std::fprintf(stderr, "count_faults: %s loaded, checked and its chains run at %.0f s\n", n.c_str(),
                 Since(t0));
    out.types.emplace_back(n, loaded.back()->modules);
    out.layout_sha256.push_back(loaded.back()->layout_sha256);
    out.plan_sha256.push_back(loaded.back()->plan_sha256);
  }
  std::vector<std::pair<int, int>> bays;  // Bay index, type index.
  int modules = 0;
  for (int b = 0; modules < options.modules || b < static_cast<int>(types.size()); ++b) {
    const int t = b % static_cast<int>(types.size());
    bays.emplace_back(b, t);
    modules += types[t]->modules;
  }
  out.bays = static_cast<int>(bays.size());
  out.modules = modules;
  const Draws draws(*tables, options.seed, options.scale, options.zero, options.fixed);
  StackHold hold;
  out.pallet_hold = options.pallet_hold.empty() ? "none" : options.pallet_hold;
  out.pallet_only = options.pallet_only;
  if (!ParsePalletHold(options.pallet_hold, &hold, &error)) {
    out.error = error;
    return out;
  }
  auto pallet_faults = [&]() {
    std::vector<Fault> f;
    if (options.pallet || options.pallet_only) {
      f = PalletFaults(types, bays, std::max(1, options.reuse), draws, hold, options.threads, &out, &error);
      std::fprintf(stderr, "count_faults: %d pallets emptied in physics at %.0f s\n", out.pallet_lives, Since(t0));
    }
    return f;
  };
  if (options.pallet_only) {
    const int reuse = std::max(1, options.reuse);
    out.reuse = reuse;
    out.bays *= reuse;
    out.modules *= reuse;
    out.faults = pallet_faults();
    if (!error.empty()) {
      out.error = error;
      return out;
    }
    out.by_kind = ByKind(out.faults);
    std::vector<std::string> holds = options.pallet_holds;
    std::vector<double> gusts = options.pallet_gusts;
    if (!holds.empty() || !gusts.empty()) {
      if (holds.empty()) holds.push_back(out.pallet_hold);
      if (gusts.empty()) gusts.push_back(-1.0);
      for (const std::string& h : holds) {
        StackHold sh;
        if (!ParsePalletHold(h, &sh, &error)) {
          out.error = error;
          return out;
        }
        for (const double g : gusts) {
          std::map<std::string, double> fixed = options.fixed;
          if (g >= 0.0) fixed["wind_gust"] = g;
          const Draws d(*tables, options.seed, options.scale, options.zero, fixed);
          FaultCount part;
          const std::vector<Fault> f = PalletFaults(types, bays, reuse, d, sh, options.threads, &part, &error);
          if (!error.empty()) {
            out.error = error;
            return out;
          }
          FaultCount::SweepRow row;
          row.hold = h;
          row.gust = g;
          row.takes = static_cast<int>(part.pallet.size());
          const int lefts[] = {37, 28, 19, 10, 5, 3, 1};
          for (const Fault& x : f) (x.kind == "pallet_fallen" ? row.fallen : row.moved) += 1;
          for (const auto& r : part.pallet) {
            row.take_turn_deg = std::max(row.take_turn_deg, r.take_turn_deg);
            for (int k = 0; k < 6; ++k) {
              if (r.left < lefts[k] && r.left >= lefts[k + 1]) row.by_left[k] += r.faults;
            }
          }
          out.sweep.push_back(row);
          std::fprintf(stderr, "count_faults: pallets with %s at %s done at %.0f s\n", h.c_str(),
                       g < 0.0 ? "drawn gusts" : Fmt1(g).c_str(), Since(t0));
        }
      }
    }
    out.ok = true;
    return out;
  }
  const std::vector<std::vector<FaultRun>> runs = RunBays(types, bays, draws, paths, options.threads);
  std::fprintf(stderr, "count_faults: %d bays' takes and rails run at %.0f s\n", out.bays, Since(t0));
  // Bay 0 of each type as planned: the grip's load without wind, for the
  // grip_slip faults' causes.
  {
    std::vector<std::pair<int, int>> zero_bays;
    for (size_t t = 0; t < types.size(); ++t) zero_bays.emplace_back(0, static_cast<int>(t));
    const Draws planned(*tables, options.seed, {}, true);
    std::vector<std::vector<FaultRun>> nominal;
    if (options.zero) {
      nominal.assign(runs.begin(), runs.begin() + static_cast<long>(types.size()));
    } else {
      nominal = RunBays(types, zero_bays, planned, paths, options.threads);
    }
    for (size_t t = 0; t < types.size(); ++t) loaded[t]->nominal = nominal[t];
    std::fprintf(stderr, "count_faults: bay 0 of each type as planned run at %.0f s\n", Since(t0));
  }
  const int reuse = std::max(1, options.reuse);
  out.reuse = reuse;
  out.bays *= reuse;
  out.modules *= reuse;
  auto all_faults = [&](const Draws& d, const std::vector<std::vector<FaultRun>>& r,
                        FaultMargins* margins = nullptr, JointFigures* joints = nullptr,
                        JointClosure* largest = nullptr, JointClosure* across = nullptr) {
    std::vector<Fault> f;
    for (int j = 0; j < reuse; ++j) {
      for (size_t b = 0; b < bays.size(); ++b) {
        const int bay = bays[b].first + j * static_cast<int>(bays.size());
        const std::vector<Fault> one =
            BayFaults(*types[bays[b].second], bay, r[b], d, out.joint_capture_mm, margins, joints, largest,
                      across);
        f.insert(f.end(), one.begin(), one.end());
      }
    }
    return f;
  };
  out.faults = all_faults(draws, runs, &out.margins, &out.joints, &out.closure, &out.closure_across);
  for (const Fault& f : out.faults) {
    if (f.kind == "run_failed") {
      out.error = "bay " + std::to_string(f.bay) + " (" + f.type + "), " + f.operation + ": " + f.cause;
      return out;
    }
  }
  {
    const std::vector<Fault> f = pallet_faults();
    if (!error.empty()) {
      out.error = error;
      return out;
    }
    out.faults.insert(out.faults.end(), f.begin(), f.end());
  }
  out.by_kind = ByKind(out.faults);
  for (size_t b = 0; b < bays.size(); ++b) {
    for (const FaultRun& run : runs[b]) {
      double gust = 0.0;
      for (const auto& [id, v] : run.physics_draws) {
        if (id == "wind_gust") gust = v;
      }
      for (const PhysicsTake& t : run.record.takes) {
        if (!t.grip.measured) continue;
        out.grips.push_back({bays[b].first, t.module, types[bays[b].second]->name,
                             std::min(t.grip.friction, 1e3), t.grip.peel, gust,
                             draws.Of("glass_wet", bays[b].first, "bay", 0) > 0.5});
      }
    }
  }
  if (options.zero) {
    for (size_t t = 0; t < types.size(); ++t) {
      out.agreement += (out.agreement.empty() ? "" : "; ") + Agreement(*types[t], runs[t]);
      out.set_down_along.push_back(SetDownAlong(*types[t], runs[t]));
    }
  }
  if (options.sensitivity && !options.zero) {
    for (const DisturbanceRow& row : tables->rows) {
      const std::string kind = row.EntersKind();
      if ((kind != "physics" && kind != "outcome") || row.spread == 0.0) continue;
      if (draws.Scale(row.id) == 0.0 || options.fixed.count(row.id)) continue;
      // A direction has no size to halve.
      if (row.id == "wind_direction") continue;
      if (!options.sensitivity_rows.empty() &&
          std::find(options.sensitivity_rows.begin(), options.sensitivity_rows.end(), row.id) ==
              options.sensitivity_rows.end()) {
        continue;
      }
      Sensitivity s;
      s.row = row.id;
      s.physics = kind == "physics";
      for (const double factor : {0.0, 0.5, 2.0}) {
        std::map<std::string, double> scale = options.scale;
        scale[row.id] = draws.Scale(row.id) * factor;
        const Draws d(*tables, options.seed, scale, false, options.fixed);
        const std::vector<Fault> f =
            s.physics ? all_faults(d, RunBays(types, bays, d, paths, options.threads))
                      : all_faults(d, runs);
        (factor == 0.0 ? s.zero : factor < 1.0 ? s.half : s.twice) = ByKind(f);
      }
      out.sensitivity.push_back(s);
      std::fprintf(stderr, "count_faults: sensitivity of %s done at %.0f s\n", row.id.c_str(), Since(t0));
    }
  }
  out.ok = true;
  return out;
}

}  // namespace cell::layout
