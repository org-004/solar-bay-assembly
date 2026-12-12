// Task 414: the count of faults in placing a bay as a site leaves it. One
// population of sites (fault_spreads.h, the table field_placement/faults/
// spreads.csv), both bay types placed on every draw by one controller (the
// scene's default since task 464: neck first, heading toward the placed bay),
// and one record (fault_record.h): each fault with its kind, phase, draw and
// case; whether the controller as written still placed the bay (recovered)
// or a person is needed; the totals, faults per 1,000 bays and the mean
// seconds a bay.
//
//   bazel run --config=opt //field_placement:fault_count -- --bays 1000
//       --record $PWD/field_placement/records/fault_count.txt [--threads 4] [--cache FILE]
//
// A fault is a bay not placed within every gate and every limit
// (placement_limits.h's WithinLimits: the gates of placement_run.h and the
// limits placement_sweep prints, C16 in the entry included): a bay counts
// once however many limits it passed, and each kind it showed is listed.
// Needs a person: a gate failed (the bay is not inserted, seated or
// fastened, or the controller stopped). Recovered: every gate held, so the
// controller placed and fastened the bay, but a limit was passed on the way.
//
// Each site first senses its tyres (task 185), as placement_sweep's
// FirstBay does: the 9-module bay placed on draw (seed + 1000, site) at the
// site's tyres and ground and every other row at its centre, its entry not
// driven; what it senses shapes every bay of the site; it is not counted.
// --bays N places N bays of each type: sites of a row's 10 bays (the
// table's shares), the last site cut short when N is not a multiple.
//
// Options: --seed S (1), --threads K (4), --table FILE (field_placement/
// faults/spreads.csv), --record FILE (stdout), --cache FILE (each finished
// placement appended; a rerun reads them back and the record is the same),
// --zero (every row at its centre), --scale ID=F (a row's spread times F;
// all=F every row), --fix ID=V (a row held at V in its unit), --case NAME
// (only bays whose case starts so: drive, interior, row_end), --type 9|8
// (only that bay type), --dt MS (the
// physics' step; 461: count at 0.05), --band RECORD (R3b: re-count at --dt
// the bays of the count RECORD at the joint's contacts, fault_record.h's
// AtJoint, and compare). Task 501: --contact-dt MS (the step from P6 on, the
// joint's contacts; the site's sensing stays at --dt), --judge raw|cfc60 (the
// net axial joint force and the drive's force judged on each physics step's
// value, as since 414, or through SAE J211-1's CFC 60, joint_signal.h),
// --shard A:B --cache FILE (only the bays of sites A to B-1; their outcomes
// in FILE, no record) and --merge FILE (repeated: the shards' caches make the
// record, byte for byte the one run's; nothing is placed, and a bay missing
// from them is an error). The count's default stays 0.05 ms and raw peaks:
// task 501 found the joint's verdicts not converged bay by bay at any step to
// 0.00625 ms (docs/field-placement-joint-step/). Each cache line also keeps
// the joint's signals and the placement's CPU seconds (not in the record).
// Task 513: --judge frame (the default): the net axial joint force's mean over
// 22.9 ms, 1/omega of the masts' along frame (joint_signal.h); on every
// judging a drive within 0.1 N of its rating is at it. Each cache line keeps
// the net axial and drive values on every judging, so --merge FILE --judge J
// judges a count's cache again on J without placing.
// The record does not depend on --threads, --cache or the shards.
// Exit 0, 1 when the record cannot be written, 2 on a wrong argument.
#include <algorithm>
#include <array>
#include <atomic>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <ctime>
#include <fstream>
#include <map>
#include <mutex>
#include <set>
#include <sstream>
#include <string>
#include <thread>
#include <tuple>
#include <vector>

#include "field_placement/fault_record.h"
#include "field_placement/fault_spreads.h"
#include "field_placement/placement_limits.h"
#include "field_placement/placement_run.h"

namespace fp = cell::field_placement;

namespace {

struct Args {
  int bays = 0, threads = 4, only_type = 0;
  unsigned seed = 1;
  std::string table = "field_placement/faults/spreads.csv", record, cache, only_case, band;
  fp::SpreadScale scale;
  double dt_ms = 0;
  double contact_dt_ms =
      -1;  // task 501: the step from P6 on; < 0: the count's default (kContactDtMs)
  int shard_from = -1, shard_to = -1;  // task 501: --shard A:B, the sites A to B-1 only
  std::vector<std::string> merge;      // task 501: --merge FILE, a shard's cache (repeated)
  std::string judge;    // raw, cfc60 or frame (task 513); "": the count's default (kJudged)
  std::string command;  // as the record states it (without --threads, --cache, --record)
};

int Usage() {
  std::fputs(
      "fault_count --bays N [--seed S] [--threads K] [--table CSV] [--record FILE] [--cache FILE]\n"
      "            [--zero] [--scale ID=F|all=F] [--fix ID=V] [--case drive|interior|row_end] [--type 9|8]\n"
      "            [--dt MS] [--contact-dt MS] [--judge raw|cfc60|frame]\n"
      "            [--shard A:B --cache FILE] [--merge FILE ...]\n"
      "            [--band RECORD]\n",
      stderr);
  return 2;
}

bool KeyValue(const std::string& s, std::string* key, double* value) {
  const size_t eq = s.find('=');
  if (eq == std::string::npos) return false;
  *key = s.substr(0, eq);
  char* end = nullptr;
  *value = std::strtod(s.c_str() + eq + 1, &end);
  return end != s.c_str() + eq + 1 && *end == '\0';
}

// The bay types' settings, as placement_sweep --mix gives them (its ForBay).
fp::RunSettings ForBay(fp::RunSettings rs, int modules) {
  rs.model.bay =
      fp::Leading(modules == 8 ? fp::EightModuleBay() : fp::NineModuleBay(), rs.model.bay);
  return rs;
}

struct Job {
  int site, p, type;  // type 0: the site's sensing
};

int Run(const Args& a) {
  std::string error;
  const std::vector<fp::SpreadRow> rows = fp::ReadSpreads(a.table, &error);
  if (rows.empty()) {
    std::fprintf(stderr, "fault_count: %s\n", error.c_str());
    return 2;
  }
  fp::RecordInput rec;
  rec.command = a.command;
  rec.seed = a.seed;
  rec.table_path = a.table;
  rec.rows = rows;
  rec.scale = a.scale;
  rec.row_bays = fp::RowBays(rows);
  const fp::Judged judged = a.judge.empty()      ? fp::kJudged
                            : a.judge == "cfc60" ? fp::Judged::kCfc60
                            : a.judge == "frame" ? fp::Judged::kFrame
                                                 : fp::Judged::kRawPeak;
  rec.judged = fp::JudgedText(judged);
  rec.lim9 = fp::LimitRows(ForBay({}, 9).model.bay, judged);
  rec.lim8 = fp::LimitRows(ForBay({}, 8).model.bay, judged);
  if (rec.lim9.size() != fp::kLimitCount || rec.lim8.size() != fp::kLimitCount) {  // task 486
    std::fprintf(stderr,
                 "fault_count: placement_limits has %zu rows, the record %d (fault_record.h)\n",
                 rec.lim9.size(), fp::kLimitCount);
    return 2;
  }
  // Task 513: the rows on every judging, so that each outcome keeps its values on all of them.
  std::vector<std::vector<fp::LimitRow>> every9, every8;
  for (fp::Judged j : fp::kJudgings) {
    every9.push_back(fp::LimitRows(ForBay({}, 9).model.bay, j));
    every8.push_back(fp::LimitRows(ForBay({}, 8).model.bay, j));
  }
  fp::RunSettings base;
  if (a.dt_ms > 0) base.model.timestep = a.dt_ms / 1e3;
  rec.dt_ms = base.model.timestep * 1e3;
  const double contact_ms = a.contact_dt_ms >= 0 ? a.contact_dt_ms : fp::kContactDtMs;
  base.model.contact_timestep = contact_ms > 0 && contact_ms < rec.dt_ms ? contact_ms / 1e3 : 0;
  rec.contact_dt_ms = base.model.contact_timestep * 1e3;
  std::set<std::array<int, 3>> only;
  std::string base_text;
  rec.bays = a.bays;
  if (!a.band.empty()) {
    std::ifstream f(a.band);
    std::stringstream ss;
    ss << f.rdbuf();
    base_text = ss.str();
    if (base_text.empty()) {
      std::fprintf(stderr, "fault_count: cannot read %s\n", a.band.c_str());
      return 2;
    }
    for (const auto& key : fp::JointBays(base_text)) only.insert(key);
    const size_t at = base_text.find("--bays ");
    if (at != std::string::npos && rec.bays <= 0) rec.bays = std::atoi(base_text.c_str() + at + 7);
  }
  const int sites = (rec.bays + rec.row_bays - 1) / rec.row_bays;

  // The jobs: each site's sensing, then its bays of both types.
  std::vector<Job> jobs;
  for (int s = 0; s < sites; ++s) {
    std::vector<Job> bays;
    for (int p = 0; p < rec.row_bays && s * rec.row_bays + p < rec.bays; ++p) {
      const fp::BayCase c = fp::CaseOf(rows, p);
      if (!a.only_case.empty() && c.name.rfind(a.only_case, 0) != 0) continue;
      for (int t : {9, 8})
        if ((a.only_type == 0 || t == a.only_type) && (a.band.empty() || only.count({s, p, t})))
          bays.push_back({s, p, t});
    }
    if (bays.empty() || (a.shard_from >= 0 && (s < a.shard_from || s >= a.shard_to))) continue;
    jobs.push_back({s, -1, 0});
    jobs.insert(jobs.end(), bays.begin(), bays.end());
  }

  std::map<std::array<int, 3>, fp::Outcome> out;
  std::map<int, fp::SiteSense> sensed;
  std::vector<std::string> reads = a.merge;
  if (!a.cache.empty()) reads.push_back(a.cache);
  for (const std::string& path : reads) {
    std::ifstream in(path);
    if (!in && !a.merge.empty()) {
      std::fprintf(stderr, "fault_count: cannot read %s\n", path.c_str());
      return 2;
    }
    for (std::string line; std::getline(in, line);) {
      fp::Outcome o;
      fp::SiteSense ss;
      int s;
      if (fp::ParseCacheLine(line, &o))
        out[{o.site, o.p, o.type}] = o;
      else if (fp::ParseCacheLine(line, &s, &ss))
        sensed[s] = ss;
    }
  }
  if (!a.merge.empty()) {  // task 501: the shards' outcomes make the record; nothing is placed
    int missing = 0;
    for (const Job& j : jobs)
      if (j.type != 0 && !out.count({j.site, j.p, j.type})) ++missing;
    if (missing > 0) {
      std::fprintf(stderr, "fault_count: the shards lack %d of the bays\n", missing);
      return 2;
    }
  }
  std::mutex mu;
  std::FILE* cache = a.cache.empty() ? nullptr : std::fopen(a.cache.c_str(), "a");
  std::atomic<size_t> next{0};
  int finished = 0;
  const size_t total = jobs.size();
  std::vector<std::thread> pool;
  for (int k = 0; a.merge.empty() && k < a.threads; ++k)
    pool.emplace_back([&] {
      for (size_t i = next++; i < total; i = next++) {
        const Job j = jobs[i];
        if (j.type == 0) {
          {
            std::lock_guard<std::mutex> lock(mu);
            if (sensed.count(j.site)) continue;
          }
          fp::SpreadScale centre = a.scale;
          for (const fp::SpreadRow& r : rows)
            if (r.per != "site") centre.row[r.id] = 0;
          fp::BayDraw b = fp::DrawBay(rows, a.seed, j.site, 0, centre);
          b.bay_case = fp::BayCase{"interior", false, false, 1};
          fp::RunSettings rs = fp::SettingsFor(b, ForBay(base, 9));
          rs.site = {};
          rs.drive_entry = false;
          rs.model.contact_timestep =
              0;  // task 501: the site's sensing at the count's step throughout
          const fp::Placement pl = fp::RunPlacement(fp::SampleDraw(a.seed + 1000, j.site), rs);
          std::lock_guard<std::mutex> lock(mu);
          sensed[j.site] = pl.site;
          if (cache) {
            std::fprintf(cache, "%s\n", fp::CacheLine(j.site, pl.site).c_str());
            std::fflush(cache);
          }
          continue;
        }
        fp::SiteSense ss;
        for (;;) {  // the site's sensing, a job before
          {
            std::lock_guard<std::mutex> lock(mu);
            if (out.count({j.site, j.p, j.type})) break;
            if (sensed.count(j.site)) {
              ss = sensed.at(j.site);
              break;
            }
          }
          std::this_thread::sleep_for(std::chrono::milliseconds(100));
        }
        {
          std::lock_guard<std::mutex> lock(mu);
          if (out.count({j.site, j.p, j.type})) continue;
        }
        const fp::BayDraw b = fp::DrawBay(rows, a.seed, j.site, j.p, a.scale);
        fp::RunSettings rs = fp::SettingsFor(b, ForBay(base, j.type));
        rs.site = ss;
        timespec c0, c1;
        clock_gettime(CLOCK_THREAD_CPUTIME_ID, &c0);
        const fp::Placement pl = fp::RunPlacement(b.draw, rs);
        clock_gettime(CLOCK_THREAD_CPUTIME_ID, &c1);
        fp::Outcome o;
        o.signals = pl.joint.Values();
        // Task 501: the insertion's depth and the latch, as the gates judge them.
        o.signals.insert(o.signals.end(),
                         {pl.face_gap_mm, pl.hole_spread_mm, pl.penetration_mm,
                          pl.latch_engaged ? 1.0 : 0.0, pl.latch_held ? 1.0 : 0.0,
                          pl.latch_depth_mm, pl.latch_offset_mm, pl.latch_window_mm, pl.seconds});
        o.cpu_s = (c1.tv_sec - c0.tv_sec) + 1e-9 * (c1.tv_nsec - c0.tv_nsec);
        for (const auto& rows : j.type == 8 ? every8 : every9)
          o.judged.insert(o.judged.end(), {rows[0].get(pl), rows[5].get(pl)});
        o.site = j.site;
        o.p = j.p;
        o.type = j.type;
        o.counts = pl.counts;
        o.gate = pl.gate;
        for (int k = fp::kPhases - 1; k >= 0; --k)
          if (pl.phase_s[k] > 0) {
            o.stop_phase = k + 1;
            break;
          }
        o.placed_s = pl.PlacedSeconds();
        o.release_s = pl.seconds;
        const std::vector<fp::LimitRow>& lr = j.type == 8 ? rec.lim8 : rec.lim9;
        for (int k = 0; k < fp::kLimitCount; ++k) {
          o.value[k] = lr[k].get(pl);
          o.stage[k] = lr[k].stage(pl);
        }
        std::lock_guard<std::mutex> lock(mu);
        out[{j.site, j.p, j.type}] = o;
        if (cache) {
          std::fprintf(cache, "%s\n", fp::CacheLine(o).c_str());
          std::fflush(cache);
        }
        std::fprintf(stderr, "fault_count: %d of %zu (site %d bay %d type %d)%s\n", ++finished,
                     total, j.site, j.p, j.type, fp::Within(o, lr) ? "" : " FAULT");
      }
    });
  for (auto& t : pool) t.join();
  if (cache) std::fclose(cache);

  if (a.shard_from >= 0)
    return 0;  // task 501: a shard's outcomes are its cache; --merge writes the record
  for (const Job& j : jobs)
    if (j.type != 0) {
      rec.outcomes.push_back(out.at({j.site, j.p, j.type}));
      fp::Rejudge(&rec.outcomes.back(),
                  judged);  // task 513: a cache judged on another judging (older lines: as kept)
    }
  double cpu = 0;
  int timed = 0;
  for (const fp::Outcome& o : rec.outcomes)
    if (o.cpu_s >= 0) cpu += o.cpu_s, ++timed;
  if (timed > 0)
    std::fprintf(stderr, "fault_count: %.1f CPU-s a placement over %d placed here\n", cpu / timed,
                 timed);
  const std::string text = a.band.empty() ? fp::CountRecord(rec) : fp::BandRecord(rec, base_text);
  if (a.record.empty()) {
    std::fputs(text.c_str(), stdout);
    return 0;
  }
  std::FILE* f = std::fopen(a.record.c_str(), "w");
  if (f == nullptr) {
    std::fprintf(stderr, "fault_count: cannot write %s\n", a.record.c_str());
    return 1;
  }
  std::fputs(text.c_str(), f);
  std::fclose(f);
  return 0;
}

}  // namespace

int main(int argc, char** argv) {
  std::vector<std::string> v(argv + 1, argv + argc);
  Args a;
  std::string cmd = "fault_count";
  for (size_t i = 0; i < v.size(); ++i) {
    const std::string& s = v[i];
    const bool more = i + 1 < v.size();
    std::string key;
    double x;
    bool echo = true;
    if (s == "--bays" && more)
      a.bays = std::atoi(v[++i].c_str());
    else if (s == "--seed" && more)
      a.seed = static_cast<unsigned>(std::atol(v[++i].c_str()));
    else if (s == "--threads" && more) {
      a.threads = std::max(1, std::atoi(v[++i].c_str()));
      echo = false;
    } else if (s == "--table" && more)
      a.table = v[++i];
    else if (s == "--record" && more) {
      a.record = v[++i];
      echo = false;
    } else if (s == "--cache" && more) {
      a.cache = v[++i];
      echo = false;
    } else if (s == "--zero")
      a.scale.all = 0;
    else if (s == "--scale" && more && KeyValue(v[i + 1], &key, &x)) {
      ++i;
      if (key == "all")
        a.scale.all = x;
      else
        a.scale.row[key] = x;
    } else if (s == "--fix" && more && KeyValue(v[i + 1], &key, &x)) {
      ++i;
      a.scale.fixed[key] = x;
    } else if (s == "--case" && more)
      a.only_case = v[++i];
    else if (s == "--type" && more)
      a.only_type = std::atoi(v[++i].c_str());
    else if (s == "--dt" && more)
      a.dt_ms = std::atof(v[++i].c_str());
    else if (s == "--judge" && more &&
             (v[i + 1] == "raw" || v[i + 1] == "cfc60" || v[i + 1] == "frame"))
      a.judge = v[++i];
    else if (s == "--contact-dt" && more)
      a.contact_dt_ms = std::atof(v[++i].c_str());
    else if (s == "--shard" && more &&
             std::sscanf(v[i + 1].c_str(), "%d:%d", &a.shard_from, &a.shard_to) == 2 &&
             a.shard_from >= 0 && a.shard_to > a.shard_from) {
      ++i;
      echo = false;
    } else if (s == "--merge" && more) {
      a.merge.push_back(v[++i]);
      echo = false;
    } else if (s == "--band" && more) {
      a.band = v[++i];
      echo = false;
      cmd += " --band <the count's record>";
    } else
      return Usage();
    if (echo) {
      cmd += " " + s;
      if (s != "--zero") cmd += " " + v[i];
    }
  }
  if (a.bays <= 0 && a.band.empty()) return Usage();
  if (a.shard_from >= 0 && (a.cache.empty() || !a.merge.empty())) return Usage();
  a.command = cmd;
  return Run(a);
}
