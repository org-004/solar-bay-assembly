// Task 414: fault_count's outcomes and its records: a placement's outcome
// (what the record and the cache keep of it), its faults by kind, and the
// record's text (the count, or R3b's band at another physics step).
#ifndef FIELD_PLACEMENT_FAULT_RECORD_H_
#define FIELD_PLACEMENT_FAULT_RECORD_H_

#include <array>
#include <map>
#include <string>
#include <vector>

#include "field_placement/fault_spreads.h"
#include "field_placement/mode_sense.h"
#include "field_placement/placement_limits.h"

namespace cell::field_placement {

// placement_limits.h's rows (fault_count refuses to count when LimitRows has
// another number, so that no row goes uncounted). Task 486 had 19, the C16
// rows of its sun structures J and F last; task 523 took J and F off the
// rover (the owner, 2026-12-11): 17 again. ParseCacheLine still reads
// 486's 19-row cache lines, without those two rows (kWithdrawnRows).
inline constexpr int kLimitCount = 17;
inline constexpr int kWithdrawnRows = 2;
// Task 501: the count's step from P6 on, the joint's contacts (ms; 0: the
// physics step throughout).
inline constexpr double kContactDtMs = 0;  // task 501 kept 0.05 ms throughout (no step converges)
// What the net axial joint force is judged on (placement_limits.h's Judged).
// Task 501 kept each physics step's value (kRawPeak); task 513 judges it as
// the masts' along frame carries it (kFrame: its mean over 22.9 ms,
// joint_signal.h), and every judging holds a drive at its rating within it.
inline constexpr Judged kJudged = Judged::kFrame;

struct Outcome {
  int site = 0, p = 0, type = 9;
  bool counts = false;
  std::string gate;    // "" or the gate that failed
  int stop_phase = 0;  // the last phase the controller was in
  double placed_s = 0, release_s = 0;
  std::array<double, kLimitCount> value{};
  std::array<int, kLimitCount> stage{};
  // Task 501: not in the record: the joint's signals (JointSignals::Values)
  // and the placement's CPU seconds, kept in the cache for the step's study.
  std::vector<double> signals;
  double cpu_s = -1;
  // Task 513: the net axial and the drive's values on each of kJudgings
  // (axial, drive, in its order), so that a cache is judged again on any of
  // them without placing (Rejudge); empty in older caches.
  std::vector<double> judged;
};

// Task 513: the outcome's net axial and drive values (rows 0 and 5) set to
// `judged`'s, from o->judged; false (and o unchanged) when it lacks them.
bool Rejudge(Outcome* o, Judged judged);
// The record's header words for a judging.
std::string JudgedText(Judged judged);

// The cache's lines (exact: %.17g) and back.
std::string CacheLine(const Outcome& o);
bool ParseCacheLine(const std::string& line, Outcome* o);
std::string CacheLine(int site, const SiteSense& s);
bool ParseCacheLine(const std::string& line, int* site, SiteSense* s);

struct Fault {
  std::string kind;    // not inserted, not seated, not fastened, controller stopped, force limit, stroke, clearance
  std::string detail;  // the gate, or the limit with its peak
  std::string phase;   // P6, P7.2, entry, after release, ...
};
std::vector<Fault> FaultsOf(const Outcome& o, const std::vector<LimitRow>& rows);
// Every gate and every limit held (placement_limits.h's WithinLimits).
bool Within(const Outcome& o, const std::vector<LimitRow>& rows);
// R3b: the joint's contacts: a bay not inserted or past the net axial
// force's limit, or a bay within every limit whose tightest (the drive's
// force left out) is the net axial force, within 500 N of its limit.
bool AtJoint(const Outcome& o, const std::vector<LimitRow>& rows);

struct RecordInput {
  std::string command;
  unsigned seed = 1;
  int bays = 0, row_bays = 10;
  double dt_ms = 0.05;
  std::string judged;        // task 501: what the joint's forces are judged on ("": each step's value)
  double contact_dt_ms = 0;  // task 501: the step from P6 on (0: dt_ms throughout)
  std::string table_path;
  std::vector<SpreadRow> rows;
  SpreadScale scale;
  std::vector<LimitRow> lim9, lim8;
  std::vector<Outcome> outcomes;  // in (site, p, 9 then 8) order
};

// The count's record: its command and table, the spreads, a line a bay, a
// line a fault, the totals ("measure faults ..." lines, which
// kpi/field_placement.py reads), the kinds and their causes, the margins.
std::string CountRecord(const RecordInput& in);

// R3b: the record at in.dt_ms of the draws AtJoint selected in the count
// `base` (its text), each verdict beside the count's, the draws that differ
// by kind, and the figure at both steps.
std::string BandRecord(const RecordInput& in, const std::string& base);

// The bay lines of a count's record (for the band): key (site, p, type).
std::map<std::array<int, 3>, std::string> BayLines(const std::string& record);
// The bays of a count's record at the joint's contacts (AtJoint, from the
// record's bay lines).
std::vector<std::array<int, 3>> JointBays(const std::string& record);

}  // namespace cell::field_placement

#endif  // FIELD_PLACEMENT_FAULT_RECORD_H_
