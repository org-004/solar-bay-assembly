// Task 414: the spreads a site leaves a placement under, one table
// (field_placement/faults/spreads.csv, a row each with its distribution and
// basis), and the draws of a site and of a bay on it that fault_count places.
//
// A site is a reference row of 10 bays (the table's share rows: 2 onto the
// drive, 6 interior, 2 ending the row); site k's bay p is draw 10 k + p.
// Per-site rows (the tyre, the ground) are drawn once a site; every other
// row once a bay (a pile row once for each pile it enters), in the table's
// order and always all of them, so that a draw's values do not depend on
// its case, on the scale of a row or on the bay type placed (both types are
// placed on the same draw). Uniform rows: low..high; exceedance rows: the
// magnitude from the table's (value:share exceeding) points, log-linear
// between them, with a sign drawn evenly; noise rows: a sensor's sigma, not
// drawn (the scene draws the noise frame by frame). A row's value is its
// centre plus scale x (drawn - centre).
#ifndef FIELD_PLACEMENT_FAULT_SPREADS_H_
#define FIELD_PLACEMENT_FAULT_SPREADS_H_

#include <cstdint>
#include <map>
#include <string>
#include <utility>
#include <vector>

#include "field_placement/placement_model.h"
#include "field_placement/placement_run.h"

namespace cell::field_placement {

struct SpreadRow {
  std::string id, what, per, unit, distribution;
  double centre = 0, low = 0, high = 0;
  std::vector<std::pair<double, double>> points;  // exceedance: (value, share past it)
  std::string enters, basis, source;
};

// The table at `path` (CSV with a header, quoted fields), or empty with
// *error set.
std::vector<SpreadRow> ReadSpreads(const std::string& path, std::string* error);

// The case of a bay of the reference row, from the share rows.
struct BayCase {
  std::string name;  // drive_north, drive_south, interior_north, interior_south, row_end_north,
                     // row_end_south
  bool on_drive = false, row_end = false;
  int drive_side = 1;
};
// The row's bays (10 for the table's shares), and bay p's case: the drive's
// bays first, then the interior's (half each way), then the row's ends.
int RowBays(const std::vector<SpreadRow>& rows);
BayCase CaseOf(const std::vector<SpreadRow>& rows, int p);

// How far each row is spread: 1 as drawn, 0 at its centre (--zero), and a
// value fixed in place of a row's draw (--fix).
struct SpreadScale {
  double all = 1;
  std::map<std::string, double> row;    // id -> scale
  std::map<std::string, double> fixed;  // id -> value in the table's unit
  double Of(const std::string& id) const;
};

// A bay's draw: the scene's draw, its ground and tyres, its sensors, and each
// drawn value as a quantile of its spread for the count's causes (label: the
// row's id, with .a / .b / .prev for a pile row's piles; q in 0..1, 0 at the
// centre, 1 at its bound or beyond the table's last point; sign -1, 0 or 1).
struct DrawnValue {
  std::string label;
  double value = 0, q = 0;
  int sign = 0;
};
struct BayDraw {
  BayCase bay_case;
  Draw draw;
  double grade = 0, cross = 0, crest_deg = 0, pile_top = 1.47;
  double tyre_k = 0, ground_ci = 0,
         tyre_stiffness = 0;  // N/m a wheel, kN/m and MPa as drawn, and the two in series
  SensorSettings sensor;
  std::vector<DrawnValue> values;
};

BayDraw DrawBay(const std::vector<SpreadRow>& rows, std::uint32_t seed, int site, int p,
                const SpreadScale& scale);

// The scene's settings for a bay draw: `base` with the draw's ground, tyres,
// case and sensors.
RunSettings SettingsFor(const BayDraw& b, RunSettings base);

}  // namespace cell::field_placement

#endif  // FIELD_PLACEMENT_FAULT_SPREADS_H_
