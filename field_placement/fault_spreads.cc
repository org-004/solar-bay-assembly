// Task 414: the spreads' table and the draws of fault_count (fault_spreads.h).
#include "field_placement/fault_spreads.h"

#include <algorithm>
#include <cmath>
#include <cstdlib>
#include <fstream>
#include <random>
#include <sstream>

#include "core/portable_random.h"
#include "field_placement/rover_machine.h"

namespace cell::field_placement {
namespace {

constexpr double kDegRad = 3.14159265358979323846 / 180.0;

std::vector<std::string> CsvFields(const std::string& line) {
  std::vector<std::string> out(1);
  bool quoted = false;
  for (size_t i = 0; i < line.size(); ++i) {
    const char c = line[i];
    if (quoted) {
      if (c == '"' && i + 1 < line.size() && line[i + 1] == '"') {
        out.back() += '"';
        ++i;
      } else if (c == '"') {
        quoted = false;
      } else {
        out.back() += c;
      }
    } else if (c == '"') {
      quoted = true;
    } else if (c == ',') {
      out.emplace_back();
    } else if (c != '\r') {
      out.back() += c;
    }
  }
  return out;
}

double Number(const std::string& s) { return s.empty() ? 0.0 : std::strtod(s.c_str(), nullptr); }

const SpreadRow* Find(const std::vector<SpreadRow>& rows, const std::string& id) {
  for (const SpreadRow& r : rows)
    if (r.id == id) return &r;
  return nullptr;
}

// The magnitude whose share of draws past it is u (u in (0, 1]).
double Exceeding(const SpreadRow& r, double u) {
  double x0 = 0, p0 = 1;
  for (const auto& [x1, p1] : r.points) {
    if (u >= p1) return x0 + (x1 - x0) * std::log(u / p0) / std::log(p1 / p0);
    x0 = x1;
    p0 = p1;
  }
  return x0;
}

// The share of draws less extreme than a magnitude x (for the causes).
double ExceedQuantile(const SpreadRow& r, double x) {
  double x0 = 0, p0 = 1;
  for (const auto& [x1, p1] : r.points) {
    if (x <= x1) return 1 - p0 * std::exp(std::log(p1 / p0) * (x - x0) / (x1 - x0));
    x0 = x1;
    p0 = p1;
  }
  return 1;
}

}  // namespace

std::vector<SpreadRow> ReadSpreads(const std::string& path, std::string* error) {
  std::ifstream in(path);
  if (!in) {
    *error = "cannot read " + path;
    return {};
  }
  std::string line;
  std::getline(in, line);
  const std::vector<std::string> head = CsvFields(line);
  const std::vector<std::string> want = {"id",           "what",   "per",   "unit",
                                         "distribution", "centre", "low",   "high",
                                         "points",       "enters", "basis", "source"};
  if (head != want) {
    *error = path + ": the header is not " +
             "id,what,per,unit,distribution,centre,low,high,points,enters,basis,source";
    return {};
  }
  std::vector<SpreadRow> rows;
  while (std::getline(in, line)) {
    if (line.empty()) continue;
    const std::vector<std::string> f = CsvFields(line);
    if (f.size() != want.size()) {
      *error = path + ": a row of " + std::to_string(f.size()) + " fields: " + line.substr(0, 40);
      return {};
    }
    SpreadRow r;
    r.id = f[0];
    r.what = f[1];
    r.per = f[2];
    r.unit = f[3];
    r.distribution = f[4];
    r.centre = Number(f[5]);
    r.low = Number(f[6]);
    r.high = Number(f[7]);
    std::stringstream pts(f[8]);
    for (std::string pt; std::getline(pts, pt, ';');) {
      const size_t colon = pt.find(':');
      if (colon != std::string::npos)
        r.points.emplace_back(Number(pt.substr(0, colon)), Number(pt.substr(colon + 1)));
    }
    r.enters = f[9];
    r.basis = f[10];
    r.source = f[11];
    const std::string& d = r.distribution;
    if (d != "uniform" && d != "exceedance" && d != "noise" && d != "share") {
      *error = path + ": row " + r.id + ": unknown distribution " + d;
      return {};
    }
    if (r.basis != "pub" && r.basis != "der" && r.basis != "ours") {
      *error = path + ": row " + r.id + ": basis is pub, der or ours, not " + r.basis;
      return {};
    }
    rows.push_back(r);
  }
  for (const char* id : {"case_drive",
                         "case_interior",
                         "case_row_end",
                         "stop_across",
                         "stop_along",
                         "stop_heading",
                         "stop_pitch",
                         "pile_along",
                         "pile_across",
                         "pile_top",
                         "pile_plumb_along",
                         "pile_plumb_across",
                         "pile_twist",
                         "drive_post_along",
                         "drive_post_across",
                         "drive_post_top",
                         "placed_roll",
                         "latch_hole_d",
                         "latch_hole_around",
                         "latch_hole_along",
                         "latch_pin_around",
                         "latch_pin_along",
                         "grade",
                         "cross",
                         "undulation",
                         "pile_height",
                         "tyre_k",
                         "ground_ci",
                         "sensor_neck",
                         "sensor_angle",
                         "sensor_saddle",
                         "sensor_pin",
                         "sensor_coarse",
                         "sensor_coarse_angle"})
    if (Find(rows, id) == nullptr) {
      *error = path + ": no row " + id;
      return {};
    }
  return rows;
}

int RowBays(const std::vector<SpreadRow>& rows) {
  return static_cast<int>(std::lround(Find(rows, "case_drive")->centre +
                                      Find(rows, "case_interior")->centre +
                                      Find(rows, "case_row_end")->centre));
}

BayCase CaseOf(const std::vector<SpreadRow>& rows, int p) {
  const int drive = static_cast<int>(std::lround(Find(rows, "case_drive")->centre));
  const int interior = static_cast<int>(std::lround(Find(rows, "case_interior")->centre));
  BayCase c;
  auto way = [](int k, int n) {
    return 2 * k < n ? 1 : -1;
  };  // the first half north, the rest south
  if (p < drive) {
    c.on_drive = true;
    c.drive_side = way(p, drive);
    c.name = c.drive_side > 0 ? "drive_north" : "drive_south";
  } else if (p < drive + interior) {
    c.drive_side = way(p - drive, interior);
    c.name = c.drive_side > 0 ? "interior_north" : "interior_south";
  } else {
    c.row_end = true;
    c.drive_side = way(p - drive - interior, RowBays(rows) - drive - interior);
    c.name = c.drive_side > 0 ? "row_end_north" : "row_end_south";
  }
  return c;
}

double SpreadScale::Of(const std::string& id) const {
  const auto it = row.find(id);
  return it == row.end() ? all : it->second;
}

BayDraw DrawBay(const std::vector<SpreadRow>& rows, std::uint32_t seed, int site, int p,
                const SpreadScale& scale) {
  std::mt19937 site_rng(seed * 1000003u + static_cast<std::uint32_t>(site) * 7919u + 29u);
  std::mt19937 bay_rng(seed * 1000003u + static_cast<std::uint32_t>(site * 100 + p) * 104729u +
                       31u);
  BayDraw b;
  b.bay_case = CaseOf(rows, p);
  std::map<std::string, std::vector<double>> v;  // each row's values, a pile row's one a pile
  for (const SpreadRow& r : rows) {
    if (r.distribution == "share") continue;
    const double s = scale.Of(r.id);
    const auto fixed = scale.fixed.find(r.id);
    if (r.distribution == "noise") {
      v[r.id] = {fixed != scale.fixed.end() ? fixed->second : r.centre * s};
      continue;
    }
    std::mt19937& rng = r.per == "site" ? site_rng : bay_rng;
    const int n = r.per == "pile" ? 3 : 1;  // piles A, B and the previous bay's
    for (int k = 0; k < n; ++k) {
      double x;
      int sign = 0;
      double q;
      if (r.id == "ground_ci") {  // the ground's compliance scaled: CI / scale, rigid at 0; softer
                                  // is farther out
        const double u = UniformReal(rng, r.low, r.high);
        x = s > 0 ? u / s : 0;
        q = (r.high - u) / (r.high - r.low);
        sign = -1;
      } else if (r.distribution == "uniform") {
        const double u = UniformReal(rng, r.low, r.high);
        x = r.centre + s * (u - r.centre);
        const double half = std::max(r.high - r.centre, r.centre - r.low);
        q = half > 0 ? std::abs(u - r.centre) / half : 0;
        sign = u > r.centre ? 1 : u < r.centre ? -1 : 0;
      } else {                                    // exceedance
        const double u = 1.0 - UniformUnit(rng);  // (0, 1]
        sign = UniformUnit(rng) < 0.5 ? 1 : -1;
        const double m = Exceeding(r, u);
        x = r.centre + s * sign * m;
        q = ExceedQuantile(r, m);
      }
      if (fixed != scale.fixed.end()) x = fixed->second;
      v[r.id].push_back(x);
      const char* pile[3] = {".a", ".b", ".prev"};
      b.values.push_back({r.id + (n > 1 ? pile[k] : ""), x, q, sign});
    }
  }
  auto one = [&v](const char* id) { return v.at(id)[0]; };
  auto pile = [&v](const char* id, int k) { return v.at(id)[k]; };
  Draw& d = b.draw;
  d.rover_x = one("stop_across") / 1e3;
  d.rover_y = one("stop_along") / 1e3;
  d.heading = one("stop_heading") * kDegRad;
  d.pitch = one("stop_pitch") * kDegRad;
  const bool drive = b.bay_case.on_drive;
  d.pile_a_y = (drive ? one("drive_post_along") : pile("pile_along", 0)) / 1e3;
  d.pile_a_x = (drive ? one("drive_post_across") : pile("pile_across", 0)) / 1e3;
  d.pile_a_z = (drive ? one("drive_post_top") : pile("pile_top", 0)) / 1e3;
  d.pile_b_y = pile("pile_along", 1) / 1e3;
  d.pile_b_x = pile("pile_across", 1) / 1e3;
  d.pile_b_z = pile("pile_top", 1) / 1e3;
  d.prev_x = pile("pile_across", 2) / 1e3;
  d.prev_z = pile("pile_top", 2) / 1e3;
  // A post's plumb across the row rolls its saddle about the seated tube's
  // axis; its plumb along the row and its twist are drawn but taken by the
  // bearing (the table's enters column: Trina's half-sphere seat and NX's pin
  // bearing turn with the tube; the scene's 0.3 m V would wedge the tube 5-13
  // mm high at 3 deg and 5 deg, a fault of the V, not of the site).
  if (!drive) d.pile_a_lean_across = pile("pile_plumb_across", 0) * kDegRad;
  d.pile_b_lean_across = pile("pile_plumb_across", 1) * kDegRad;
  d.neck_roll = one("placed_roll") * kDegRad;
  d.end_fixity = 0;  // the row's support (task 305) does not read it
  d.neck_hole_d = one("latch_hole_d") / 1e3;
  d.neck_hole_x = one("latch_hole_around") / 1e3;
  d.neck_hole_y = one("latch_hole_along") / 1e3;
  d.pin_x = one("latch_pin_around") / 1e3;
  d.pin_y = one("latch_pin_along") / 1e3;
  b.grade = one("grade") / 100;
  b.cross = one("cross") / 100;
  b.crest_deg = one("undulation");
  b.pile_top = one("pile_height");
  b.tyre_k = one("tyre_k");
  b.ground_ci = one("ground_ci");
  b.tyre_stiffness = OnGround(b.tyre_k * 1e3, b.ground_ci);
  {  // the tyre on its ground, for the causes: 0 at the stiffest (235 kN/m on rigid ground), 1 at
     // the softest
    const double hi = 235e3, lo = OnGround(195e3, 0.5);
    b.values.push_back({"tyre_on_ground", b.tyre_stiffness / 1e3,
                        std::clamp((hi - b.tyre_stiffness) / (hi - lo), 0.0, 1.0),
                        b.tyre_stiffness < 215e3 ? -1 : 1});
  }
  SensorSettings& sn = b.sensor;
  sn.neck_sigma = one("sensor_neck") / 1e3;
  sn.angle_sigma_deg = one("sensor_angle");
  sn.saddle_sigma = one("sensor_saddle") / 1e3;
  sn.pin_sigma = one("sensor_pin") / 1e3;
  sn.coarse_sigma = one("sensor_coarse") / 1e3;
  sn.coarse_angle_deg = one("sensor_coarse_angle");
  return b;
}

RunSettings SettingsFor(const BayDraw& b, RunSettings base) {
  ModelSettings& m = base.model;
  m.grade = b.grade;
  m.cross = b.cross;
  m.crest_deg = b.crest_deg;
  m.pile_top = b.pile_top;
  m.tyre_stiffness = b.tyre_stiffness;
  m.tyre_zeta = TyreZetaFor(b.tyre_stiffness);
  m.on_drive = b.bay_case.on_drive;
  m.drive_side = b.bay_case.drive_side;
  m.row_end = b.bay_case.row_end;
  const SensorSettings keep = base.sensor;
  base.sensor = b.sensor;
  base.sensor.frame_period = keep.frame_period;
  base.sensor.latency = keep.latency;
  base.sensor.coarse_capture = keep.coarse_capture;
  return base;
}

}  // namespace cell::field_placement
