// The fault count's pallets (task 487): each module pallet emptied in physics
// by the count's own takes, module by module and pallet after pallet, under
// each take's gust. See physics/pallet_stack.h and physics/fault_count.h,
// PalletFaults.

#include <algorithm>
#include <atomic>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <map>
#include <numbers>
#include <sstream>
#include <string>
#include <thread>
#include <utility>
#include <vector>

#include "physics/fault_count.h"
#include "physics/pallet_stack.h"

namespace cell::layout {
namespace {

constexpr double kDeg = std::numbers::pi / 180.0;

// The pallet whose module_take points hold take k; by the layout's order of
// points when no pallet lists them.
int PalletOfTake(const Layout& layout, int k) {
  int first = 0;
  for (size_t p = 0; p < layout.pallets.size(); ++p) {
    const Pallet& pl = layout.pallets[p];
    if (!pl.points.empty()) {
      if (std::find(pl.points.begin(), pl.points.end(), k) != pl.points.end())
        return static_cast<int>(p);
    } else if (k >= first && k < first + pl.modules) {
      return static_cast<int>(p);
    }
    first += pl.modules;
  }
  return -1;
}

double PlanStart(const Plan& plan, int take) {
  const std::string what = "take module " + std::to_string(take);
  for (const StepTime& s : plan.steps) {
    if (s.bay == 0 && s.what == what) return s.start;
  }
  return 1e9 + take;
}

// The plate's rating (task 490): LONGi asks a support of at least 660 kg,
// 6.5 kN, for its modules stood at 75 deg (task 411's row P3); the dock's
// plate is sized to it (ours).
constexpr double kPlateRatingKn = 6.5;

}  // namespace

StackHold LayoutHold(const Pallet& p) {
  StackHold h;
  if (!p.dock) return h;
  h.back_tilt_deg = p.dock->lean_deg;
  h.backstop = p.dock->plate_m > 0.0;
  if (h.backstop) h.backstop_m = p.dock->plate_m;
  char b[96];
  std::snprintf(b, sizeof b, h.backstop ? "backstop:%g,plate:%g" : "tilt:%g", p.dock->lean_deg,
                p.dock->plate_m);
  h.name = b;
  return h;
}

std::string LayoutHoldText(const Layout& layout) {
  std::string s = "layout (";
  for (size_t p = 0; p < layout.pallets.size(); ++p) {
    s += (p ? "; pallet " : "pallet ") + std::to_string(p) + " " +
         LayoutHold(layout.pallets[p]).name;
  }
  return s + ")";
}

bool ParsePalletHold(const std::string& spec, StackHold* hold, std::string* error) {
  *hold = StackHold();
  hold->name = spec.empty() ? "none" : spec;
  if (spec.empty() || spec == "none") return true;
  if (spec == "layout") {  // Task 490: each pallet's own dock.
    hold->from_layout = true;
    return true;
  }
  std::stringstream list(spec);
  std::string item;
  while (std::getline(list, item, ',')) {
    const size_t colon = item.find(':');
    const std::string key = item.substr(0, colon);
    char* end = nullptr;
    const double v = colon == std::string::npos ? 0.0 : std::strtod(item.c_str() + colon + 1, &end);
    if (colon == std::string::npos || end == nullptr || *end != '\0') {
      *error = "pallet hold " + item + ": want backstop:DEG, tilt:DEG, plate:M or screen:K";
      return false;
    }
    if (key == "backstop") {
      hold->backstop = true;
      hold->back_tilt_deg = v;
    } else if (key == "tilt") {
      hold->back_tilt_deg = v;
    } else if (key == "plate") {
      hold->backstop_m = v;
    } else if (key == "turn") {
      hold->turn_deg = v;
    } else if (key == "screen") {
      hold->screen = v;
    } else {
      *error =
          "pallet hold " + item + ": want backstop:DEG, tilt:DEG, plate:M, screen:K or turn:DEG";
      return false;
    }
  }
  return true;
}

std::vector<Fault> PalletFaults(const std::vector<const BayType*>& types,
                                const std::vector<std::pair<int, int>>& bays, int reuse,
                                const Draws& draws, const StackHold& hold, int threads,
                                FaultCount* out, std::string* error) {
  const FaultTables& tables = draws.tables();
  // Each pallet place's takes over the count, in order: bay after bay, and
  // in a bay as the plan takes them.
  struct Use {
    int bay;
    const BayType* type;
    int take;
    std::string arm;
  };
  std::map<int, std::vector<Use>> by_pallet;
  for (int j = 0; j < reuse; ++j) {
    for (const auto& [b, t] : bays) {
      const BayType& type = *types[t];
      std::vector<int> order = type.takes;
      std::stable_sort(order.begin(), order.end(), [&](int x, int y) {
        return PlanStart(type.plan, x) < PlanStart(type.plan, y);
      });
      for (const int k : order) {
        const int p = PalletOfTake(type.layout, k);
        if (p < 0) continue;
        const BayStep* step = nullptr;
        for (const BayStep& s : type.world->report.steps) {
          if (s.kind == "module_take" && s.index == k) step = &s;
        }
        by_pallet[p].push_back(
            {b + j * static_cast<int>(bays.size()), &type, k, step ? step->arm : ""});
      }
    }
  }
  // Lives: a full pallet for every `modules` takes.
  struct Life {
    int pallet, life;
    std::vector<Use> uses;
    StackOptions options;
    std::vector<StackTake> takes;
    StackResult result;
  };
  std::vector<Life> lives;
  for (const auto& [p, uses] : by_pallet) {
    const Pallet& pl = types.front()->layout.pallets.at(p);
    if (pl.stands != "on_long_edge") continue;
    for (size_t i = 0, life = 0; i < uses.size(); i += pl.modules, ++life) {
      Life l;
      l.pallet = p;
      l.life = static_cast<int>(life);
      l.uses.assign(uses.begin() + i, uses.begin() + std::min(uses.size(), i + pl.modules));
      StackOptions& o = l.options;
      o.modules = pl.modules;
      o.pitch = pl.pitch;
      o.hold = hold.from_layout ? LayoutHold(pl) : hold;
      const std::string inst = "stack:" + std::to_string(p) + ":" + std::to_string(life);
      // The stack as the opened pallet holds it: its lean and the deck's tilt
      // are the rows' real draws (the take's look corrects the take, not the stack).
      const int bay0 = l.uses.front().bay;
      o.lean = draws.Real("module_lean", bay0, inst, 0) * kDeg;
      o.tilt_x = draws.Real("pallet_tilt", bay0, inst, 0) * kDeg;
      o.tilt_y = draws.Real("pallet_tilt", bay0, inst, 1) * kDeg;
      o.frame_friction = CaptureOr(tables, "pallet_frame_friction", o.frame_friction);
      o.tray_friction = CaptureOr(tables, "pallet_tray_friction", o.tray_friction);
      o.cp_windward = CaptureOr(tables, "pallet_cp_windward", o.cp_windward);
      o.cp_leeward = CaptureOr(tables, "pallet_cp_leeward", o.cp_leeward);
      o.height_factor = CaptureOr(tables, "pallet_wind_height_factor", o.height_factor);
      o.stand_s = CaptureOr(tables, "pallet_stand_s", o.stand_s);
      o.lean_deg = CaptureOr(tables, "pallet_take_turn", o.lean_deg);
      o.slide_m = 1e-3 * CaptureOr(tables, "pallet_take_slide", 1e3 * o.slide_m);
      for (const Use& u : l.uses) {
        StackTake t;
        t.bay = u.bay;
        t.type = u.type->name;
        t.module = u.take;
        const std::string op = "take" + std::to_string(u.take);
        t.gust_10m = draws.Of("wind_gust", u.bay, op, 0);
        const double world = draws.Of("wind_direction", u.bay, op, 0) * kDeg;
        t.azimuth = world - (pl.yaw_deg + hold.turn_deg) * kDeg;
        l.takes.push_back(t);
      }
      lives.push_back(std::move(l));
    }
  }
  std::atomic<size_t> next{0};
  auto work = [&]() {
    for (size_t i = next++; i < lives.size(); i = next++)
      lives[i].result = RunPalletStack(lives[i].options, lives[i].takes);
  };
  std::vector<std::thread> pool;
  for (int t = 1; t < std::max(1, std::min<int>(threads, static_cast<int>(lives.size()))); ++t)
    pool.emplace_back(work);
  work();
  for (std::thread& t : pool) t.join();
  std::vector<Fault> faults;
  out->pallet_lives = static_cast<int>(lives.size());
  for (const Life& l : lives) {
    if (!l.result.ok) {
      *error = "pallet " + std::to_string(l.pallet) + " life " + std::to_string(l.life) + ": " +
               l.result.error;
      return {};
    }
    std::vector<int> per_take(l.takes.size(), 0);
    for (const StackFault& f : l.result.faults) {
      const Use& u = l.uses.at(f.take);
      Fault x;
      x.bay = u.bay;
      x.type = u.type->name;
      x.kind = f.fallen ? "pallet_fallen" : "pallet_moved";
      x.operation = "module_take " + std::to_string(u.take) + " (pallet " +
                    std::to_string(l.pallet) + " life " + std::to_string(l.life) + ", slot " +
                    std::to_string(f.slot) + ", " + std::to_string(f.left) + " left)";
      x.arm = u.arm;
      x.module = u.take;
      x.value = f.turn_deg;
      x.limit = f.fallen ? l.options.fall_deg : l.options.lean_deg;
      x.unit = "deg";
      // The cause: the take's retreat, else the gust it stood in, else the stack's own lean.
      if (f.after_take) {
        x.terms = {{"physics: the take", 1.0}};
      } else if (f.gust_10m > 0.0) {
        x.terms = {{"wind_gust", f.gust_10m}};
      } else {
        x.terms = {{"module_lean (the opened stack's)", l.options.lean / kDeg}};
      }
      ++per_take[f.take];
      const FaultKindRow* k = tables.Kind(x.kind);
      if (k == nullptr || k->status != "counted") continue;
      x.outcome = k->outcome;
      x.cause = x.terms.front().first;
      faults.push_back(x);
    }
    const int n = l.options.modules;
    for (size_t i = 0; i < l.takes.size(); ++i) {
      FaultCount::PalletRow row;
      row.bay = l.takes[i].bay;
      row.type = l.takes[i].type;
      row.module = l.takes[i].module;
      row.pallet = l.pallet;
      row.life = l.life;
      row.left = n - static_cast<int>(i);
      row.gust = l.takes[i].gust_10m;
      row.faults = per_take[i];
      row.worst_turn_deg = l.result.worst_turn_deg.at(i);
      row.take_turn_deg = l.result.take_turn_deg.at(i);
      out->pallet.push_back(row);
      if (i == 0 && l.options.hold.backstop) {  // Task 490: the plate's load against its rating.
        NoteMargin(&out->margins, "pallet_plate", 1e-3 * l.result.plate_n, kPlateRatingKn,
                   kPlateRatingKn - 1e-3 * l.result.plate_n, "kN",
                   "pallet " + std::to_string(l.pallet) + " life " + std::to_string(l.life) +
                       " (the most over its life, 0.05 s means)");
      }
      if (row.faults == 0) {
        NoteMargin(&out->margins, "pallet_turn", row.worst_turn_deg, l.options.lean_deg,
                   l.options.lean_deg - row.worst_turn_deg, "deg",
                   "bay " + std::to_string(row.bay) + " " + row.type + " take " +
                       std::to_string(row.module) + " pallet " + std::to_string(row.pallet) + ", " +
                       std::to_string(row.left) + " left");
      }
    }
  }
  return faults;
}

bool PalletSweep(const FaultCountOptions& options, const FaultTables& tables,
                 const std::vector<const BayType*>& types,
                 const std::vector<std::pair<int, int>>& bays, int reuse, FaultCount* out,
                 std::string* error) {
  std::vector<std::string> holds = options.pallet_holds;
  std::vector<double> gusts = options.pallet_gusts;
  if (!holds.empty() || !gusts.empty()) {
    if (holds.empty())
      holds.push_back(options.pallet_hold.empty() ? "layout" : options.pallet_hold);
    if (gusts.empty()) gusts.push_back(-1.0);
    for (const std::string& h : holds) {
      StackHold sh;
      if (!ParsePalletHold(h, &sh, error)) return false;
      for (const double g : gusts) {
        std::map<std::string, double> fixed = options.fixed;
        if (g >= 0.0) fixed["wind_gust"] = g;
        const Draws d(tables, options.seed, options.scale, options.zero, fixed);
        FaultCount part;
        const std::vector<Fault> f =
            PalletFaults(types, bays, reuse, d, sh, options.threads, &part, error);
        if (!error->empty()) return false;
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
        out->sweep.push_back(row);
        std::fprintf(stderr, "count_faults: pallets with %s at %.1f m/s (below 0: drawn) done\n",
                     h.c_str(), g);
      }
    }
  }
  return true;
}

std::vector<Fault> CountPallets(const FaultCountOptions& options, const Draws& draws,
                                const std::vector<const BayType*>& types,
                                const std::vector<std::pair<int, int>>& bays, FaultCount* out,
                                std::string* error) {
  StackHold hold;
  out->pallet_only = options.pallet_only;
  if (!ParsePalletHold(options.pallet_hold, &hold, error)) return {};
  out->pallet_hold = hold.from_layout ? LayoutHoldText(types.front()->layout) : hold.name;
  std::vector<Fault> f = PalletFaults(types, bays, std::max(1, options.reuse), draws, hold,
                                      options.threads, out, error);
  std::fprintf(stderr, "count_faults: %d pallets emptied in physics\n", out->pallet_lives);
  return f;
}

FaultCount PalletsOnly(const FaultCountOptions& options, const FaultTables& tables,
                       const std::vector<const BayType*>& types,
                       const std::vector<std::pair<int, int>>& bays,
                       const std::vector<Fault>& pallet, std::string error, FaultCount out) {
  if (!error.empty()) {
    out.error = error;
    return out;
  }
  out.reuse = std::max(1, options.reuse);
  out.bays *= out.reuse;
  out.modules *= out.reuse;
  out.faults = pallet;
  out.by_kind.clear();
  for (const Fault& f : out.faults) ++out.by_kind[f.kind];
  out.ok = PalletSweep(options, tables, types, bays, out.reuse, &out, &error);
  out.error = error;
  return out;
}

}  // namespace cell::layout
