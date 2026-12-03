// cycle_bound: prints the lower bound on cycle_s of rover_cell/bound/bound.md
// for a parameter file, each term and the binding one.
//
//   bazel run --config=opt //rover_cell/bound:cycle_bound -- rover_cell/bound/v25.json
//       [--stations GROUP=N[,N...]] [--sensitivity]
//
// A relative path is read from the workspace when run by `bazel run`.
// --stations GROUP=1,2,3,4 prints the bound for each number of stations of
// that group, one line each. --sensitivity prints, for each time parameter
// halved (and each group's stations doubled), the bound and its change.
// Exit 0 printed; 1 a parameter file that cannot be read; 2 usage.

#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <exception>
#include <functional>
#include <string>
#include <utility>
#include <vector>

#include "rover_cell/bound/bound.h"

namespace {

int Usage() {
  std::fprintf(stderr,
               "usage: cycle_bound PARAMS.json [--stations GROUP=N[,N...]] [--sensitivity]\n");
  return 2;
}

void PrintFull(const bound::Params& p, const bound::Result& r) {
  std::printf("# lower bound on cycle_s: %s, %d bays\n", p.name.c_str(), p.bays);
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
  std::printf("steady interval (bays -> infinity) %.3f s\n", r.interval_s);
  std::printf("bound_s %.3f\n", r.bound_s);
  std::printf("binding %s\n", r.binding.c_str());
}

}  // namespace

int main(int argc, char** argv) {
  if (argc < 2) return Usage();
  std::string path = argv[1];
  std::string sweep;
  bool sensitivity = false;
  for (int i = 2; i < argc; ++i) {
    const std::string a = argv[i];
    if (a == "--sensitivity") {
      sensitivity = true;
    } else if (a == "--stations" && i + 1 < argc) {
      sweep = argv[++i];
    } else {
      return Usage();
    }
  }
  const char* ws = std::getenv("BUILD_WORKSPACE_DIRECTORY");
  if (!path.empty() && path[0] != '/' && ws != nullptr) path = std::string(ws) + "/" + path;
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
      knobs.emplace_back("stations " + group + " doubled",
                         [group](bound::Params& q) { q.stations[group] *= 2; });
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
  return 0;
}
