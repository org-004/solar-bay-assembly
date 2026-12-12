// The fault count's figures of bay 0 as planned (task 438, moved out of
// physics/fault_count.cc at its 1,000 lines): whether its runs give the
// committed physics record's set-downs and rail poses, and each module's
// set-down along the tube. See physics/fault_count.h.

#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <map>
#include <optional>
#include <regex>
#include <sstream>
#include <string>
#include <vector>

#include <nlohmann/json.hpp>

#include "layout/layout_line.h"
#include "physics/fault_count.h"
#include "physics/physics_record.h"

namespace cell::layout {
namespace {

std::string Env(const char* name, const char* fallback) {
  const char* value = std::getenv(name);
  return value != nullptr && value[0] != '\0' ? value : fallback;
}

// Equal to the record's precision (it keeps 1e-4).
bool Same(double a, double b) { return std::abs(a - b) < 5e-5; }

}  // namespace

// Whether bay 0's runs as planned give the committed record's set-downs and
// rail poses, to its precision.
std::string Agreement(const BayType& type, const std::vector<FaultRun>& runs) {
  const std::string path = Env("PHYSICS_DIR", "rover_cell/physics") + "/" + type.name + ".json";
  std::ifstream in(path);
  if (!in) return type.name + ": no committed physics record";
  std::stringstream text;
  text << in.rdbuf();
  std::string error;
  const std::optional<PhysicsRecord> committed = PhysicsRecordFromJson(text.str(), &error);
  if (!committed) return type.name + ": " + error;
  int same = 0, all = 0;
  std::string differ;
  for (const PhysicsTake& c : committed->takes) {
    ++all;
    for (const FaultRun& r : runs) {
      for (const PhysicsTake& t : r.record.takes) {
        if (t.module != c.module) continue;
        if (Same(t.set_down.offset_mm, c.set_down.offset_mm) &&
            Same(t.set_down.yaw_deg, c.set_down.yaw_deg) &&
            Same(t.set_down.along_mm, c.set_down.along_mm) &&
            Same(t.set_down.across_mm, c.set_down.across_mm)) {
          ++same;
        } else {
          differ += " module " + std::to_string(c.module);
        }
      }
    }
  }
  // The count holds a rails_held line's rails by their straps (task 428):
  // the committed record lets them go free, so their poses are not compared.
  for (const PhysicsRailSet& c :
       RailsHeld(type.layout) ? std::vector<PhysicsRailSet>{} : committed->rails) {
    ++all;
    for (const FaultRun& r : runs) {
      for (const PhysicsRailSet& t : r.record.rails) {
        if (t.rail != c.rail) continue;
        if (Same(t.pose.across_mm, c.pose.across_mm) && Same(t.pose.along_mm, c.pose.along_mm) &&
            Same(t.pose.round_deg, c.pose.round_deg) && Same(t.pose.yaw_deg, c.pose.yaw_deg)) {
          ++same;
        } else {
          differ += " rail " + std::to_string(c.rail);
        }
      }
    }
  }
  return type.name + ": " + std::to_string(same) + " of " + std::to_string(all) +
         " set-downs and rail poses equal to the committed record" +
         (differ.empty() ? "" : " (differ:" + differ + ")");
}

// Bay 0's set-down along the tube of each module as planned, and the worst.
std::string SetDownAlong(const BayType& type, const std::vector<FaultRun>& runs) {
  std::map<int, double> along;
  for (const FaultRun& r : runs) {
    for (const PhysicsTake& t : r.record.takes) along[t.module] = t.set_down.along_mm;
  }
  std::string s = type.name + ":";
  double worst = 0.0;
  for (const auto& [m, y] : along) {
    char one[48];
    std::snprintf(one, sizeof(one), " %d %+.4f", m, y);
    s += one;
    worst = std::max(worst, std::abs(y));
  }
  char end[48];
  std::snprintf(end, sizeof(end), "; worst %.4f mm", worst);
  return s + end;
}

// Moved from physics/fault_count.cc (task 499, its file at the size cap).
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

}  // namespace cell::layout
