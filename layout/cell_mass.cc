// The whole cell's mass in transit on a scorecard (layout/cell_mass.h).
#include "layout/cell_mass.h"

#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <iterator>
#include <map>
#include <optional>
#include <string>
#include <vector>

#include "bay/flat_rack.h"
#include "layout/scorecard.h"

namespace cell::layout {
namespace {

const char* const kHeader[] = {"layouts", "platform", "category", "item", "qty",
                               "unit_kg", "basis",    "source",   "url",  "sizing"};
constexpr int kColumns = 10;

// The names this file adds to a card, so that applying again replaces them.
const char* const kAdded[] = {"transit_load_a_kg",  "transit_load_b_kg",     "assumed_kg",
                              "assumed_kg_derived", "assumed_kg_ours",       "robotics_in_transit_kg"};
const char* const kMass = "mass_in_transit_kg";
const char* const kSecondsGate = "s_per_module";

double Round1(double v) {
  const double r = std::round(v * 10.0) / 10.0;
  return r == 0.0 ? 0.0 : r;
}

std::string Fixed(double v, int decimals) {
  char buf[64];
  std::snprintf(buf, sizeof(buf), "%.*f", decimals, v);
  return buf;
}

// The records of a CSV text (RFC 4180: quoted fields, "" inside quotes).
// Nothing, with *error, when a quote is left open.
std::optional<std::vector<std::vector<std::string>>> Records(const std::string& text,
                                                             std::string* error) {
  std::vector<std::vector<std::string>> out;
  std::vector<std::string> record;
  std::string field;
  bool quoted = false, any = false;
  for (size_t i = 0; i < text.size(); ++i) {
    const char c = text[i];
    if (quoted) {
      if (c == '"' && i + 1 < text.size() && text[i + 1] == '"') {
        field += '"';
        ++i;
      } else if (c == '"') {
        quoted = false;
      } else {
        field += c;
      }
      continue;
    }
    if (c == '"') {
      quoted = true;
      any = true;
    } else if (c == ',') {
      record.push_back(field);
      field.clear();
      any = true;
    } else if (c == '\n' || c == '\r') {
      if (c == '\r' && i + 1 < text.size() && text[i + 1] == '\n') ++i;
      if (any || !field.empty()) {
        record.push_back(field);
        out.push_back(record);
      }
      record.clear();
      field.clear();
      any = false;
    } else {
      field += c;
      any = true;
    }
  }
  if (quoted) {
    *error = "a quoted field is not closed";
    return std::nullopt;
  }
  if (any || !field.empty()) {
    record.push_back(field);
    out.push_back(record);
  }
  return out;
}

std::vector<std::string> Words(const std::string& s) {
  std::vector<std::string> out;
  std::string w;
  for (char c : s + " ") {
    if (c == ' ' || c == '\t') {
      if (!w.empty()) out.push_back(w);
      w.clear();
    } else {
      w += c;
    }
  }
  return out;
}

bool Positive(const std::string& s, double* v) {
  char* end = nullptr;
  *v = std::strtod(s.c_str(), &end);
  return !s.empty() && end == s.c_str() + s.size() && std::isfinite(*v) && *v > 0.0;
}

Measure MakeKg(const std::string& name, const std::string& rank, std::optional<double> value,
               const std::string& basis) {
  Measure m;
  m.name = name;
  m.rank = rank;
  m.value = value;
  m.unit = "kg";
  m.better = "lower";
  m.known = "counted";
  m.basis = basis;
  return m;
}

// A kilogram figure that is held to a gate, not lowered (the owner, 2026-12-09).
Measure Gated(Measure m) {
  m.better = "gate";
  return m;
}

Gate LoadGate(const std::string& name, double kg, const std::string& platform) {
  Gate g;
  g.name = name;
  g.figure = Round1(kg);
  g.limit = kTransitGateKg;
  g.unit = "kg";
  g.holds = "<=";
  g.pass = g.figure <= g.limit;
  g.basis = "platform " + platform +
            "'s rows of rover_cell/mass/rows.csv against the owner's gate for one platform on its "
            "own 20 ft truck (2026-12-09; run 413: a tandem low-deck rollback's drive tandem)";
  return g;
}

bool Added(const std::string& name) {
  return std::any_of(std::begin(kAdded), std::end(kAdded),
                     [&](const char* n) { return name == n; });
}

}  // namespace

std::string CellMassPath() {
  const char* path = std::getenv("CELL_MASS");
  return path != nullptr && path[0] != '\0' ? path : "rover_cell/mass/rows.csv";
}

std::optional<std::vector<CellMassRow>> LoadCellMass(const std::string& path,
                                                     std::string* error) {
  std::ifstream file(path, std::ios::binary);
  if (!file) {
    *error = "cannot read " + path;
    return std::nullopt;
  }
  const std::string text((std::istreambuf_iterator<char>(file)), std::istreambuf_iterator<char>());
  const auto records = Records(text, error);
  if (!records) {
    *error = path + ": " + *error;
    return std::nullopt;
  }
  if (records->empty() ||
      records->front() != std::vector<std::string>(std::begin(kHeader), std::end(kHeader))) {
    *error = path + ": the header is not layouts,platform,category,item,qty,unit_kg,basis,"
                    "source,url,sizing";
    return std::nullopt;
  }
  std::vector<CellMassRow> rows;
  for (size_t i = 1; i < records->size(); ++i) {
    const std::vector<std::string>& r = (*records)[i];
    const std::string at = path + ", record " + std::to_string(i + 1) + ": ";
    if (static_cast<int>(r.size()) != kColumns) {
      *error = at + std::to_string(r.size()) + " fields, not " + std::to_string(kColumns);
      return std::nullopt;
    }
    CellMassRow row;
    row.layouts = Words(r[0]);
    row.platform = r[1];
    row.category = r[2];
    row.item = r[3];
    double qty = 0.0;
    row.basis = r[6];
    row.source = r[7];
    row.url = r[8];
    row.sizing = r[9];
    if (row.layouts.empty()) *error = at + "no layout";
    if (row.platform != "a" && row.platform != "b") *error = at + "platform is not a or b";
    if (row.item.empty() || row.source.empty()) *error = at + "an item and its source are needed";
    if (!Positive(r[4], &qty) || std::floor(qty) != qty) *error = at + "qty is not an integer > 0";
    if (!Positive(r[5], &row.unit_kg)) *error = at + "unit_kg is not a number > 0";
    if (row.basis != "published" && row.basis != "derived" && row.basis != "ours") {
      *error = at + "basis is not published, derived or ours";
    }
    if (!error->empty()) return std::nullopt;
    row.qty = static_cast<int>(qty);
    rows.push_back(row);
  }
  return rows;
}

std::vector<CellMassRow> CellMassOf(const std::vector<CellMassRow>& rows,
                                    const std::string& layout) {
  auto of = [&](const std::string& name) {
    std::vector<CellMassRow> out;
    for (const CellMassRow& r : rows) {
      if (std::find(r.layouts.begin(), r.layouts.end(), name) != r.layouts.end()) out.push_back(r);
    }
    return out;
  };
  std::vector<CellMassRow> own = of(layout);
  const std::string twin = "_m8";
  if (own.empty() && layout.size() > twin.size() &&
      layout.compare(layout.size() - twin.size(), twin.size(), twin) == 0) {
    own = of(layout.substr(0, layout.size() - twin.size()));
  }
  return own;
}

void ApplyCellMass(Scorecard* card, const std::vector<CellMassRow>& rows) {
  auto measure = std::find_if(card->measures.begin(), card->measures.end(),
                              [](const Measure& m) { return m.name == kMass; });
  const bool had = std::any_of(card->measures.begin(), card->measures.end(),
                               [](const Measure& m) { return Added(m.name); });
  if (rows.empty() && !had) {
    // The robotics-only figure stays a figure beside its gate (2026-12-09).
    if (measure != card->measures.end()) {
      measure->rank = "beside";
      measure->better = "gate";
    }
    return;
  }
  // The robotics-only figure, from the card's own parts (layout/scorecard.h).
  double robotics = 0.0;
  for (const MassPart& p : card->mass_in_transit) robotics += p.mass_kg;
  robotics = Round1(robotics);
  card->measures.erase(std::remove_if(card->measures.begin(), card->measures.end(),
                                      [](const Measure& m) { return Added(m.name); }),
                       card->measures.end());
  card->gates.erase(std::remove_if(card->gates.begin(), card->gates.end(),
                                   [](const Gate& g) {
                                     return g.name == kSecondsGate || Added(g.name);
                                   }),
                    card->gates.end());
  card->cell_mass.clear();
  measure = std::find_if(card->measures.begin(), card->measures.end(),
                         [](const Measure& m) { return m.name == kMass; });
  if (measure == card->measures.end()) return;
  // Where the mass gate is (or goes back to).
  size_t at_gate = std::min<size_t>(2, card->gates.size());
  for (size_t i = 0; i < card->gates.size(); ++i) {
    if (card->gates[i].name == "least_clearance_m" || card->gates[i].name == "least_work_clearance_m") {
      at_gate = i + 1;
    }
  }
  auto mass_gate = std::find_if(card->gates.begin(), card->gates.end(),
                                [](const Gate& g) { return g.name == kMass; });
  if (mass_gate != card->gates.end()) {
    at_gate = static_cast<size_t>(mass_gate - card->gates.begin());
    card->gates.erase(mass_gate);
  }
  if (rows.empty()) {
    // The robotics-only figure and gate, as ComputeScorecard makes them.
    *measure = Gated(MakeKg(kMass, "beside", robotics,
                            "the transport row's parts less infed parts (owner's definition)"));
    Gate g;
    g.name = kMass;
    g.figure = robotics;
    g.limit = flat_rack::kTransitMassLimitKg;
    g.unit = "kg";
    g.holds = "<=";
    g.pass = g.figure <= g.limit;
    g.basis = "the owner's gate for one platform on its own truck, 10,700 kg (2026-12-09; run 413: "
        "a tandem low-deck rollback's drive tandem)";
    card->gates.insert(card->gates.begin() + static_cast<long>(at_gate), g);
  } else {
    std::map<std::string, double> platform, basis;
    for (const CellMassRow& r : rows) {
      CellMassPart p;
      p.platform = r.platform;
      p.category = r.category;
      p.item = r.item;
      p.qty = r.qty;
      p.unit_kg = r.unit_kg;
      p.kg = std::round(r.qty * r.unit_kg * 1000.0) / 1000.0;  // To the gram.
      p.basis = r.basis;
      card->cell_mass.push_back(p);
      platform[r.platform] += r.qty * r.unit_kg;
      basis[r.basis] += r.qty * r.unit_kg;
    }
    const double a = Round1(platform["a"]), b = Round1(platform["b"]);
    const double total = Round1(platform["a"] + platform["b"]);
    const double derived = Round1(basis["derived"]), ours = Round1(basis["ours"]);
    const double published = Round1(basis["published"]);
    // The seconds gate, over the mix (a card of 9 modules with its twin).
    std::optional<double> seconds;
    if (card->mix) {
      for (const Measure& m : card->mix->measures) {
        if (m.name == kSecondsGate && m.value) seconds = m.value;
      }
    }
    const std::string of = std::to_string(rows.size()) + " rows of rover_cell/mass/rows.csv";
    *measure = MakeKg(kMass, "beside", total,
                      "the whole cell in transit, everything counted: the sum of its " + of +
                          "; published " + Fixed(published, 1) + ", derived " + Fixed(derived, 1) +
                          ", ours " + Fixed(ours, 1) +
                          " kg; no generator (the cell runs on site power); a gate on each "
                          "platform since 2026-12-09, not a measure to lower");
    measure->better = "gate";
    const std::vector<Measure> beside = {
        Gated(MakeKg("transit_load_a_kg", "beside", a,
                     "platform a's rows (its skid and all it carries)")),
        Gated(MakeKg("transit_load_b_kg", "beside", b,
                     "platform b's rows (its skid and all it carries)")),
        MakeKg("assumed_kg", "P1", Round1(basis["derived"] + basis["ours"]),
               "kilograms whose basis is not published: derived " + Fixed(derived, 1) + " + ours " +
                   Fixed(ours, 1)),
        MakeKg("assumed_kg_derived", "beside", derived,
               "basis derived: computed from published inputs by our rule (pedestals, skid members)"),
        MakeKg("assumed_kg_ours", "beside", ours, "basis ours: an estimate with its reasoning"),
        Gated(MakeKg("robotics_in_transit_kg", "beside", robotics,
                     "the figure counted before task 329: the checker's transport row less infed "
                     "parts (arms, tools, items), no skid, controller, cabling or power")),
    };
    card->measures.insert(measure + 1, beside.begin(), beside.end());
    const std::vector<Gate> loads = {LoadGate("transit_load_a_kg", a, "a"),
                                     LoadGate("transit_load_b_kg", b, "b")};
    card->gates.insert(card->gates.begin() + static_cast<long>(at_gate), loads.begin(), loads.end());
    if (seconds) {
      Gate g;
      g.name = kSecondsGate;
      g.figure = *seconds;
      g.limit = kSecondsAModuleGate;
      g.unit = "s";
      g.holds = "<";
      g.pass = *seconds < kSecondsAModuleGate;
      g.basis = "seconds a module over the mix (three bays of 8 and three of 9), the owner's gate "
                "(2026-12-08)";
      card->gates.push_back(g);
    }
  }
  card->pass = true;
  for (const Gate& g : card->gates) card->pass = card->pass && g.pass;
}

bool ApplyCellMassFile(Scorecard* card, std::string* error) {
  const std::optional<std::vector<CellMassRow>> rows = LoadCellMass(CellMassPath(), error);
  if (!rows) return false;
  ApplyCellMass(card, CellMassOf(*rows, card->layout));
  return true;
}

std::string CellMassText(const Scorecard& card) {
  if (card.cell_mass.empty()) return "";
  std::map<std::string, std::map<std::string, double>> sums;  // platform -> basis -> kg
  for (const CellMassPart& p : card.cell_mass) sums[p.platform][p.basis] += p.kg;
  std::string out = "\n# the whole cell in transit by platform and basis, kg (rover_cell/mass/rows.csv)\n";
  for (const auto& [platform, by] : sums) {
    double all = 0.0;
    std::string parts;
    for (const auto& [basis, kg] : by) {
      all += kg;
      parts += "  " + basis + " " + Fixed(kg, 1);
    }
    out += "platform " + platform + "  " + Fixed(all, 1) + parts + "\n";
  }
  out += "# rows: platform, category, item, qty x unit kg = kg, basis\n";
  for (const CellMassPart& p : card.cell_mass) {
    out += p.platform + "  " + p.category + "  " + p.item + "  " + std::to_string(p.qty) + " x " +
           Fixed(p.unit_kg, 2) + " = " + Fixed(p.kg, 2) + "  " + p.basis + "\n";
  }
  return out;
}

}  // namespace cell::layout
