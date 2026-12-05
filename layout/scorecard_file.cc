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

namespace cell::layout {

namespace {

using OJson = nlohmann::ordered_json;

Count MakeCount(const std::string& kind, int count) {
  Count c;
  c.kind = kind;
  c.count = count;
  return c;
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
    mix["cycle_s_m9"] = x.cycle_s_m9;
    mix["cycle_s_m8"] = x.cycle_s_m8;
    mix["bound_s_m9"] = x.bound_s_m9 ? OJson(*x.bound_s_m9) : OJson(nullptr);
    mix["bound_s_m8"] = x.bound_s_m8 ? OJson(*x.bound_s_m8) : OJson(nullptr);
    OJson list = OJson::array();
    for (const Measure& m : x.measures) list.push_back(MeasureJson(m));
    mix["measures"] = list;
    j["mix"] = mix;
  }
  OJson gates = OJson::array();
  for (const Gate& g : card.gates) {
    OJson e = OJson::object();
    e["name"] = g.name;
    e["figure"] = g.figure;
    e["limit"] = g.limit;
    e["unit"] = g.unit;
    e["holds"] = g.holds;
    e["pass"] = g.pass;
    e["basis"] = g.basis;
    gates.push_back(e);
  }
  j["gates"] = gates;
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
      mix.cycle_s_m9 = x.at("cycle_s_m9").get<double>();
      mix.cycle_s_m8 = x.at("cycle_s_m8").get<double>();
      if (!x.at("bound_s_m9").is_null()) mix.bound_s_m9 = x.at("bound_s_m9").get<double>();
      if (!x.at("bound_s_m8").is_null()) mix.bound_s_m8 = x.at("bound_s_m8").get<double>();
      for (const nlohmann::json& e : x.at("measures")) mix.measures.push_back(MeasureOf(e));
      card.mix = mix;
    }
    card.pass = true;
    for (const nlohmann::json& e : j.at("gates")) {
      Gate g;
      g.name = e.at("name").get<std::string>();
      g.figure = e.at("figure").get<double>();
      g.limit = e.at("limit").get<double>();
      g.unit = e.at("unit").get<std::string>();
      g.holds = e.at("holds").get<std::string>();
      g.pass = e.at("pass").get<bool>();
      g.basis = e.at("basis").get<std::string>();
      card.pass = card.pass && g.pass;
      card.gates.push_back(g);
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
