// The gates' rules from layout/gate_rules.json, compiled in (layout/BUILD.bazel
// genrule gate_rules_inc). See layout/gate_rules.h.
#include "layout/gate_rules.h"

#include <cstdio>
#include <cstdlib>
#include <map>

#include <nlohmann/json.hpp>

namespace cell::layout {
namespace {

constexpr char kRulesJson[] =
#include "layout/gate_rules.inc"
    ;

const std::map<std::string, GateRule>& Rules() {
  static const std::map<std::string, GateRule>* rules = [] {
    auto* out = new std::map<std::string, GateRule>();
    const nlohmann::json j = nlohmann::json::parse(kRulesJson);
    for (const auto& [name, r] : j.at("gates").items()) {
      GateRule g;
      g.name = name;
      g.holds = r.at("holds").get<std::string>();
      g.limit = r.at("limit").get<double>();
      g.rule = r.at("rule").get<std::string>();
      if (g.holds != "<=" && g.holds != "<" && g.holds != ">=") {
        std::fprintf(stderr, "layout/gate_rules.json: %s holds \"%s\"\n", name.c_str(),
                     g.holds.c_str());
        std::abort();
      }
      (*out)[name] = g;
    }
    return out;
  }();
  return *rules;
}

}  // namespace

const GateRule* GateRuleOf(const std::string& name) {
  const auto it = Rules().find(name);
  return it == Rules().end() ? nullptr : &it->second;
}

bool Holds(const GateRule& rule, double figure) {
  if (rule.holds == "<") return figure < rule.limit;
  if (rule.holds == ">=") return figure >= rule.limit;
  return figure <= rule.limit;
}

bool ApplyGateRule(Gate* g) {
  const GateRule* rule = GateRuleOf(g->name);
  if (rule == nullptr) return false;
  g->limit = rule->limit;
  g->holds = rule->holds;
  g->pass = Holds(*rule, g->figure);
  return true;
}

void ApplyGateRules(Scorecard* card) {
  card->pass = true;
  for (Gate& g : card->gates) {
    ApplyGateRule(&g);
    card->pass = card->pass && g.pass;
  }
}

}  // namespace cell::layout
