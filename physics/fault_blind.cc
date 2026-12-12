// The rivet and nut arms without their own looks (task 499). See
// physics/fault_blind.h.

#include "physics/fault_blind.h"

#include <algorithm>
#include <cmath>
#include <cstdarg>
#include <cstdio>
#include <map>
#include <set>
#include <string>
#include <utility>
#include <vector>

namespace cell::layout {
namespace {

std::string Fmt(const char* format, ...) {
  char buf[512];
  va_list args;
  va_start(args, format);
  std::vsnprintf(buf, sizeof buf, format, args);
  va_end(args);
  return buf;
}

// The look's own rows of each outcome (its camera, its hand-eye, its
// camera-to-tool drift, what it sees of the part and the move after it).
const std::set<std::string>& LookRows() {
  static const std::set<std::string> rows = {
      "kr210_trueness", "kr210_fit",        "rivet_hand_eye", "rivet_arm_error", "rivet_trueness",
      "rivet_fit",      "rivet_slot_edges", "rivet_thermal",  "nut_hand_eye",    "nut_arm_error",
      "nut_trueness",   "nut_fit",          "nut_thermal",    "rail_hand_eye",   "rail_trueness",
      "rail_fit",       "rail_thermal"};
  return rows;
}

// A row's id without the count's suffix (" (rail 3)").
std::string Id(const std::string& term) { return term.substr(0, term.find(' ')); }

void Keep(const BlindTerms& from, bool look, BlindTerms* to, double factor = 1.0) {
  for (const auto& [id, v] : from) {
    if (IsLookRow(Id(id)) == look) to->emplace_back(id, factor * v);
  }
}

// One entry of a stack's table: a row, its share, the axes it enters.
struct StackRow {
  std::string id;
  double factor = 1.0;
  bool across = true, along = true;  // Nut: vertical, along.
};

double Sigma(const DisturbanceRow& r) {
  if (r.distribution == "normal") return r.spread / 3.0;
  if (r.distribution == "uniform") return r.spread / std::sqrt(3.0);
  return 0.0;
}

}  // namespace

bool ParseSkipLooks(const std::string& text, std::set<std::string>* out) {
  out->clear();
  if (text == "both") {
    *out = {"rivet", "nut"};
    return true;
  }
  size_t start = 0;
  while (start <= text.size()) {
    const size_t comma = text.find(',', start);
    const std::string k =
        text.substr(start, comma == std::string::npos ? std::string::npos : comma - start);
    if (k != "rivet" && k != "nut") return false;
    out->insert(k);
    if (comma == std::string::npos) break;
    start = comma + 1;
  }
  return !out->empty();
}

bool AddBlindRows(const std::string& dir, FaultTables* tables, std::string* error) {
  const std::optional<FaultTables> blind = ReadFaultTables(dir, error, "blind.csv");
  if (!blind) return false;
  for (const DisturbanceRow& r : blind->rows) {
    if (tables->Row(r.id) != nullptr) {
      *error = dir + "/blind.csv, row " + r.id + ": already a row of disturbances.csv";
      return false;
    }
    tables->rows.push_back(r);
  }
  return true;
}

bool IsLookRow(const std::string& id) { return LookRows().count(id) > 0; }

BlindTerms RivetBlindTerms(const Draws& draws, int bay,
                           const std::map<std::string, std::string>& rinst, const BlindHole& h,
                           int axis) {
  BlindTerms t;
  const bool along = axis == 1;
  t.emplace_back(along ? "physics: module set-down along" : "physics: module set-down across",
                 h.set_mm[axis]);
  if (h.set[axis] != nullptr) Keep(*h.set[axis], false, &t);
  t.emplace_back("physics: module set-down yaw x hole",
                 along ? h.xh_mm * h.yaw_rad : -h.yh_mm * h.yaw_rad);
  if (along) {
    if (h.rows != nullptr) Keep(*h.rows, false, &t, h.row_share);
    if (h.edge != nullptr) Keep(*h.edge, false, &t);
  } else {
    for (const auto& x : draws.Terms("outcome:rivet_blind_across", bay, rinst, 0)) t.push_back(x);
    t.emplace_back("passage across: half the hole's offset from its slot",
                   -0.5 * h.hole_to_slot_mm);
  }
  Keep(draws.Terms("outcome:rivet_xy", bay, rinst, axis), false, &t);
  for (const auto& x : draws.Terms("outcome:rivet_blind", bay, rinst, axis)) t.push_back(x);
  return t;
}

BlindTerms NutBlindTerms(const Draws& draws, int bay,
                         const std::map<std::string, std::string>& inst,
                         const BlindTerms& rail_y_terms, int axis) {
  BlindTerms t;
  for (const auto& [id, v] : rail_y_terms) {
    const std::string row = Id(id);
    if (row == "rail_slot" || row.rfind("tube_", 0) == 0)
      continue;  // The rail arm's aim: the hole as L1 saw it.
    if (axis == 1 && id.rfind("physics:", 0) == 0) t.emplace_back(id, v);
    if (id.rfind("physics:", 0) != 0 && IsLookRow(row) == (axis == 0)) t.emplace_back(id, v);
  }
  Keep(draws.Terms("outcome:nut_xy", bay, inst, axis), false, &t);
  for (const auto& x : draws.Terms("outcome:nut_blind", bay, inst, axis)) t.push_back(x);
  return t;
}

std::string BlindStackText(const FaultTables& tables, const std::set<std::string>& skip) {
  struct Stack {
    std::string kind, room, axis0;
    std::vector<StackRow> rows;
    std::string physics;
  };
  const std::vector<Stack> stacks = {
      {"rivet",
       "rivet_tip",
       "across",
       {{"module_hole_rows", 0.5, false, true},
        {"module_hole_edge", 1.0, false, true},
        {"module_hole_span", 1.0, true, false},
        {"kr210_repeatability"},
        {"kr210_approach"},
        {"kr210_compliance"},
        {"kr210_crosstalk"},
        {"rivet_repeatability"},
        {"rivet_in_nose"},
        {"rivet_float_return"},
        {"rivet_compliance"},
        {"rivet_crosstalk"},
        {"rivet_blind_registration"},
        {"rivet_blind_thermal"},
        {"rivet_blind_delta"}},
       "physics' set-down and yaw, half the hole's offset from its slot across (the module look's rows in it), "
       "and a finish hole's move to the tip's entry"},
      {"nut",
       "nut_socket",
       "vertical",
       {{"rail_repeatability", 1.0, false, true},
        {"rail_arm_error", 1.0, false, true},
        {"rail_in_gripper", 1.0, false, true},
        {"rail_compliance", 1.0, false, true},
        {"rail_crosstalk", 1.0, false, true},
        {"rail_hand_eye", 1.0, true, false},
        {"rail_trueness", 1.0, true, false},
        {"rail_fit", 1.0, true, false},
        {"rail_thermal", 1.0, true, false},
        {"nut_repeatability"},
        {"nut_blind_bolt"},
        {"nut_blind_web_hole"},
        {"nut_blind_registration"},
        {"nut_blind_thermal"}},
       "physics' rail against its hold, along"},
  };
  std::string s =
      "\nthe stacks without their looks (task 499, physics/fault_blind.h): each row's spread (3 sigma, "
      "or a uniform's half-width) times its share, its sigma on each axis\n";
  for (const Stack& k : stacks) {
    if (!skip.count(k.kind)) continue;
    const CaptureRow* room = tables.Capture(k.room);
    double var[2] = {0.0, 0.0};
    std::string worst;
    double worst_sigma = 0.0, worst_var = 0.0;
    s += Fmt("  %s look skipped: the %s against %s %.2f mm\n", k.kind.c_str(),
             k.kind == "rivet" ? "tip" : "socket", k.room.c_str(),
             room != nullptr ? room->value : 0.0);
    s += Fmt("    %-26s %-9s %-8s %7s %6s %8s %8s\n", "row", "basis", "dist", "spread", "share",
             ("sd " + k.axis0).c_str(), "sd along");
    for (const StackRow& r : k.rows) {
      const DisturbanceRow* row = tables.Row(r.id);
      if (row == nullptr) {
        s += Fmt("    %-26s not in the tables\n", r.id.c_str());
        continue;
      }
      const double sd = r.factor * Sigma(*row);
      if (r.across) var[0] += sd * sd;
      if (r.along) var[1] += sd * sd;
      if (sd > worst_sigma) {
        worst_sigma = sd;
        worst_var = sd * sd * ((r.across ? 1 : 0) + (r.along ? 1 : 0));
        worst = r.id;
      }
      s += Fmt("    %-26s %-9s %-8s %7.3f %6.2f %8s %8s\n", r.id.c_str(), row->basis.c_str(),
               row->distribution.c_str(), row->spread, r.factor,
               r.across ? Fmt("%.3f", sd).c_str() : "-", r.along ? Fmt("%.3f", sd).c_str() : "-");
    }
    const double r99 = std::sqrt(std::log(100.0) * (var[0] + var[1]));
    s += Fmt(
        "    the table's rows: sd %s %.3f, along %.3f mm; 99 %% of tips within %.3f mm (Rayleigh on the mean "
        "variance) against %.2f: margin %.3f mm\n",
        k.axis0.c_str(), std::sqrt(var[0]), std::sqrt(var[1]), r99,
        room != nullptr ? room->value : 0.0, (room != nullptr ? room->value : 0.0) - r99);
    s += Fmt("    tightest term: %s, sd %.3f mm, %.0f %% of the stack's variance\n", worst.c_str(),
             worst_sigma, 100.0 * worst_var / std::max(1e-12, var[0] + var[1]));
    s += "    and from the count itself: " + k.physics + "\n";
  }
  return s;
}

}  // namespace cell::layout
