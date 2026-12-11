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

// placement_limits.h's rows (task 486: 19 with the shrouds' C16; fault_count
// refuses to count when LimitRows has another number, so that no row goes uncounted).
inline constexpr int kLimitCount = 19;

struct Outcome {
  int site = 0, p = 0, type = 9;
  bool counts = false;
  std::string gate;    // "" or the gate that failed
  int stop_phase = 0;  // the last phase the controller was in
  double placed_s = 0, release_s = 0;
  std::array<double, kLimitCount> value{};
  std::array<int, kLimitCount> stage{};
};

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
