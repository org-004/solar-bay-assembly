// A scorecard as its committed file, rover_cell/scores/<name>.json, and back. The
// text is the same for the same scorecard on every run: every double was
// rounded where it was made, and the keys keep their order. The scorecard
// test compares the committed file with what ScorecardToJson gives, and
// ScorecardFromJson reads a committed file for the versions and the reports.
#include "layout/scorecard.h"

#include <optional>
#include <string>
#include <vector>

#include <nlohmann/json.hpp>

#include "layout/gate_rules.h"

namespace cell::layout {

namespace {

using OJson = nlohmann::ordered_json;

Count MakeCount(const std::string& kind, int count) {
  Count c;
  c.kind = kind;
  c.count = count;
  return c;
}

// A gate whose limit is a rule (layout/gate_rules.json, task 453) is written
// without its limit, sense and verdict: they are made where the card is read.
OJson GateJson(const Gate& g) {
  const bool ruled = GateRuleOf(g.name) != nullptr;
  OJson e = OJson::object();
  e["name"] = g.name;
  e["figure"] = g.figure;
  if (!ruled) e["limit"] = g.limit;
  e["unit"] = g.unit;
  if (!ruled) {
    e["holds"] = g.holds;
    e["pass"] = g.pass;
  }
  e["basis"] = g.basis;
  return e;
}

// A card written before task 453 holds every gate's limit and verdict: they
// are read, and a ruled gate's are then made from its rule as for any card.
Gate GateOf(const nlohmann::json& e) {
  Gate g;
  g.name = e.at("name").get<std::string>();
  g.figure = e.at("figure").get<double>();
  if (e.contains("limit")) g.limit = e.at("limit").get<double>();
  g.unit = e.at("unit").get<std::string>();
  if (e.contains("holds")) g.holds = e.at("holds").get<std::string>();
  if (e.contains("pass")) g.pass = e.at("pass").get<bool>();
  g.basis = e.at("basis").get<std::string>();
  if (!ApplyGateRule(&g) && !e.contains("limit")) g.pass = false;  // no limit and no rule: it fails
  return g;
}

OJson TorqueJson(const ArmTorque& t) {
  OJson e = OJson::object();
  e["arm"] = t.arm;
  e["model"] = t.model;
  e["gated"] = t.gated;
  if (!t.gated) {
    e["why"] = t.why;
    return e;
  }
  e["ratio"] = t.ratio;
  e["limit"] = t.limit;
  e["axis"] = t.axis;
  e["step"] = t.step;
  e["bay"] = t.bay;
  e["segment"] = t.segment;
  e["segments"] = t.segments;
  if (t.leg_segments > 0) {  // Time-optimal legs (task 268); absent otherwise.
    e["leg_ratio"] = t.leg_ratio;
    e["leg_limit"] = t.leg_limit;
    e["leg_axis"] = t.leg_axis;
    e["leg_step"] = t.leg_step;
    e["leg_bay"] = t.leg_bay;
    e["leg_segments"] = t.leg_segments;
  }
  return e;
}

ArmTorque TorqueOf(const nlohmann::json& e) {
  ArmTorque t;
  t.arm = e.at("arm").get<std::string>();
  t.model = e.at("model").get<std::string>();
  t.gated = e.at("gated").get<bool>();
  if (!t.gated) {
    t.why = e.at("why").get<std::string>();
    return t;
  }
  t.ratio = e.at("ratio").get<double>();
  t.limit = e.value("limit", 1.0);  // Cards before task 220: 1.0.
  t.axis = e.at("axis").get<std::string>();
  t.step = e.at("step").get<int>();
  t.bay = e.at("bay").get<int>();
  t.segment = e.at("segment").get<std::string>();
  t.segments = e.at("segments").get<int>();
  if (e.contains("leg_segments")) {
    t.leg_ratio = e.at("leg_ratio").get<double>();
    t.leg_exact = t.leg_ratio;
    t.leg_limit = e.at("leg_limit").get<double>();
    t.leg_axis = e.at("leg_axis").get<std::string>();
    t.leg_step = e.at("leg_step").get<int>();
    t.leg_bay = e.at("leg_bay").get<int>();
    t.leg_segments = e.at("leg_segments").get<int>();
  }
  return t;
}

OJson MeasureJson(const Measure& m) {
  OJson e = OJson::object();
  e["name"] = m.name;
  e["rank"] = m.rank;
  e["value"] = m.value ? OJson(*m.value) : OJson(nullptr);
  e["unit"] = m.unit;
  e["better"] = m.better;
  e["known"] = m.known;
  e["basis"] = m.basis;
  return e;
}

Measure MeasureOf(const nlohmann::json& e) {
  Measure m;
  m.name = e.at("name").get<std::string>();
  m.rank = e.at("rank").get<std::string>();
  if (!e.at("value").is_null()) m.value = e.at("value").get<double>();
  m.unit = e.at("unit").get<std::string>();
  m.better = e.at("better").get<std::string>();
  m.known = e.at("known").get<std::string>();
  m.basis = e.at("basis").get<std::string>();
  return m;
}

OJson ProcessJson(const ProcessSeconds& p) {
  OJson e = OJson::object();
  e["bay"] = p.bay;
  e["span_s"] = p.span_s;
  e["pass_links"] = p.pass_links;
  e["all_s"] = p.all_s;
  e["all_assumed_s"] = p.all_assumed_s;
  e["all_backed_s"] = p.all_backed_s;
  e["critical_s"] = p.critical_s;
  e["critical_assumed_s"] = p.critical_assumed_s;
  e["critical_backed_s"] = p.critical_backed_s;
  OJson kinds = OJson::array();
  for (const ProcessKind& k : p.kinds) {
    OJson x = OJson::object();
    x["kind"] = k.kind;
    x["basis"] = k.basis;
    x["class"] = k.backed ? "backed" : "assumed";
    x["all_s"] = k.all_s;
    x["critical_s"] = k.critical_s;
    kinds.push_back(x);
  }
  e["kinds"] = kinds;
  return e;
}

ProcessSeconds ProcessOf(const nlohmann::json& e) {
  ProcessSeconds p;
  p.bay = e.at("bay").get<int>();
  p.span_s = e.at("span_s").get<double>();
  p.pass_links = e.at("pass_links").get<int>();
  p.all_s = e.at("all_s").get<double>();
  p.all_assumed_s = e.at("all_assumed_s").get<double>();
  p.all_backed_s = e.at("all_backed_s").get<double>();
  p.critical_s = e.at("critical_s").get<double>();
  p.critical_assumed_s = e.at("critical_assumed_s").get<double>();
  p.critical_backed_s = e.at("critical_backed_s").get<double>();
  for (const nlohmann::json& x : e.at("kinds")) {
    ProcessKind k;
    k.kind = x.at("kind").get<std::string>();
    k.basis = x.at("basis").get<std::string>();
    k.backed = x.at("class").get<std::string>() == "backed";
    k.all_s = x.at("all_s").get<double>();
    k.critical_s = x.at("critical_s").get<double>();
    p.kinds.push_back(k);
  }
  return p;
}

}  // namespace

std::string ScorecardToJson(const Scorecard& card) {
  OJson j = OJson::object();
  j["layout"] = card.layout;
  j["layout_sha256"] = card.layout_sha256;
  j["plan_sha256"] = card.plan_sha256;
  j["rates_sha256"] = card.rates_sha256;
  if (!card.physics_sha256.empty()) j["physics_sha256"] = card.physics_sha256;
  OJson measures = OJson::array();
  for (const Measure& m : card.measures) measures.push_back(MeasureJson(m));
  j["measures"] = measures;
  OJson figures = OJson::array();
  for (const Figure& f : card.figures) {
    OJson e = OJson::object();
    e["name"] = f.name;
    e["value"] = f.value ? OJson(*f.value) : OJson(nullptr);
    e["unit"] = f.unit;
    e["known"] = f.known;
    e["basis"] = f.basis;
    figures.push_back(e);
  }
  j["figures"] = figures;
  if (card.mix) {
    const Mix& x = *card.mix;
    OJson mix = OJson::object();
    mix["layout_m8"] = x.layout_m8;
    mix["layout_m8_sha256"] = x.layout_m8_sha256;
    mix["plan_m8_sha256"] = x.plan_m8_sha256;
    mix["bound_sha256"] = x.bound_sha256;
    mix["bound_m8_sha256"] = x.bound_m8_sha256;
    if (!x.plan_mix_sha256.empty()) mix["plan_mix_sha256"] = x.plan_mix_sha256;
    mix["cycle_s_m9"] = x.cycle_s_m9;
    mix["cycle_s_m8"] = x.cycle_s_m8;
    mix["bound_s_m9"] = x.bound_s_m9 ? OJson(*x.bound_s_m9) : OJson(nullptr);
    mix["bound_s_m8"] = x.bound_s_m8 ? OJson(*x.bound_s_m8) : OJson(nullptr);
    OJson list = OJson::array();
    for (const Measure& m : x.measures) list.push_back(MeasureJson(m));
    mix["measures"] = list;
    if (x.process_m8) mix["process_m8"] = ProcessJson(*x.process_m8);
    if (x.torque_m8) mix["torque_m8"] = GateJson(*x.torque_m8);
    j["mix"] = mix;
  }
  if (card.process) j["process"] = ProcessJson(*card.process);
  OJson gates = OJson::array();
  for (const Gate& g : card.gates) gates.push_back(GateJson(g));
  j["gates"] = gates;
  if (!card.torque.empty()) {
    OJson torque = OJson::array();
    for (const ArmTorque& t : card.torque) torque.push_back(TorqueJson(t));
    j["torque"] = torque;
  }
  const std::pair<const char*, const std::vector<Count>*> lists[] = {
      {"part_count", &card.part_count}, {"driven_axes", &card.driven_axes}};
  for (const auto& [key, counts] : lists) {
    OJson list = OJson::array();
    for (const Count& c : *counts) {
      OJson e = OJson::object();
      e["kind"] = c.kind;
      e["count"] = c.count;
      list.push_back(e);
    }
    j[key] = list;
  }
  OJson transit = OJson::array();
  for (const MassPart& p : card.mass_in_transit) {
    OJson e = OJson::object();
    e["component"] = p.component;
    e["name"] = p.name;
    e["mass_kg"] = p.mass_kg;
    transit.push_back(e);
  }
  j["mass_in_transit"] = transit;
  OJson left = OJson::array();
  for (const MassLeftOut& p : card.mass_left_out) {
    OJson e = OJson::object();
    e["component"] = p.part.component;
    e["name"] = p.part.name;
    e["mass_kg"] = p.part.mass_kg;
    e["why"] = p.why;
    left.push_back(e);
  }
  j["mass_left_out"] = left;
  if (!card.cell_mass.empty()) {
    OJson rows = OJson::array();
    for (const CellMassPart& p : card.cell_mass) {
      OJson e = OJson::object();
      e["platform"] = p.platform;
      e["category"] = p.category;
      e["item"] = p.item;
      e["qty"] = p.qty;
      e["unit_kg"] = p.unit_kg;
      e["kg"] = p.kg;
      e["basis"] = p.basis;
      rows.push_back(e);
    }
    j["cell_mass"] = rows;
  }
  OJson ops = OJson::array();
  for (const OperationCount& o : card.operations) {
    OJson e = OJson::object();
    e["kind"] = o.kind;
    e["count"] = o.count;
    e["rate"] = o.rate;
    e["basis"] = o.basis;
    e["expected"] = o.expected;
    ops.push_back(e);
  }
  j["operations"] = ops;
  return j.dump(2) + "\n";
}

std::optional<Scorecard> ScorecardFromJson(const std::string& text,
                                           std::string* error) {
  try {
    const nlohmann::json j = nlohmann::json::parse(text);
    Scorecard card;
    card.layout = j.at("layout").get<std::string>();
    card.layout_sha256 = j.at("layout_sha256").get<std::string>();
    card.plan_sha256 = j.at("plan_sha256").get<std::string>();
    card.rates_sha256 = j.at("rates_sha256").get<std::string>();
    if (j.contains("physics_sha256")) {
      card.physics_sha256 = j.at("physics_sha256").get<std::string>();
    }
    for (const nlohmann::json& e : j.at("measures")) card.measures.push_back(MeasureOf(e));
    if (j.contains("figures")) {
      for (const nlohmann::json& e : j.at("figures")) {
        Figure f;
        f.name = e.at("name").get<std::string>();
        if (!e.at("value").is_null()) f.value = e.at("value").get<double>();
        f.unit = e.at("unit").get<std::string>();
        f.known = e.at("known").get<std::string>();
        f.basis = e.at("basis").get<std::string>();
        card.figures.push_back(f);
      }
    }
    if (j.contains("mix")) {
      const nlohmann::json& x = j.at("mix");
      Mix mix;
      mix.layout_m8 = x.at("layout_m8").get<std::string>();
      mix.layout_m8_sha256 = x.at("layout_m8_sha256").get<std::string>();
      mix.plan_m8_sha256 = x.at("plan_m8_sha256").get<std::string>();
      mix.bound_sha256 = x.at("bound_sha256").get<std::string>();
      mix.bound_m8_sha256 = x.at("bound_m8_sha256").get<std::string>();
      if (x.contains("plan_mix_sha256")) {
        mix.plan_mix_sha256 = x.at("plan_mix_sha256").get<std::string>();
      }
      mix.cycle_s_m9 = x.at("cycle_s_m9").get<double>();
      mix.cycle_s_m8 = x.at("cycle_s_m8").get<double>();
      if (!x.at("bound_s_m9").is_null()) mix.bound_s_m9 = x.at("bound_s_m9").get<double>();
      if (!x.at("bound_s_m8").is_null()) mix.bound_s_m8 = x.at("bound_s_m8").get<double>();
      for (const nlohmann::json& e : x.at("measures")) mix.measures.push_back(MeasureOf(e));
      if (x.contains("process_m8")) mix.process_m8 = ProcessOf(x.at("process_m8"));
      if (x.contains("torque_m8")) mix.torque_m8 = GateOf(x.at("torque_m8"));
      card.mix = mix;
    }
    if (j.contains("process")) card.process = ProcessOf(j.at("process"));
    card.pass = true;
    for (const nlohmann::json& e : j.at("gates")) {
      card.gates.push_back(GateOf(e));
      card.pass = card.pass && card.gates.back().pass;
    }
    if (j.contains("torque")) {
      for (const nlohmann::json& e : j.at("torque")) card.torque.push_back(TorqueOf(e));
    }
    for (const nlohmann::json& e : j.at("part_count")) {
      card.part_count.push_back(
          MakeCount(e.at("kind").get<std::string>(), e.at("count").get<int>()));
    }
    for (const nlohmann::json& e : j.at("driven_axes")) {
      card.driven_axes.push_back(
          MakeCount(e.at("kind").get<std::string>(), e.at("count").get<int>()));
    }
    for (const nlohmann::json& e : j.at("mass_in_transit")) {
      card.mass_in_transit.push_back({e.at("component").get<std::string>(),
                                      e.at("name").get<std::string>(),
                                      e.at("mass_kg").get<double>()});
    }
    for (const nlohmann::json& e : j.at("mass_left_out")) {
      MassLeftOut p;
      p.part = {e.at("component").get<std::string>(),
                e.at("name").get<std::string>(), e.at("mass_kg").get<double>()};
      p.why = e.at("why").get<std::string>();
      card.mass_left_out.push_back(p);
    }
    if (j.contains("cell_mass")) {
      for (const nlohmann::json& e : j.at("cell_mass")) {
        CellMassPart p;
        p.platform = e.at("platform").get<std::string>();
        p.category = e.at("category").get<std::string>();
        p.item = e.at("item").get<std::string>();
        p.qty = e.at("qty").get<int>();
        p.unit_kg = e.at("unit_kg").get<double>();
        p.kg = e.at("kg").get<double>();
        p.basis = e.at("basis").get<std::string>();
        card.cell_mass.push_back(p);
      }
    }
    for (const nlohmann::json& e : j.at("operations")) {
      OperationCount o;
      o.kind = e.at("kind").get<std::string>();
      o.count = e.at("count").get<int>();
      o.rate = e.at("rate").get<double>();
      o.basis = e.at("basis").get<std::string>();
      o.expected = e.at("expected").get<double>();
      card.operations.push_back(o);
    }
    return card;
  } catch (const nlohmann::json::exception& e) {
    *error = std::string("not a scorecard: ") + e.what();
    return std::nullopt;
  }
}

}  // namespace cell::layout
