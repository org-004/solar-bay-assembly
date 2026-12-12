// Task 414: fault_count's records (fault_record.h).
#include "field_placement/fault_record.h"

#include <algorithm>
#include <cmath>
#include <cstdarg>
#include <cstdio>
#include <cstdlib>
#include <set>
#include <sstream>
#include <tuple>

#include "field_placement/joint_signal.h"

namespace cell::field_placement {
namespace {

std::string Underscored(std::string s) {
  std::replace(s.begin(), s.end(), ' ', '_');
  return s.empty() ? "-" : s;
}

std::string Spaced(std::string s) {
  if (s == "-") return "";
  std::replace(s.begin(), s.end(), '_', ' ');
  return s;
}

std::string F(const char* fmt, ...) __attribute__((format(printf, 1, 2)));
std::string F(const char* fmt, ...) {
  char buf[1024];
  va_list ap;
  va_start(ap, fmt);
  std::vsnprintf(buf, sizeof buf, fmt, ap);
  va_end(ap);
  return buf;
}

std::string GatePhase(const std::string& gate, int stop_phase) {
  if (gate.rfind("timeout in P", 0) == 0) return gate.substr(11);
  if (gate.rfind("insert:", 0) == 0 || gate == "latch: stubbed on the neck's end") return "P6";
  if (gate == "inserted" || gate == "roll" || gate == "latch: not engaged") return "P8";
  if (gate == "seated: cradles loaded" || gate == "release: cradles not unloaded") return "P9";
  if (gate == "seated: saddle" || gate == "latch: lost after release") return "after release";
  return stop_phase > 0 ? "P" + std::to_string(stop_phase) : "-";
}

std::string GateKind(const std::string& gate) {
  if (gate == "inserted" || gate.rfind("insert:", 0) == 0) return "not inserted";
  if (gate.rfind("seated", 0) == 0 || gate.rfind("release:", 0) == 0) return "not seated";
  if (gate == "roll" || gate.rfind("latch", 0) == 0) return "not fastened";
  return "controller stopped";
}

std::string StagePhase(int stage) {
  if (stage == -2) return "entry";
  if (stage < 0) return "-";
  return F("P%d.%d", stage / 10, stage % 10);
}

std::string LimitKind(const std::string& id) {
  if (id.rfind("c16", 0) == 0) return "clearance";
  if (id == "axial" || id.rfind("X_", 0) == 0 || id.rfind("Z_", 0) == 0 || id == "drive" ||
      id == "roll_torque")
    return "force limit";
  return "stroke";
}

// A bay's kinds for its line: kind:gate or kind:limit, underscored.
std::string KindList(const Outcome& o, const std::vector<LimitRow>& rows) {
  std::string out;
  if (!o.counts) out = Underscored(GateKind(o.gate)) + ":" + Underscored(o.gate);
  for (int k = 0; k < kLimitCount; ++k)
    if (o.value[k] > rows[k].limit)
      out += (out.empty() ? "" : ",") + Underscored(LimitKind(rows[k].id)) + ":" + rows[k].id;
  return out.empty() ? "-" : out;
}

// The phase of each of a bay's cause keys (CauseKeys' order).
std::vector<std::string> CausePhases(const Outcome& o, const std::vector<LimitRow>& rows) {
  std::vector<std::string> out;
  if (!o.counts) out.push_back(GatePhase(o.gate, o.stop_phase));
  for (int k = 0; k < kLimitCount; ++k)
    if (o.value[k] > rows[k].limit) out.push_back(StagePhase(o.stage[k]));
  return out;
}

// A bay's cause key: its kind and which gate or limit.
std::vector<std::string> CauseKeys(const Outcome& o, const std::vector<LimitRow>& rows) {
  std::vector<std::string> out;
  if (!o.counts) out.push_back(GateKind(o.gate) + " (" + o.gate + ")");
  for (int k = 0; k < kLimitCount; ++k)
    if (o.value[k] > rows[k].limit) out.push_back(LimitKind(rows[k].id) + " (" + rows[k].id + ")");
  return out;
}

// "fewer than 3 in N" (95 %, the rule of three) for none, else the figure.
std::string PerThousand(int faults, int bays) {
  if (bays == 0) return "no bays";
  if (faults == 0)
    return F("0 of %d: fewer than 3 in %d (95 %%), under %.2f per 1,000", bays, bays,
             3000.0 / bays);
  return F("%d of %d: %.2f per 1,000", faults, bays, 1000.0 * faults / bays);
}

std::uint64_t Fnv(const std::string& s) {
  std::uint64_t h = 1469598103934665603ull;
  for (unsigned char c : s) h = (h ^ c) * 1099511628211ull;
  return h;
}

struct Tally {
  int bays = 0, faulted = 0, person = 0, recovered = 0, placed = 0;
  double placed_s = 0;
  void Add(const Outcome& o, bool within) {
    ++bays;
    faulted += within ? 0 : 1;
    person += o.counts ? 0 : 1;
    recovered += o.counts && !within ? 1 : 0;
    if (o.counts) {
      ++placed;
      placed_s += o.placed_s;
    }
  }
  double Mean() const { return placed ? placed_s / placed : 0; }
};

const char* kLeftOut =
    "wind (437: Cn and gusts published, no install limit; the scene has none); mud, ruts and the ground "
    "giving under a wheel as it turns (415); damaged or out-of-round tubes (EN 10219-2's 2 % alone closes "
    "c = 1 mm, 415); sun and look misses (439: no sensor shown working at the joint by day; a miss is not "
    "a noise); the drive post's plumb and twist (its adapter's roll is a tenth of the placed roll, row_drive.h); "
    "piles' lean in the entry's C16 (their tops are placed, their shafts stand plumb); the joint's clearance "
    "(1.0 mm, the scene's; design 1.2 since turn 504); the rover leaving (its drive-off is not simulated); "
    "the site's first bay (its tyres not yet sensed); grip slip (the grips are rigid in the scene)";

}  // namespace

std::string CacheLine(const Outcome& o) {
  std::string s = F("bay %d %d %d %d %s %d %.17g %.17g", o.site, o.p, o.type, o.counts ? 1 : 0,
                    Underscored(o.gate).c_str(), o.stop_phase, o.placed_s, o.release_s);
  for (int k = 0; k < kLimitCount; ++k) s += F(" %.17g %d", o.value[k], o.stage[k]);
  if (!o.signals.empty() || o.cpu_s >= 0) {  // task 501
    s += F(" sig %zu", o.signals.size());
    for (double v : o.signals) s += F(" %.9g", v);
    s += F(" cpu %.3f", o.cpu_s);
  }
  if (!o.judged.empty()) {  // task 513
    s += F(" judged %zu", o.judged.size());
    for (double v : o.judged) s += F(" %.17g", v);
  }
  return s;
}

bool ParseCacheLine(const std::string& line, Outcome* o) {
  std::istringstream w(line);
  std::string what, gate;
  int counts = 0;
  w >> what >> o->site >> o->p >> o->type >> counts >> gate >> o->stop_phase;
  if (what != "bay" || !w) return false;
  std::string a, b;
  w >> a >> b;
  o->placed_s = std::strtod(a.c_str(), nullptr);
  o->release_s = std::strtod(b.c_str(), nullptr);
  for (int k = 0; k < kLimitCount; ++k) {
    w >> a >> o->stage[k];
    o->value[k] = std::strtod(a.c_str(), nullptr);
  }
  o->counts = counts != 0;
  o->gate = Spaced(gate);
  if (!w) return false;
  size_t n = 0;  // task 501: the signals, when the line has them
  if (w >> a && a == "sig" && w >> n) {
    o->signals.resize(n);
    for (double& v : o->signals) w >> v;
    if (w >> a && a == "cpu") w >> o->cpu_s;
    if (w >> a && a == "judged" && w >> n) {  // task 513
      o->judged.resize(n);
      for (double& v : o->judged) {
        w >> a;
        v = std::strtod(a.c_str(), nullptr);
      }
    }
  }
  return true;
}

bool Rejudge(Outcome* o, Judged judged) {
  const size_t n = sizeof(kJudgings) / sizeof(kJudgings[0]);
  if (o->judged.size() != 2 * n) return false;
  for (size_t j = 0; j < n; ++j)
    if (kJudgings[j] == judged) {
      o->value[0] = o->judged[2 * j];
      o->value[5] = o->judged[2 * j + 1];
      return true;
    }
  return false;
}

std::string JudgedText(Judged judged) {
  switch (judged) {
    case Judged::kCfc60:
      return "SAE J211-1 CFC 60 (task 501)";
    case Judged::kFrame:
      return F("its mean over %.1f ms, 1/omega of the masts' along frame at %.2f Hz (task 513)",
               1e3 * kFrameWindow, kFrameHz);
    default:
      return "each physics step's value (task 414)";
  }
}

std::string CacheLine(int site, const SiteSense& s) {
  return F("site %d %d %d %.17g %.17g %.17g %d %.17g %.17g %.17g", site, s.known ? 1 : 0,
           s.roll.found ? 1 : 0, s.roll.hz, s.roll.zeta, s.roll.amplitude, s.pitch.found ? 1 : 0,
           s.pitch.hz, s.pitch.zeta, s.pitch.amplitude);
}

bool ParseCacheLine(const std::string& line, int* site, SiteSense* s) {
  std::istringstream w(line);
  std::string what, v[6];
  int known = 0, rf = 0, pf = 0;
  w >> what >> *site >> known >> rf >> v[0] >> v[1] >> v[2] >> pf >> v[3] >> v[4] >> v[5];
  if (what != "site" || !w) return false;
  s->known = known != 0;
  s->roll.found = rf != 0;
  s->pitch.found = pf != 0;
  double* d[6] = {&s->roll.hz,  &s->roll.zeta,  &s->roll.amplitude,
                  &s->pitch.hz, &s->pitch.zeta, &s->pitch.amplitude};
  for (int k = 0; k < 6; ++k) *d[k] = std::strtod(v[k].c_str(), nullptr);
  return true;
}

std::vector<Fault> FaultsOf(const Outcome& o, const std::vector<LimitRow>& rows) {
  std::vector<Fault> out;
  if (!o.counts) out.push_back({GateKind(o.gate), o.gate, GatePhase(o.gate, o.stop_phase)});
  for (int k = 0; k < kLimitCount; ++k) {
    if (o.value[k] <= rows[k].limit) continue;
    out.push_back({LimitKind(rows[k].id),
                   F("%s %.4g of %.4g", rows[k].what.c_str(), o.value[k], rows[k].limit),
                   StagePhase(o.stage[k])});
  }
  return out;
}

bool Within(const Outcome& o, const std::vector<LimitRow>& rows) {
  if (!o.counts) return false;
  for (int k = 0; k < kLimitCount; ++k)
    if (o.value[k] > rows[k].limit) return false;
  return true;
}

bool AtJoint(const Outcome& o, const std::vector<LimitRow>& rows) {
  if (!Within(o, rows))
    return (!o.counts && GateKind(o.gate) == "not inserted") || o.value[0] > rows[0].limit;
  int tight = 0;  // the drive's force left out (driven at its limit by design)
  for (int k = 1; k < kLimitCount; ++k)
    if (rows[k].id != "drive" && o.value[k] / rows[k].limit > o.value[tight] / rows[tight].limit)
      tight = k;
  return tight == 0 && o.value[0] > rows[0].limit - 500.0;
}

std::string CountRecord(const RecordInput& in) {
  std::string r;
  std::string table_text;
  for (const SpreadRow& row : in.rows)
    table_text += row.id + "," + row.distribution + "," +
                  F("%.17g,%.17g,%.17g", row.centre, row.low, row.high) + "," + row.basis + "\n";
  r +=
      "# fault_count: faults in placing a bay as a site leaves it (task 414; field_placement/fault_count.cc)\n";
  r += "# command: " + in.command + "\n";
  r += F(
      "# seed %u, %d bays of each type, sites of %d bays (a reference row), physics step %.3f ms\n",
      in.seed, in.bays, in.row_bays, in.dt_ms);
  if (!in.judged.empty()) r += "# the net axial joint force judged on " + in.judged + "\n";
  r +=
      "# a drive's force within 0.1 N of its 2,500 N is at it, not past (its forcerange's write; task 513)\n";
  if (in.contact_dt_ms > 0)
    r +=
        F("# from P6 on (the joint's contacts) the step is %.4f ms (task 501)\n", in.contact_dt_ms);
  r += F("# table: %s, %zu rows, fnv1a64 of its values %016llx\n", in.table_path.c_str(),
         in.rows.size(), static_cast<unsigned long long>(Fnv(table_text)));
  r +=
      "# scene: placement_sweep's default since task 464 (neck first, heading toward the placed bay, the 8 at\n"
      "# hold_3/hold_7 from its plain end), the bought sensors; a site's tyres sensed by its first bay (not counted)\n";
  r +=
      "\nspreads (id, distribution, centre, low..high or points, unit, per, basis; scale if not 1):\n";
  int ours = 0, drawn = 0;
  std::string ours_ids;
  for (const SpreadRow& row : in.rows) {
    std::string range =
        row.distribution == "exceedance" ? "points" : F("%g..%g", row.low, row.high);
    if (row.distribution == "noise") range = "sigma";
    if (row.distribution == "share") range = "of the row";
    std::string scale;
    if (row.distribution != "share") {
      const double s = in.scale.Of(row.id);
      if (s != 1) scale = F(" scale %g", s);
      if (in.scale.fixed.count(row.id)) scale = F(" fixed at %g", in.scale.fixed.at(row.id));
    }
    r += F("spread %-20s %-10s %-8g %-16s %-11s %-5s %s%s\n", row.id.c_str(),
           row.distribution.c_str(), row.centre, range.c_str(), row.unit.c_str(), row.per.c_str(),
           row.basis.c_str(), scale.c_str());
    if (row.distribution != "share") ++drawn;
    if (row.basis == "ours" && row.distribution != "share") {
      ++ours;
      ours_ids += (ours_ids.empty() ? "" : ",") + row.id;
    }
  }

  // A line a bay, a line a fault.
  r +=
      "\nbays (site, bay of the row, type, case, ok or fault, placed s, net axial N, the tightest limit and % used,\n"
      "the gate failed, the fault kinds):\n";
  std::map<std::string, Tally> by_type, by_case;
  Tally mix;
  std::map<std::string, std::array<int, 4>> causes;    // key -> faults (9, 8), recovered, person
  std::map<std::string, std::vector<int>> cause_bays;  // key -> indices into in.outcomes
  std::map<std::string, std::map<std::string, int>> cause_phases;  // key -> phase -> bays
  struct Margin {
    double use;
    std::string what;
    double value, limit;
    int i;
  };
  std::vector<Margin> margins;
  std::string fault_lines;
  for (size_t i = 0; i < in.outcomes.size(); ++i) {
    const Outcome& o = in.outcomes[i];
    const std::vector<LimitRow>& rows = o.type == 8 ? in.lim8 : in.lim9;
    const bool within = Within(o, rows);
    const BayCase c = CaseOf(in.rows, o.p);
    int tight = 0;  // the drive's force left out (driven at its limit by design)
    for (int k = 1; k < kLimitCount; ++k)
      if (rows[k].id != "drive" && o.value[k] / rows[k].limit > o.value[tight] / rows[tight].limit)
        tight = k;
    const std::string kinds = KindList(o, rows);
    r += F("bay %d %d %d %s %s %.4f %.1f %s %.1f %s %s\n", o.site, o.p, o.type, c.name.c_str(),
           within ? "ok" : "fault", o.placed_s, o.value[0], rows[tight].id.c_str(),
           100 * o.value[tight] / rows[tight].limit, Underscored(o.gate).c_str(), kinds.c_str());
    by_type[std::to_string(o.type)].Add(o, within);
    by_case[c.name].Add(o, within);
    mix.Add(o, within);
    if (within) {
      for (int k = 0; k < kLimitCount; ++k)
        if (rows[k].id !=
            "drive")  // the drive is driven at its limit by design (464): every bay at 100 %
          margins.push_back({o.value[k] / rows[k].limit, rows[k].what, o.value[k], rows[k].limit,
                             static_cast<int>(i)});
      continue;
    }
    for (const Fault& f : FaultsOf(o, rows))
      fault_lines += F("fault %d %d %d %s | %s | %s | %s | %s\n", o.site, o.p, o.type,
                       c.name.c_str(), f.kind.c_str(), f.phase.c_str(), f.detail.c_str(),
                       o.counts ? "recovered: the bay placed and fastened" : "needs a person");
    const std::vector<std::string> phases = CausePhases(o, rows);
    const std::vector<std::string> keys = CauseKeys(o, rows);
    for (size_t k = 0; k < keys.size(); ++k) cause_phases[keys[k]][phases[k]] += 1;
    for (const std::string& key : keys) {
      auto& n = causes[key];
      n[o.type == 9 ? 0 : 1] += 1;
      n[o.counts ? 2 : 3] += 1;
      cause_bays[key].push_back(static_cast<int>(i));
    }
  }
  r +=
      "\nfaults (site, bay, type, case | kind | phase | which gate or limit | recovered or a person):\n" +
      fault_lines;

  // Totals.
  r +=
      "\ntotals (a fault: a bay not within every gate and limit; needs a person: a gate failed):\n";
  for (const char* t : {"9", "8"}) {
    const Tally& y = by_type[t];
    r += F("bay %s: %s; needs a person %d, recovered %d; mean %.3f s a bay placed (%d placed)\n", t,
           PerThousand(y.faulted, y.bays).c_str(), y.person, y.recovered, y.Mean(), y.placed);
  }
  // The mix's seconds: the mean of the types' means ((s9 + s8) / 2, as --mix), over the types the
  // rover placed.
  int typed = 0;
  double mix_s = 0;
  for (const char* t : {"9", "8"})
    if (by_type[t].placed > 0) {
      mix_s += by_type[t].Mean();
      ++typed;
    }
  mix_s = typed ? mix_s / typed : 0;
  r += F(
      "mix: %s; needs a person %d (%.2f %% of bays: the rover sets %.2f %%), recovered %d; mean %.3f s a bay "
      "over the mix ((s9 + s8) / 2; gate < 15.0: %s)\n",
      PerThousand(mix.faulted, mix.bays).c_str(), mix.person,
      mix.bays ? 100.0 * mix.person / mix.bays : 0,
      mix.bays ? 100.0 - 100.0 * mix.person / mix.bays : 0, mix.recovered, mix_s,
      mix_s < 15.0 ? "pass" : "FAIL");
  r += "by case (bays of both types):\n";
  for (const auto& [name, y] : by_case)
    r += F("  %-15s %s; needs a person %d; mean %.3f s\n", name.c_str(),
           PerThousand(y.faulted, y.bays).c_str(), y.person, y.Mean());
  for (const char* t : {"9", "8"}) {
    const Tally& y = by_type[t];
    r += F(
        "measure faults type %s bays %d faulted %d per_1000 %.4f person %d recovered %d placed %d placed_s %.4f\n",
        t, y.bays, y.faulted, y.bays ? 1000.0 * y.faulted / y.bays : 0, y.person, y.recovered,
        y.placed, y.Mean());
  }
  r += F(
      "measure faults mix bays %d faulted %d per_1000 %.4f person %d person_share %.6f recovered %d placed_s %.4f\n",
      mix.bays, mix.faulted, mix.bays ? 1000.0 * mix.faulted / mix.bays : 0, mix.person,
      mix.bays ? static_cast<double>(mix.person) / mix.bays : 0, mix.recovered, mix_s);
  r += F("measure faults assumed rows_ours %d rows %d ours %s\n", ours, drawn, ours_ids.c_str());
  r += F("measure faults zero %d scaled %d\n", in.scale.all == 0 ? 1 : 0,
         (in.scale.all != 1 || !in.scale.row.empty() || !in.scale.fixed.empty()) ? 1 : 0);
  r += std::string("left out: ") + kLeftOut + "\n";

  // Causes ranked, each with the spreads its bays drew farthest out.
  r +=
      "\ncauses ranked (bays with the fault: of 9, of 8, recovered, a person; the spreads its bays drew farthest\n"
      "out against all bays: the mean quantile of the draw's size, 0 at the centre, 1 at the bound, and the sign):\n";
  std::vector<std::vector<DrawnValue>> drawn_values(in.outcomes.size());
  for (size_t i = 0; i < in.outcomes.size(); ++i)
    drawn_values[i] =
        DrawBay(in.rows, in.seed, in.outcomes[i].site, in.outcomes[i].p, in.scale).values;
  std::map<std::string, double> mean_all;
  for (const auto& v : drawn_values)
    for (const DrawnValue& d : v) mean_all[d.label] += d.q / drawn_values.size();
  std::vector<std::pair<int, std::string>> ranked;
  for (const auto& [key, n] : causes) ranked.push_back({-(n[0] + n[1]), key});
  std::sort(ranked.begin(), ranked.end());
  for (const auto& [neg, key] : ranked) {
    const auto& n = causes.at(key);
    r += F("cause %-34s %4d (9: %d, 8: %d; recovered %d, a person %d)", key.c_str(), -neg, n[0],
           n[1], n[2], n[3]);
    std::map<std::string, std::pair<double, double>> q;  // label -> (mean q, mean sign)
    const std::vector<int>& idx = cause_bays.at(key);
    for (int i : idx)
      for (const DrawnValue& d : drawn_values[i]) {
        q[d.label].first += d.q / idx.size();
        q[d.label].second += static_cast<double>(d.sign) / idx.size();
      }
    std::vector<std::tuple<double, std::string, double, double>> lift;
    for (const auto& [label, qs] : q)
      lift.push_back({-(qs.first - mean_all[label]), label, qs.first, qs.second});
    std::sort(lift.begin(), lift.end());
    r += "; drew out:";
    for (size_t k = 0; k < lift.size() && k < 3; ++k)
      r += F(" %s %.2f (all %.2f, sign %+.2f)", std::get<1>(lift[k]).c_str(), std::get<2>(lift[k]),
             mean_all[std::get<1>(lift[k])], std::get<3>(lift[k]));
    std::map<std::string, int> cases;
    for (int i : idx) cases[CaseOf(in.rows, in.outcomes[i].p).name] += 1;
    r += "; cases:";
    for (const auto& [name, k] : cases) r += F(" %s %d", name.c_str(), k);
    r += "; phases:";
    for (const auto& [phase, k] : cause_phases.at(key)) r += F(" %s %d", phase.c_str(), k);
    r += "\n";
  }
  if (ranked.empty()) r += "none\n";

  // R6: the three tightest margins among the bays within every limit.
  std::sort(margins.begin(), margins.end(), [](const Margin& a, const Margin& b) {
    return a.use != b.use ? a.use > b.use : a.i < b.i;
  });
  r +=
      "\ntightest margins among the bays within every gate and limit (% used, peak / limit, the bay; the drive's\n"
      "force left out: it is driven at its 2,500 N limit by design, 100 % in every bay):\n";
  for (size_t k = 0; k < margins.size() && k < 3; ++k) {
    const Margin& m = margins[k];
    const Outcome& o = in.outcomes[m.i];
    r +=
        F("margin %.1f %% %s %.4g / %.4g: site %d bay %d type %d %s\n", 100 * m.use, m.what.c_str(),
          m.value, m.limit, o.site, o.p, o.type, CaseOf(in.rows, o.p).name.c_str());
  }
  return r;
}

std::map<std::array<int, 3>, std::string> BayLines(const std::string& record) {
  std::map<std::array<int, 3>, std::string> out;
  std::istringstream in(record);
  for (std::string line; std::getline(in, line);) {
    if (line.rfind("bay ", 0) != 0) continue;  // "bay 9: ..." (the totals) fails the numbers below
    std::istringstream w(line.substr(4));
    int s, p, t;
    if (w >> s >> p >> t) out[{s, p, t}] = line;
  }
  return out;
}

std::vector<std::array<int, 3>> JointBays(const std::string& record) {
  std::vector<std::array<int, 3>> out;
  for (const auto& [key, line] : BayLines(record)) {
    std::istringstream w(line);
    std::string bay, name, verdict, tight, gate, kinds;
    int s, p, t;
    double placed, axial, use;
    w >> bay >> s >> p >> t >> name >> verdict >> placed >> axial >> tight >> use >> gate >> kinds;
    const bool joint_fault = kinds.find("force_limit:axial") != std::string::npos ||
                             kinds.find("not_inserted") != std::string::npos;
    if (verdict == "fault" ? joint_fault : tight == "axial" && axial > 1000.0) out.push_back(key);
  }
  return out;
}

std::string BandRecord(const RecordInput& in, const std::string& base) {
  const auto lines = BayLines(base);
  std::string r;
  r +=
      "# fault_count --band: the count's draws at the joint's contacts re-counted at another physics step (task 414, R3b)\n";
  r += "# command: " + in.command + "\n";
  r += F("# physics step %.3f ms (the count's: 0.050 ms)\n", in.dt_ms);
  r +=
      "\nbays (key; the count's line; this step's verdict, placed s, net axial N, tightest limit, gate, kinds):\n";
  int base_faults = 0, here_faults = 0, n = 0;
  std::map<std::string, int> differ;
  std::map<int, std::array<int, 2>> by_type;  // type -> faults at the count's step, at this one
  std::map<std::string, std::array<int, 4>>
      by_kind;  // kind:limit -> at 0.05, at this step, to ok, to fault
  std::string diff_lines;
  auto split = [](const std::string& kinds) {
    std::vector<std::string> out;
    std::istringstream w(kinds);
    for (std::string k; std::getline(w, k, ',');)
      if (k != "-" && !k.empty()) out.push_back(k);
    return out;
  };
  for (const Outcome& o : in.outcomes) {
    const std::vector<LimitRow>& rows = o.type == 8 ? in.lim8 : in.lim9;
    const bool within = Within(o, rows);
    const auto it = lines.find({o.site, o.p, o.type});
    if (it == lines.end()) continue;
    ++n;
    const bool was = it->second.find(" ok ") != std::string::npos;
    base_faults += was ? 0 : 1;
    here_faults += within ? 0 : 1;
    std::string kinds = KindList(o, rows);
    if (kinds == "-") kinds.clear();
    const std::string base_kinds = it->second.substr(it->second.rfind(' ') + 1);
    by_type[o.type][0] += was ? 0 : 1;
    by_type[o.type][1] += within ? 0 : 1;
    std::set<std::string> kb, kh;
    for (const std::string& k : split(base_kinds)) kb.insert(k);
    for (const std::string& k : split(kinds)) kh.insert(k);
    for (const std::string& k : kb) by_kind[k][0] += 1;
    for (const std::string& k : kh) by_kind[k][1] += 1;
    for (const std::string& k : kb) by_kind[k][2] += kh.count(k) ? 0 : 1;
    for (const std::string& k : kh) by_kind[k][3] += kb.count(k) ? 0 : 1;
    int tight = 0;  // the drive's force left out (driven at its limit by design)
    for (int k = 1; k < kLimitCount; ++k)
      if (rows[k].id != "drive" && o.value[k] / rows[k].limit > o.value[tight] / rows[tight].limit)
        tight = k;
    r += it->second + "\n";
    r += F("  at %.3f ms: %s %.4f %.1f %s %.1f %s %s\n", in.dt_ms, within ? "ok" : "fault",
           o.placed_s, o.value[0], rows[tight].id.c_str(), 100 * o.value[tight] / rows[tight].limit,
           Underscored(o.gate).c_str(), kinds.empty() ? "-" : kinds.c_str());
    if (was == within) continue;  // the same verdict at both steps
    const std::string what = was ? "ok -> fault" : "fault -> ok";
    std::string kind = kinds.empty() ? "-" : kinds;
    if (!was) kind = it->second.substr(it->second.rfind(' ') + 1);  // the count's kinds
    differ[what + " (" + kind + ")"] += 1;
    diff_lines += F("differs: site %d bay %d type %d: %s (%s)\n", o.site, o.p, o.type, what.c_str(),
                    kind.c_str());
  }
  r += "\n" + diff_lines;
  r += F(
      "\nband: %d bays re-counted; faults among them %d at 0.050 ms, %d at %.3f ms; %zu kinds of change\n",
      n, base_faults, here_faults, in.dt_ms, differ.size());
  for (const auto& [what, k] : differ) r += F("band change %s: %d\n", what.c_str(), k);
  r += F("\nby kind among these bays (at 0.050 ms, at %.3f ms; gone, new):\n", in.dt_ms);
  for (const auto& [kind, k] : by_kind)
    r += F("band kind %-40s %4d %4d  gone %d new %d\n", kind.c_str(), k[0], k[1], k[2], k[3]);
  // The count's figure at both steps: the bays outside the band keep their verdicts.
  r += "\nthe count's figure at both steps (the band's bays re-counted, the rest as counted):\n";
  int all_bays = 0, all_base = 0, all_here = 0;
  for (int t : {9, 8}) {
    const size_t at = base.find(F("measure faults type %d bays ", t));
    if (at == std::string::npos) continue;
    int bays = 0, faulted = 0;
    std::sscanf(base.c_str() + at, "measure faults type %*d bays %d faulted %d", &bays, &faulted);
    const int here = faulted - by_type[t][0] + by_type[t][1];
    all_bays += bays;
    all_base += faulted;
    all_here += here;
    r += F("bay %d: %d of %d at 0.050 ms (%.2f per 1,000), %d at %.3f ms (%.2f per 1,000)\n", t,
           faulted, bays, bays ? 1000.0 * faulted / bays : 0, here, in.dt_ms,
           bays ? 1000.0 * here / bays : 0);
    r += F("measure band type %d bays %d faults_base %d faults_step %d\n", t, bays, faulted, here);
  }
  r += F("mix: %d of %d at 0.050 ms (%.2f per 1,000), %d at %.3f ms (%.2f per 1,000)\n", all_base,
         all_bays, all_bays ? 1000.0 * all_base / all_bays : 0, all_here, in.dt_ms,
         all_bays ? 1000.0 * all_here / all_bays : 0);
  r += F(
      "measure band mix bays %d faults_base %d faults_step %d per_1000_base %.4f per_1000_step %.4f\n",
      all_bays, all_base, all_here, all_bays ? 1000.0 * all_base / all_bays : 0,
      all_bays ? 1000.0 * all_here / all_bays : 0);
  r += F("measure band bays %d faults_base %d faults_step %d dt_ms %.4f\n", n, base_faults,
         here_faults, in.dt_ms);
  return r;
}

}  // namespace cell::field_placement
