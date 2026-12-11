// count_faults: the faults physics shows over a layout's bays of both types
// with the world disturbed (task 410, physics/fault_count.h), and its record.
//
//   count_faults [<name>] [--seed S] [--modules N] [--zero] [--scale ROW=K]... [--fix ROW=V]...
//                [--sensitivity-rows A,B] [--capture ID=V]... [--rail-hold level|follow] [--tab MM]
//                [--slots AxB] [--threads N] [--reuse K] [--sensitivity] [--write] [--json]
//                [--out PATH] [--look-miss R,R...] [--look-target N] [--skip-look rivet|nut|both]
//                [--look-retry-repeat P]
//
// <name>: a layout with a committed plan; without it, the chosen layout. Its
// 8-module twin <name>_m8 is run in turn with it when it is in the tree.
// --rail-hold: how the rail station holds each rail against its tube's hole
// (task 428, physics/rail_hold.h): level (the default: level and at its
// nominal place inside the tab's play) or follow (its tab at the hole's
// centre, the station before task 428). --tab MM: the rail's tab that wide
// across the tube (12, the default; 10 is task 424's variant). A record with
// either not at its default is never the KPI's.
// --look-miss R,R: the miss rates a try (0 to 1) the count is also given
// at, every look kind at each, beside the record's table rates (task 431;
// default 0,0.001,0.01,0.05): no physics again. --look-target N: the sensing
// faults per 1,000 modules each look kind's target rate is found for
// (default 1). See physics/fault_count.h, "The looks". --skip-look K (task
// 499): the rivet look, the nut look or both not made, the tip's (socket's)
// error the stack without it (physics/fault_blind.h, rows in
// rover_cell/faults/blind.csv). --look-retry-repeat P (task 499, R3): a try
// after a miss misses again with chance P whatever the rate (default 0: each
// try on its own; ISARC 2025's rebar-tying robot gives 0.11-0.27, derived).
// --modules: at least this many modules (default 150), bay after bay.
// --zero: every spread 0 (the world as planned): it then says whether bay 0
// of each type gives the committed physics record's set-downs and rail poses.
// --scale ROW=K: row ROW of rover_cell/faults/disturbances.csv at K times its
// spread. --fix ROW=V: row ROW drawn as V (its unit) everywhere (task 419: a
// case, never the committed count). --sensitivity-rows A,B: the sensitivity
// of these rows only. --sensitivity: every drawn row at half and twice its spread, one at
// a time (the rows that enter physics run their runs again). --reuse K: each
// bay's runs in physics serve K bays of the other rows' draws (K times the
// modules for the same machine time; sound as far as the rows that enter
// physics move the count little: see the sensitivity). --threads: runs
// at once (one model each; the record is the same with any number).
// --write writes rover_cell/faults/<name>.json into the source tree
// (BUILD_WORKSPACE_DIRECTORY), which kpi/rover_cell.py reads. Task 506: on a
// branch only a new layout's first record; counting an existing record again
// after its code, tables or plan change is main's (the Faults workflow,
// tools/publish/faults.py and its README section); --out PATH writes
// the record there; --json prints it instead of the text. Exit 0 when the count
// was made, 1 when it could not be, 2 on a wrong argument. The same arguments
// give the same record, byte for byte.
//
//   bazel run --config=opt //physics:count_faults -- --threads 4 --sensitivity --write

#include <cstdio>
#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <sstream>
#include <string>
#include <vector>

#include "core/heavy_lock.h"
#include "layout/layout_model.h"
#include "physics/fault_blind.h"
#include "physics/fault_count.h"

namespace {

int Usage() {
  std::fprintf(stderr,
               "usage: count_faults [<name>] [--seed S] [--modules N] [--zero] [--scale ROW=K]... "
               "[--fix ROW=V]... [--sensitivity-rows A,B] [--capture ID=V]... [--rail-hold level|follow] [--tab MM] "
               "[--slots AxB] [--threads N] [--reuse K] [--sensitivity] [--look-miss R,R] [--look-target N] "
               "[--skip-look rivet|nut|both] [--look-retry-repeat P] "
               "[--write] [--json] [--out PATH] "
               "[--no-pallet] [--pallet-only] [--pallet-hold HOLD] [--pallet-sweep 'HOLD;..@G,..']\n");
  return 2;
}

bool Int(const std::string& s, int lo, int* out) {
  char* end = nullptr;
  const long v = std::strtol(s.c_str(), &end, 10);
  if (s.empty() || *end != '\0' || v < lo) return false;
  *out = static_cast<int>(v);
  return true;
}

int Write(const std::filesystem::path& path, const std::string& text) {
  std::error_code ec;
  std::filesystem::create_directories(path.parent_path(), ec);
  std::ofstream out(path, std::ios::binary);
  out << text;
  out.close();
  if (!out) {
    std::fprintf(stderr, "count_faults: cannot write %s\n", path.string().c_str());
    return 1;
  }
  std::fprintf(stderr, "wrote %s\n", path.string().c_str());
  return 0;
}

}  // namespace

int main(int argc, char** argv) {
  cell::WaitForHeavyLock("count_faults");
  using namespace cell::layout;
  const std::vector<std::string> args(argv + 1, argv + argc);
  FaultCountOptions options;
  bool write = false, json = false;
  std::string out_path;
  std::string command = "bazel run --config=opt //physics:count_faults --";
  for (size_t i = 0; i < args.size(); ++i) {
    const std::string& a = args[i];
    const bool has = i + 1 < args.size();
    if (a == "--write") {
      write = true;
      continue;
    }
    if (a == "--json") {
      json = true;
      continue;
    }
    if (a == "--no-pallet") {
      options.pallet = false;
      command += " --no-pallet";
      continue;
    }
    if (a == "--pallet-only") {
      options.pallet_only = true;
      command += " --pallet-only";
      continue;
    }
    if (a == "--pallet-sweep" && has) {
      // HOLD;HOLD;...@G,G,... (G below 0: drawn), with --pallet-only.
      const std::string v = args[++i];
      const size_t at = v.find('@');
      std::stringstream hl(v.substr(0, at));
      std::string h;
      while (std::getline(hl, h, ';')) {
        if (!h.empty()) options.pallet_holds.push_back(h);
      }
      if (at != std::string::npos) {
        std::stringstream gl(v.substr(at + 1));
        while (std::getline(gl, h, ',')) {
          if (!h.empty()) options.pallet_gusts.push_back(std::strtod(h.c_str(), nullptr));
        }
      }
      command += " --pallet-sweep '" + v + "'";
      continue;
    }
    if (a == "--pallet-hold" && has) {
      options.pallet_hold = args[++i];
      command += " --pallet-hold " + args[i];
      continue;
    }
    if (a == "--out" && has) {
      out_path = args[++i];
      continue;
    }
    if (a == "--threads" && has) {
      if (!Int(args[++i], 1, &options.threads)) return Usage();
      continue;  // Not in the command: the record is the same.
    }
    if (a == "--zero") {
      options.zero = true;
    } else if (a == "--sensitivity") {
      options.sensitivity = true;
    } else if (a == "--seed" && has) {
      if (!Int(args[++i], 0, &options.seed)) return Usage();
      command += " --seed " + args[i];
      continue;
    } else if (a == "--reuse" && has) {
      if (!Int(args[++i], 1, &options.reuse)) return Usage();
      command += " --reuse " + args[i];
      continue;
    } else if (a == "--modules" && has) {
      if (!Int(args[++i], 1, &options.modules)) return Usage();
      command += " --modules " + args[i];
      continue;
    } else if (a == "--slots" && has) {
      options.slots = args[++i];
      command += " --slots " + args[i];
      continue;
    } else if (a == "--scale" && has) {
      const std::string& kv = args[++i];
      const size_t eq = kv.find('=');
      if (eq == std::string::npos || eq == 0) return Usage();
      char* end = nullptr;
      const double k = std::strtod(kv.c_str() + eq + 1, &end);
      if (end == nullptr || *end != '\0' || k < 0.0) return Usage();
      options.scale[kv.substr(0, eq)] = k;
      command += " --scale " + kv;
      continue;
    } else if (a == "--fix" && has) {
      const std::string& kv = args[++i];
      const size_t eq = kv.find('=');
      if (eq == std::string::npos || eq == 0) return Usage();
      char* end = nullptr;
      const double v = std::strtod(kv.c_str() + eq + 1, &end);
      if (end == nullptr || *end != '\0') return Usage();
      options.fixed[kv.substr(0, eq)] = v;
      command += " --fix " + kv;
      continue;
    } else if (a == "--capture" && has) {
      const std::string& kv = args[++i];
      const size_t eq = kv.find('=');
      if (eq == std::string::npos || eq == 0) return Usage();
      char* end = nullptr;
      const double v = std::strtod(kv.c_str() + eq + 1, &end);
      if (end == nullptr || *end != '\0') return Usage();
      options.captures[kv.substr(0, eq)] = v;
      command += " --capture " + kv;
      continue;
    } else if (a == "--rail-hold" && has) {
      if (!ParseRailHold(args[++i], &options.rail_hold)) return Usage();
      command += " --rail-hold " + args[i];
      continue;
    } else if (a == "--tab" && has) {
      char* end = nullptr;
      options.tab_mm = std::strtod(args[++i].c_str(), &end);
      if (end == nullptr || *end != '\0' || !(options.tab_mm > 0.0 && options.tab_mm < 13.9)) return Usage();
      command += " --tab " + args[i];
      continue;
    } else if (a == "--look-miss" && has) {
      std::stringstream list(args[++i]);
      std::string r;
      options.look_miss.clear();
      while (std::getline(list, r, ',')) {
        char* end = nullptr;
        const double v = std::strtod(r.c_str(), &end);
        if (r.empty() || *end != '\0' || !(v >= 0.0 && v <= 1.0)) return Usage();
        options.look_miss.push_back(v);
      }
      command += " --look-miss " + args[i];
      continue;
    } else if (a == "--look-target" && has) {
      char* end = nullptr;
      options.look_target_per_1000 = std::strtod(args[++i].c_str(), &end);
      if (end == nullptr || *end != '\0' || !(options.look_target_per_1000 > 0.0)) return Usage();
      command += " --look-target " + args[i];
      continue;
    } else if (a == "--skip-look" && has) {
      if (!cell::layout::ParseSkipLooks(args[++i], &options.skip_looks)) return Usage();
      command += " --skip-look " + args[i];
      continue;
    } else if (a == "--look-retry-repeat" && has) {
      char* end = nullptr;
      options.look_retry_repeat = std::strtod(args[++i].c_str(), &end);
      if (end == nullptr || *end != '\0' || !(options.look_retry_repeat >= 0.0 && options.look_retry_repeat <= 1.0)) {
        return Usage();
      }
      command += " --look-retry-repeat " + args[i];
      continue;
    } else if (a == "--sensitivity-rows" && has) {
      std::stringstream list(args[++i]);
      std::string id;
      while (std::getline(list, id, ',')) {
        if (!id.empty()) options.sensitivity_rows.push_back(id);
      }
      options.sensitivity = true;
      command += " --sensitivity-rows " + args[i];
      continue;
    } else if ((!a.empty() && a[0] == '-') || !options.layout.empty()) {
      return Usage();
    } else {
      options.layout = a;
    }
    command += " " + a;
  }
  options.command = command + (write ? " --write" : "");
  const FaultCount count = CountFaults(options, ModelPaths::FromEnvironment());
  if (!count.ok) {
    std::fprintf(stderr, "count_faults: %s\n", count.error.c_str());
    return 1;
  }
  std::string error;
  std::optional<FaultTables> tables = ReadFaultTables(options.tables_dir, &error);
  // Task 499: a skipped look's stack is rows of blind.csv, as the count read them.
  if (!tables || (!options.skip_looks.empty() && !AddBlindRows(options.tables_dir, &*tables, &error))) {
    std::fprintf(stderr, "count_faults: %s\n", error.c_str());
    return 1;
  }
  const std::string record = FaultRecordJson(count, *tables);
  std::fputs(json ? record.c_str() : FaultText(count, *tables).c_str(), stdout);
  int status = 0;
  if (!out_path.empty()) status |= Write(out_path, record);
  if (write) {
    const char* root = std::getenv("BUILD_WORKSPACE_DIRECTORY");
    const std::filesystem::path dir =
        std::filesystem::path(root != nullptr ? root : ".") / "rover_cell" / "faults";
    status |= Write(dir / (count.layout + ".json"), record);
  }
  return status;
}
