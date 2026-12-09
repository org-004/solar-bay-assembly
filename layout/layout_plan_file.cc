// The plan as a file (layout/layout_plan.h): PlanToJson, PlanFromJson and the
// SHA-256 of a layout's file that a plan names.

#include "layout/layout_plan_data.h"

#include <cstdarg>
#include <cstdint>
#include <cstdio>
#include <fstream>
#include <stdexcept>
#include <string>
#include <vector>

#include <nlohmann/json.hpp>

namespace cell::layout {

// ------------------------------------------------------------------- json

namespace {

std::string Fmt(const char* format, ...) __attribute__((format(printf, 1, 2)));
std::string Fmt(const char* format, ...) {
  char buffer[1024];
  va_list args;
  va_start(args, format);
  std::vsnprintf(buffer, sizeof(buffer), format, args);
  va_end(args);
  return buffer;
}

// A configuration's number, a time and a figure, each in its fixed form.
std::string G9(double x) { return Fmt("%.9g", x); }
std::string F6(double x) { return Fmt("%.6f", x); }
std::string Fig(double x) { return Fmt("%.15g", x); }
std::string Q(const std::string& s) { return nlohmann::json(s).dump(); }
std::string B(bool b) { return b ? "true" : "false"; }

std::string Ints(const std::vector<int>& v) {
  std::string s = "[";
  for (size_t i = 0; i < v.size(); ++i) {
    if (i > 0) s += ",";
    s += std::to_string(v[i]);
  }
  return s + "]";
}

std::string ConfigText(const Config& c) {
  std::string s = "[";
  for (int j = 0; j < 7; ++j) {
    if (j > 0) s += ",";
    s += G9(c[j]);
  }
  return s + "]";
}

// A list of lines as a JSON array, one element on each line.
std::string Lines(const std::vector<std::string>& lines) {
  if (lines.empty()) return "[]";
  std::string s = "[\n";
  for (size_t i = 0; i < lines.size(); ++i) {
    s += lines[i];
    s += i + 1 < lines.size() ? ",\n" : "\n";
  }
  return s + "]";
}

std::string SegmentText(const Segment& g) {
  std::string s = "{\"kind\":" + Q(g.kind) + ",\"step\":" + std::to_string(g.step) +
                  ",\"t0\":" + F6(g.t0) + ",\"t1\":" + F6(g.t1) +
                  ",\"tool\":" + Q(g.tool) + ",\"held\":" + Q(g.held) +
                  ",\"from\":" + Q(g.from) + ",\"to\":" + Q(g.to) +
                  ",\"found\":" + B(g.found) +
                  ",\"budget\":" + std::to_string(g.budget) +
                  ",\"queries\":" + std::to_string(g.queries) +
                  ",\"planned_s\":" + F6(g.planned_s) +
                  (g.speed_scale != 1.0 ? ",\"speed_scale\":" + F6(g.speed_scale) : std::string()) +
                  (g.rounding != 0.0 ? ",\"rounding\":" + F6(g.rounding) : std::string()) +
                  ",\"model_s\":" + F6(g.model_s) +
                  ",\"seed\":" + std::to_string(g.seed) +
                  ",\"built\":{\"rails\":" + Ints(g.built.rails) +
                  ",\"modules\":" + Ints(g.built.modules) +
                  ",\"on_pallets\":" + std::to_string(g.built.on_pallets) + "}" +
                  ",\"reason\":" + Q(g.reason) + ",\"path\":[";
  for (size_t i = 0; i < g.path.size(); ++i) {
    if (i > 0) s += ",";
    s += ConfigText(g.path[i]);
  }
  s += "]";
  if (!g.path_speed.empty()) {  // A time-optimal move's (task 240); absent otherwise.
    s += ",\"path_speed\":[";
    for (size_t i = 0; i < g.path_speed.size(); ++i) s += (i > 0 ? "," : "") + F6(g.path_speed[i]);
    s += "]";
  }
  return s + "}";
}

// A plan's retreat figures, only when they are not the approach's: a plan of
// a layout without retreat_legs is written as before they were figures.
std::string RetreatText(const PlanFigures& f) {
  if (f.retreat_speed == f.leg_speed && f.retreat_accel == f.leg_accel) return "";
  return ",\"retreat_speed\":" + Fig(f.retreat_speed) +
         ",\"retreat_accel\":" + Fig(f.retreat_accel);
}

std::string FiguresText(const PlanFigures& f) {
  return "{\"clearance_m\":" + Fig(f.clearance_m) +
         ",\"joint_margin_deg\":" + Fig(f.joint_margin_deg) +
         ",\"plan_pad_m\":" + Fig(f.plan_pad_m) +
         ",\"to_full_speed_s\":" + Fig(f.to_full_speed_s) +
         ",\"jerk_rise_s\":" + Fig(f.jerk_rise_s) +
         ",\"settle_s\":" + Fig(f.settle_s) +
         ",\"leg_speed\":" + Fig(f.leg_speed) +
         ",\"leg_accel\":" + Fig(f.leg_accel) +
         RetreatText(f) +
         ",\"max_deviation\":" + Fig(f.max_deviation) +
         ",\"edge_resolution\":" + Fig(f.edge_resolution) +
         ",\"shorten_tries\":" + std::to_string(f.shorten_tries) +
         // Only when not 1: a plan of a layout without path_tries is
         // written as before it was a figure.
         (f.path_tries == 1 ? std::string()
                            : ",\"path_tries\":" + std::to_string(f.path_tries)) +
         ",\"budgets\":" + Ints(f.budgets) +
         ",\"seed\":" + std::to_string(f.seed) +
         ",\"sample_s\":" + Fig(f.sample_s) + "}";
}

using nlohmann::json;

template <typename T>
T Get(const json& j, const char* key) {
  return j.at(key).get<T>();
}

Config ConfigFrom(const json& j) {
  if (!j.is_array() || j.size() != 7) {
    throw std::runtime_error("a configuration has not seven numbers: " + j.dump());
  }
  Config c{};
  for (int k = 0; k < 7; ++k) c[k] = j[k].get<double>();
  return c;
}

Segment SegmentFrom(const json& j) {
  Segment g;
  g.kind = Get<std::string>(j, "kind");
  g.step = Get<int>(j, "step");
  g.t0 = Get<double>(j, "t0");
  g.t1 = Get<double>(j, "t1");
  g.tool = Get<std::string>(j, "tool");
  g.held = Get<std::string>(j, "held");
  g.from = Get<std::string>(j, "from");
  g.to = Get<std::string>(j, "to");
  g.found = Get<bool>(j, "found");
  g.budget = Get<int>(j, "budget");
  g.queries = Get<std::int64_t>(j, "queries");
  g.planned_s = Get<double>(j, "planned_s");
  if (j.contains("speed_scale")) {  // A move's own (run 187); 1 when absent.
    g.speed_scale = Get<double>(j, "speed_scale");
    if (!(g.speed_scale > 0.0 && g.speed_scale <= 1.0)) {
      throw std::runtime_error("a segment's speed_scale is not in (0, 1]");
    }
  }
  if (j.contains("rounding")) {  // A move's own (layout/layout_rounding.h); 0 when absent.
    g.rounding = Get<double>(j, "rounding");
    if (!(g.rounding > 0.0 && g.rounding <= kMaxMoveRounding)) {
      throw std::runtime_error("a segment's rounding is not in (0, " + std::to_string(kMaxMoveRounding) + "]");
    }
  }
  g.model_s = Get<double>(j, "model_s");
  g.seed = Get<std::uint32_t>(j, "seed");
  const json& b = j.at("built");
  g.built.rails = Get<std::vector<int>>(b, "rails");
  g.built.modules = Get<std::vector<int>>(b, "modules");
  g.built.on_pallets = Get<int>(b, "on_pallets");
  g.reason = Get<std::string>(j, "reason");
  for (const json& c : j.at("path")) g.path.push_back(ConfigFrom(c));
  if (j.contains("path_speed")) g.path_speed = Get<std::vector<double>>(j, "path_speed");
  return g;
}

}  // namespace

std::string PlanToJson(const Plan& plan) {
  // A plan of one bay is written as it was before plans had bays.
  const bool bays = plan.bays > 1;
  auto bay = [&](int b) { return bays ? ",\"bay\":" + std::to_string(b) : std::string(); };
  std::string s = "{\n";
  s += "\"layout\": " + Q(plan.layout) + ",\n";
  s += "\"layout_sha256\": " + Q(plan.layout_sha256) + ",\n";
  s += "\"complete\": " + B(plan.complete) + ",\n";
  s += "\"bay_planned_s\": " + F6(plan.bay_planned_s) + ",\n";
  s += "\"bay_model_s\": " + F6(plan.bay_model_s) + ",\n";
  if (bays) s += "\"bays\": " + std::to_string(plan.bays) + ",\n";
  if (!plan.bay_modules.empty()) {
    // A mixed run (run 206): each bay's count and the twin of the other count.
    std::string counts;
    for (int m : plan.bay_modules) counts += (counts.empty() ? "" : ",") + std::to_string(m);
    s += "\"bay_modules\": [" + counts + "],\n";
    s += "\"twin\": " + Q(plan.twin) + ",\n";
    s += "\"twin_sha256\": " + Q(plan.twin_sha256) + ",\n";
  }
  s += "\"figures\": " + FiguresText(plan.figures) + ",\n";
  std::vector<std::string> lines;
  for (const BayEvent& e : plan.events) {
    // A transfer's stages (staged work only, so other plans read as before).
    const std::string stages =
        e.kind == "transfer" ? ",\"from_stage\":" + std::to_string(e.from_stage) +
                                   ",\"to_stage\":" + std::to_string(e.to_stage)
                             : std::string();
    lines.push_back("{\"kind\":" + Q(e.kind) + ",\"step\":" + std::to_string(e.step) +
                    ",\"t0\":" + F6(e.t0) + ",\"t1\":" + F6(e.t1) + bay(e.bay) + stages +
                    "}");
  }
  s += "\"events\": " + Lines(lines) + ",\n";
  lines.clear();
  for (const StepTime& t : plan.steps) {
    lines.push_back("{\"number\":" + std::to_string(t.number) + ",\"what\":" +
                    Q(t.what) + ",\"arm\":" + Q(t.arm) + ",\"start\":" +
                    F6(t.start) + ",\"end\":" + F6(t.end) + bay(t.bay) + "}");
  }
  s += "\"steps\": " + Lines(lines) + ",\n";
  lines.clear();
  for (const PhaseTime& p : plan.phases) {
    lines.push_back("{\"name\":" + Q(p.name) + ",\"planned_s\":" + F6(p.planned_s) +
                    ",\"model_s\":" + F6(p.model_s) + bay(p.bay) + "}");
  }
  s += "\"phases\": " + Lines(lines) + ",\n";
  lines.clear();
  for (const ArmPlan& a : plan.arms) {
    std::vector<std::string> segments;
    for (const Segment& g : a.segments) segments.push_back(SegmentText(g));
    lines.push_back("{\"name\":" + Q(a.name) + ",\"segments\":" + Lines(segments) +
                    "}");
  }
  s += "\"arms\": " + Lines(lines) + "\n}\n";
  return s;
}

std::optional<Plan> PlanFromJson(const std::string& text, std::string* error) {
  try {
    const json j = json::parse(text);
    Plan p;
    p.layout = Get<std::string>(j, "layout");
    p.layout_sha256 = Get<std::string>(j, "layout_sha256");
    p.complete = Get<bool>(j, "complete");
    p.bay_planned_s = Get<double>(j, "bay_planned_s");
    p.bay_model_s = Get<double>(j, "bay_model_s");
    // A plan without bays is one bay, bay 0.
    p.bays = j.contains("bays") ? Get<int>(j, "bays") : 1;
    if (j.contains("bay_modules")) {
      for (const json& m : j.at("bay_modules")) p.bay_modules.push_back(m.get<int>());
      p.twin = Get<std::string>(j, "twin");
      p.twin_sha256 = Get<std::string>(j, "twin_sha256");
    }
    auto bay = [](const json& e) { return e.contains("bay") ? Get<int>(e, "bay") : 0; };
    const json& f = j.at("figures");
    p.figures.clearance_m = Get<double>(f, "clearance_m");
    p.figures.joint_margin_deg = Get<double>(f, "joint_margin_deg");
    // Plans written before the pad was a figure were planned without one.
    p.figures.plan_pad_m = f.contains("plan_pad_m") ? Get<double>(f, "plan_pad_m") : 0.0;
    p.figures.to_full_speed_s = Get<double>(f, "to_full_speed_s");
    p.figures.jerk_rise_s = Get<double>(f, "jerk_rise_s");
    p.figures.settle_s = Get<double>(f, "settle_s");
    p.figures.leg_speed = Get<double>(f, "leg_speed");
    p.figures.leg_accel = Get<double>(f, "leg_accel");
    // Plans without retreat figures time a retreat as an approach.
    p.figures.retreat_speed =
        f.contains("retreat_speed") ? Get<double>(f, "retreat_speed") : p.figures.leg_speed;
    p.figures.retreat_accel =
        f.contains("retreat_accel") ? Get<double>(f, "retreat_accel") : p.figures.leg_accel;
    p.figures.max_deviation = Get<double>(f, "max_deviation");
    p.figures.edge_resolution = Get<double>(f, "edge_resolution");
    p.figures.shorten_tries = Get<int>(f, "shorten_tries");
    p.figures.path_tries = f.contains("path_tries") ? Get<int>(f, "path_tries") : 1;
    p.figures.budgets = Get<std::vector<int>>(f, "budgets");
    p.figures.seed = Get<std::uint32_t>(f, "seed");
    p.figures.sample_s = Get<double>(f, "sample_s");
    for (const json& e : j.at("events")) {
      BayEvent b;
      b.kind = Get<std::string>(e, "kind");
      b.step = Get<int>(e, "step");
      b.t0 = Get<double>(e, "t0");
      b.t1 = Get<double>(e, "t1");
      b.bay = bay(e);
      if (e.contains("from_stage")) b.from_stage = Get<int>(e, "from_stage");
      if (e.contains("to_stage")) b.to_stage = Get<int>(e, "to_stage");
      p.events.push_back(b);
    }
    for (const json& e : j.at("steps")) {
      StepTime t;
      t.number = Get<int>(e, "number");
      t.what = Get<std::string>(e, "what");
      t.arm = Get<std::string>(e, "arm");
      t.start = Get<double>(e, "start");
      t.end = Get<double>(e, "end");
      t.bay = bay(e);
      p.steps.push_back(t);
    }
    for (const json& e : j.at("phases")) {
      PhaseTime t;
      t.name = Get<std::string>(e, "name");
      t.planned_s = Get<double>(e, "planned_s");
      t.model_s = Get<double>(e, "model_s");
      t.bay = bay(e);
      p.phases.push_back(t);
    }
    for (const json& a : j.at("arms")) {
      ArmPlan ap;
      ap.name = Get<std::string>(a, "name");
      for (const json& g : a.at("segments")) ap.segments.push_back(SegmentFrom(g));
      p.arms.push_back(std::move(ap));
    }
    return p;
  } catch (const std::exception& e) {
    if (error) *error = std::string("the plan cannot be read: ") + e.what();
    return std::nullopt;
  }
}

}  // namespace cell::layout
