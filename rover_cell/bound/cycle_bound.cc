// cycle_bound: prints the lower bound on cycle_s of rover_cell/bound/bound.md
// for a parameter file, each term and the binding one.
//
//   bazel run --config=opt //rover_cell/bound:cycle_bound -- rover_cell/bound/v25.json
//       [--stations GROUP=N[,N...]] [--sensitivity] [--levers]
//
// A relative path is read from the workspace when run by `bazel run`.
// --stations GROUP=1,2,3,4 prints the bound for each number of stations of
// that group, one line each (every stage reached by all N). --sensitivity
// prints, for each time parameter halved (and each group's stations
// doubled), the bound and its change. --levers prints the bound under each
// of the levers of bound.md ("Levers"): one stage fewer, one more station of
// the group that locates, that group following the tube, a module gripper
// that holds two.
// Exit 0 printed; 1 a parameter file that cannot be read; 2 usage.

#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <exception>
#include <fstream>
#include <functional>
#include <map>
#include <sstream>
#include <string>
#include <utility>
#include <vector>

#include "rover_cell/bound/bound.h"
#include "rover_cell/bound/line_bound.h"

namespace {

int Usage() {
  std::fprintf(stderr,
               "usage: cycle_bound PARAMS.json [--stations GROUP=N[,N...]] [--sensitivity] "
               "[--levers]\n");
  return 2;
}

void PrintFull(const bound::Params& p, const bound::Result& r) {
  std::printf("# lower bound on cycle_s: %s, %d bays\n", p.name.c_str(), p.bays);
  std::string topp;
  for (const auto& [group, on] : p.leg_time_optimal) topp += on ? " " + group : "";
  if (!topp.empty()) std::printf("legs floored bang-bang (leg_time_optimal):%s\n", topp.c_str());
  std::printf("work floor a bay, per kind (s):");
  for (const std::string& k : bound::KindNames()) std::printf(" %s %.3f", k.c_str(), r.work_s.at(k));
  std::printf("\nexchange share (first_in %.3f + last_out %.3f + %d x between %.3f) / %d = %.3f s\n",
              p.first_in_s, p.last_out_s, p.bays - 1, p.between_s, p.bays, r.exchange_s);
  std::printf("%-20s %10s %10s  %s\n", "term", "window_s", "cycle_s", "made of");
  for (const bound::Term& t : r.terms) {
    if (t.window) {
      std::printf("%-20s %10.3f %10.3f  %s\n", t.name.c_str(), t.window_s, t.cycle_s,
                  t.detail.c_str());
    } else {
      std::printf("%-20s %10s %10.3f  %s\n", t.name.c_str(), "-", t.cycle_s, t.detail.c_str());
    }
  }
  for (const bound::StageResult& s : r.stages) {
    const bound::Term& b = s.binding;
    std::printf("stage %-3s window %8.3f  %-18s head %.3f (%s) + work %.3f + moves %.3f"
                " + tail %.3f (%s)\n",
                s.name.c_str(), s.window_s, b.name.c_str(), b.head_s, b.head_by.c_str(), b.work_s,
                b.moves_s, b.tail_s, b.tail_by.c_str());
  }
  if (!r.stages.empty()) {
    // The stage term split as run 107 split the plan: the rover (exchange
    // and transfers), each binding group's own work and moves, and the
    // waits on other groups before (head) and after (tail).
    std::map<std::string, double> split;
    split["rover: exchange share"] = r.exchange_s;
    split["rover: transfers"] = (static_cast<double>(p.stages.size()) - 1) * p.transfer_s;
    for (const bound::StageResult& s : r.stages) {
      const bound::Term& b = s.binding;
      const std::string own = b.name.substr(b.name.find(':') + 1);
      split["work of " + own] += b.work_s;
      split["moves of " + own] += b.moves_s;
      split["before, by " + b.head_by] += b.head_s;
      split["after, by " + b.tail_by] += b.tail_s;
    }
    double sum = 0.0;
    std::printf("split of the stage term (s):");
    for (const auto& [name, v] : split) {
      if (v == 0.0) continue;
      std::printf(" [%s %.3f]", name.c_str(), v);
      sum += v;
    }
    std::printf(" = %.3f\n", sum);
  }
  std::printf("steady interval (bays -> infinity) %.3f s\n", r.interval_s);
  std::printf("bound_s %.3f\n", r.bound_s);
  std::printf("binding %s\n", r.binding.c_str());
  if (p.reference_cycle_s > 0) {
    std::printf("beside: planned cycle_s %.3f, the plan less the bound %.3f", p.reference_cycle_s,
                p.reference_cycle_s - r.bound_s);
    if (p.reference_bound_s > 0) {
      std::printf("; bound without stages and moves %.3f (gap %.3f)", p.reference_bound_s,
                  p.reference_cycle_s - p.reference_bound_s);
    }
    std::printf("\n");
  }
}

// The levers of bound.md: each changes the parameters as a layout with it
// would, every other figure kept.
void PrintLevers(const bound::Params& p, const bound::Result& base) {
  const std::string pins = p.kinds.at("locate").station;
  std::printf("\n# levers, from bound_s %.3f\n%-44s %10s %10s  %s\n", base.bound_s, "lever",
              "bound_s", "change_s", "binding");
  auto row = [&](const std::string& name, const bound::Params& q) {
    const bound::Result r = bound::Compute(q);
    std::printf("%-44s %10.3f %10.3f  %s\n", name.c_str(), r.bound_s, r.bound_s - base.bound_s,
                r.binding.c_str());
  };
  if (p.stages.size() > 1) {
    // One stage fewer: two neighbouring stages made one, reached by the
    // stations that reach both; the merge that gives the lowest bound.
    double best = 1e300;
    bound::Params kept;
    std::string which;
    for (size_t s = 0; s + 1 < p.stages.size(); ++s) {
      bound::Params q = p;
      bound::Stage& a = q.stages[s];
      const bound::Stage& b = p.stages[s + 1];
      a.name += "+" + b.name;
      a.rails.insert(a.rails.end(), b.rails.begin(), b.rails.end());
      a.modules.insert(a.modules.end(), b.modules.begin(), b.modules.end());
      a.holes.insert(a.holes.end(), b.holes.begin(), b.holes.end());
      for (auto& [g, n] : a.reach) n = std::min(n, b.reach.at(g));
      q.stages.erase(q.stages.begin() + static_cast<long>(s) + 1);
      const double v = bound::Compute(q).bound_s;
      if (v < best) {
        best = v;
        kept = q;
        which = a.name;
      }
    }
    row("one stage fewer (stages " + which + " as one)", kept);
  }
  {
    bound::Params q = p;
    q.stations[pins] += 1;
    for (bound::Stage& s : q.stages) s.reach[pins] += 1;
    row("one more station of " + pins, q);
  }
  {
    bound::Params q = p;
    q.follows[pins] = true;
    row(pins + " follow the tube (a longer track)", q);
  }
  {
    bound::Params q = p;
    q.modules_held = 2;
    row("a module gripper that holds two", q);
  }
}

}  // namespace

// A line's floor (line_bound.h): its figures, bay 0's stops and the binding chain.
void PrintLine(const bound::LineParams& p) {
  const bound::LineResult r = bound::ComputeLine(p);
  std::printf("# lower bound on cycle_s: %s, a line of %zu stops, %d bays\n", p.name.c_str(),
              p.stops.size(), p.bays);
  std::printf("visit floors (approach + process + retreat, s):");
  for (const auto& [kind, v] : r.visit_s) std::printf(" %s %.3f", kind.c_str(), v);
  std::printf("\nround trips (set's work end to the next approach, s):");
  for (const auto& [arm, v] : r.round_trip_s) std::printf(" %s %.3f", arm.c_str(), v);
  std::printf("\nbay 0's stops (arrival to departure, s):");
  for (const double v : r.stop_s) std::printf(" %.3f", v);
  std::printf("\nindex %.3f s; one bay %.3f s; interval %.3f s; span %.3f s\n", p.index_s,
              r.one_bay_s, r.interval_s, r.span_s);
  std::printf("binding chain by category (s):");
  for (const auto& [cat, v] : r.by_category) std::printf(" %s %.3f", cat.c_str(), v);
  // The chain, one line a stop (or an exchange): its seconds by category.
  std::printf("\nbinding chain, by stop:\n");
  std::string where;
  std::map<std::string, double> sums;
  auto flush = [&] {
    if (where.empty()) return;
    double total = 0;
    std::string parts;
    for (const auto& [cat, v] : sums) {
      total += v;
      char buf[64];
      std::snprintf(buf, sizeof(buf), " %s %.3f", cat.c_str(), v);
      if (v > 0) parts += buf;
    }
    std::printf("  %-18s %8.3f  %s\n", where.c_str(), total, parts.c_str());
    sums.clear();
  };
  for (const bound::LinePiece& piece : r.chain) {
    // "bay B stop S ..." or "bay B ...".
    const size_t stop = piece.what.find(" stop ");
    const std::string at = stop == std::string::npos
                               ? piece.what.substr(0, piece.what.find(' ', 4))
                               : piece.what.substr(0, piece.what.find(' ', stop + 6));
    if (at != where) flush();
    where = at;
    sums[piece.category] += piece.s;
  }
  flush();
  std::printf("bound_s %.3f (span / %d bays)", r.bound_s, p.bays);
  if (p.reference_cycle_s > 0) {
    std::printf("; planned cycle_s %.3f, %.3f above (x%.3f)", p.reference_cycle_s,
                p.reference_cycle_s - r.bound_s, p.reference_cycle_s / r.bound_s);
  }
  std::printf("\n");
}

int main(int argc, char** argv) {
  if (argc < 2) return Usage();
  std::string path = argv[1];
  std::string sweep;
  bool sensitivity = false;
  bool levers = false;
  for (int i = 2; i < argc; ++i) {
    const std::string a = argv[i];
    if (a == "--sensitivity") {
      sensitivity = true;
    } else if (a == "--levers") {
      levers = true;
    } else if (a == "--stations" && i + 1 < argc) {
      sweep = argv[++i];
    } else {
      return Usage();
    }
  }
  const char* ws = std::getenv("BUILD_WORKSPACE_DIRECTORY");
  if (!path.empty() && path[0] != '/' && ws != nullptr) path = std::string(ws) + "/" + path;
  try {
    // A line's file (line_bound.h, run 291): its own floor; no sweeps.
    std::ifstream in(path);
    std::stringstream text;
    text << in.rdbuf();
    if (bound::IsLineFile(text.str())) {
      if (sensitivity || levers || !sweep.empty()) return Usage();
      PrintLine(bound::ParseLineParams(text.str()));
      return 0;
    }
  } catch (const std::exception& e) {
    std::fprintf(stderr, "cycle_bound: %s\n", e.what());
    return 1;
  }
  bound::Params p;
  try {
    p = bound::ReadParams(path);
  } catch (const std::exception& e) {
    std::fprintf(stderr, "cycle_bound: %s\n", e.what());
    return 1;
  }
  const bound::Result base = bound::Compute(p);
  PrintFull(p, base);

  if (!sweep.empty()) {
    const size_t eq = sweep.find('=');
    if (eq == std::string::npos || p.stations.count(sweep.substr(0, eq)) == 0) return Usage();
    const std::string group = sweep.substr(0, eq);
    std::printf("\n# sweep: stations of %s\n%-8s %10s %10s  %s\n", group.c_str(), "stations",
                "bound_s", "interval", "binding");
    size_t from = eq + 1;
    while (from <= sweep.size()) {
      const size_t comma = std::min(sweep.find(',', from), sweep.size());
      const std::string item = sweep.substr(from, comma - from);
      char* end = nullptr;
      const long parsed = std::strtol(item.c_str(), &end, 10);
      if (item.empty() || *end != '\0' || parsed < 1 || parsed > 1000) return Usage();
      const int n = static_cast<int>(parsed);
      bound::Params q = p;
      q.stations[group] = n;
      for (bound::Stage& s : q.stages) s.reach[group] = n;
      const bound::Result r = bound::Compute(q);
      std::printf("%-8d %10.3f %10.3f  %s\n", n, r.bound_s, r.interval_s, r.binding.c_str());
      from = comma + 1;
    }
  }

  if (sensitivity) {
    std::vector<std::pair<std::string, std::function<void(bound::Params&)>>> knobs;
    auto half = [&](const std::string& name, std::function<double&(bound::Params&)> f) {
      knobs.emplace_back(name + " halved", [f](bound::Params& q) { f(q) /= 2; });
    };
    half("settle_s", [](bound::Params& q) -> double& { return q.settle_s; });
    half("leg_speed", [](bound::Params& q) -> double& { return q.leg_speed; });
    half("leg_accel", [](bound::Params& q) -> double& { return q.leg_accel; });
    half("retreat_speed", [](bound::Params& q) -> double& { return q.retreat_speed; });
    half("retreat_accel", [](bound::Params& q) -> double& { return q.retreat_accel; });
    half("first_in_s", [](bound::Params& q) -> double& { return q.first_in_s; });
    half("between_s", [](bound::Params& q) -> double& { return q.between_s; });
    half("last_out_s", [](bound::Params& q) -> double& { return q.last_out_s; });
    for (const std::string& k : bound::KindNames()) {
      half(k + ".process_s", [k](bound::Params& q) -> double& { return q.kinds[k].process_s; });
      if (k == "pin" || k == "swage") continue;  // No legs of their own.
      half(k + ".approach_m", [k](bound::Params& q) -> double& { return q.kinds[k].approach_m; });
      half(k + ".retreat_m", [k](bound::Params& q) -> double& { return q.kinds[k].retreat_m; });
    }
    for (const auto& [g, n] : p.stations) {
      const std::string group = g;
      knobs.emplace_back("stations " + group + " doubled", [group](bound::Params& q) {
        q.stations[group] *= 2;
        for (bound::Stage& s : q.stages) s.reach[group] *= 2;
      });
    }
    struct Row {
      std::string name;
      double bound_s, change_s;
      std::string binding;
    };
    std::vector<Row> rows;
    for (const auto& [name, apply] : knobs) {
      bound::Params q = p;
      apply(q);
      const bound::Result r = bound::Compute(q);
      rows.push_back({name, r.bound_s, r.bound_s - base.bound_s, r.binding});
    }
    std::stable_sort(rows.begin(), rows.end(), [](const Row& a, const Row& b) {
      return std::fabs(a.change_s) > std::fabs(b.change_s);
    });
    std::printf("\n# sensitivity: one parameter at a time, from bound_s %.3f\n%-28s %10s %10s  %s\n",
                base.bound_s, "parameter", "bound_s", "change_s", "binding");
    for (const Row& r : rows) {
      std::printf("%-28s %10.3f %10.3f  %s\n", r.name.c_str(), r.bound_s, r.change_s,
                  r.binding.c_str());
    }
  }
  if (levers) PrintLevers(p, base);
  return 0;
}
