// The fault count's tables and draws. See physics/fault_table.h.

#include "physics/fault_table.h"

#include <cmath>
#include <cstdint>
#include <fstream>
#include <random>
#include <regex>
#include <set>
#include <sstream>

#include "core/portable_random.h"
#include "layout/layout_sha256.h"

namespace cell::layout {

std::string DisturbanceRow::EntersKind() const {
  const size_t colon = enters.find(':');
  return colon == std::string::npos ? enters : enters.substr(0, colon);
}

std::string DisturbanceRow::Target() const {
  const size_t colon = enters.find(':');
  return colon == std::string::npos ? "" : enters.substr(colon + 1);
}

const DisturbanceRow* FaultTables::Row(const std::string& id) const {
  for (const DisturbanceRow& r : rows) {
    if (r.id == id) return &r;
  }
  return nullptr;
}

const CaptureRow* FaultTables::Capture(const std::string& id) const {
  for (const CaptureRow& c : captures) {
    if (c.id == id) return &c;
  }
  return nullptr;
}

const FaultKindRow* FaultTables::Kind(const std::string& kind) const {
  for (const FaultKindRow& k : kinds) {
    if (k.kind == kind) return &k;
  }
  return nullptr;
}

std::optional<std::vector<std::vector<std::string>>> ParseCsv(const std::string& text,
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
    } else if (c == '\n') {
      if (any || !field.empty()) {
        record.push_back(field);
        out.push_back(record);
      }
      record.clear();
      field.clear();
      any = false;
    } else if (c != '\r') {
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

namespace {

std::optional<std::string> ReadText(const std::string& path, std::string* error) {
  std::ifstream in(path, std::ios::binary);
  if (!in) {
    *error = "cannot read " + path;
    return std::nullopt;
  }
  std::stringstream s;
  s << in.rdbuf();
  return s.str();
}

// The table's records as maps by its header's names; nothing on a fault.
std::optional<std::vector<std::map<std::string, std::string>>> Table(
    const std::string& path, const std::vector<std::string>& columns, std::string* error) {
  const std::optional<std::string> text = ReadText(path, error);
  if (!text) return std::nullopt;
  const auto records = ParseCsv(*text, error);
  if (!records) {
    *error = path + ": " + *error;
    return std::nullopt;
  }
  if (records->empty() || (*records)[0] != columns) {
    std::string want;
    for (const std::string& c : columns) want += (want.empty() ? "" : ",") + c;
    *error = path + ": the header must be " + want;
    return std::nullopt;
  }
  std::vector<std::map<std::string, std::string>> out;
  for (size_t i = 1; i < records->size(); ++i) {
    const std::vector<std::string>& r = (*records)[i];
    if (r.size() != columns.size()) {
      *error = path + ": record " + std::to_string(i + 1) + " has " + std::to_string(r.size()) +
               " fields, not " + std::to_string(columns.size());
      return std::nullopt;
    }
    std::map<std::string, std::string> m;
    for (size_t k = 0; k < columns.size(); ++k) m[columns[k]] = r[k];
    out.push_back(m);
  }
  return out;
}

bool Number(const std::string& s, double* out) {
  if (s.empty()) return false;
  char* end = nullptr;
  *out = std::strtod(s.c_str(), &end);
  return end != nullptr && *end == '\0';
}

// FNV-1a, 64 bits.
std::uint64_t Hash(const std::string& s) {
  std::uint64_t h = 1469598103934665603ULL;
  for (const unsigned char c : s) {
    h ^= c;
    h *= 1099511628211ULL;
  }
  return h;
}

}  // namespace

std::optional<FaultTables> ReadFaultTables(const std::string& dir, std::string* error,
                                           const std::string& rows_file) {
  FaultTables t;
  const std::string rows_path = dir + "/" + rows_file;
  const std::string captures_path = dir + "/captures.csv";
  const std::string kinds_path = dir + "/fault_kinds.csv";
  const auto rows = Table(rows_path,
                          {"id", "what", "per", "unit", "distribution", "spread", "enters", "basis",
                           "source"},
                          error);
  if (!rows) return std::nullopt;
  const std::set<std::string> pers = {"operation", "arm_bay", "module", "module_side",
                                      "rail", "pallet", "platform", "bay"};
  const std::set<std::string> enters = {"physics", "outcome", "tack", "corrected", "left_out"};
  const std::set<std::string> bases = {"published", "derived", "ours"};
  std::set<std::string> ids;
  for (const auto& m : *rows) {
    DisturbanceRow r;
    r.id = m.at("id");
    r.what = m.at("what");
    r.per = m.at("per");
    r.unit = m.at("unit");
    r.distribution = m.at("distribution");
    r.enters = m.at("enters");
    r.basis = m.at("basis");
    r.source = m.at("source");
    const std::string at = rows_path + ", row " + r.id + ": ";
    if (r.id.empty() || !ids.insert(r.id).second) {
      *error = at + "an id must be given once";
      return std::nullopt;
    }
    if (!Number(m.at("spread"), &r.spread) || r.spread < 0.0) {
      *error = at + "the spread must be a number at least 0";
      return std::nullopt;
    }
    if (!pers.count(r.per)) {
      *error = at + "unknown per '" + r.per + "'";
      return std::nullopt;
    }
    std::smatch weibull;
    if (std::regex_match(r.distribution, weibull,
                         std::regex(R"(weibull ([0-9.]+) ([0-9.]+))"))) {
      r.distribution = "weibull";
      r.shape = std::stod(weibull[1].str());
      r.scale = std::stod(weibull[2].str());
      if (!(r.shape > 0.0) || !(r.scale > 0.0)) {
        *error = at + "a weibull needs a positive shape and scale";
        return std::nullopt;
      }
    }
    if (r.distribution == "bernoulli" && r.spread > 1.0) {
      *error = at + "a bernoulli's spread is a probability, at most 1";
      return std::nullopt;
    }
    if (r.distribution != "uniform" && r.distribution != "normal" && r.distribution != "none" &&
        r.distribution != "weibull" && r.distribution != "bernoulli") {
      *error = at + "unknown distribution '" + r.distribution + "'";
      return std::nullopt;
    }
    if (!enters.count(r.EntersKind())) {
      *error = at + "unknown enters '" + r.enters + "'";
      return std::nullopt;
    }
    if ((r.EntersKind() == "physics" || r.EntersKind() == "outcome") &&
        (r.Target().empty() || r.distribution == "none")) {
      *error = at + "a row that enters physics or an outcome needs a target and a distribution";
      return std::nullopt;
    }
    if (r.EntersKind() == "tack" && r.Target().empty()) {
      *error = at + "a row that enters the tacked stage needs a target";
      return std::nullopt;
    }
    if (!bases.count(r.basis) || r.source.empty()) {
      *error = at + "the basis must be published, derived or ours, with a source";
      return std::nullopt;
    }
    t.rows.push_back(r);
  }
  const auto captures = Table(captures_path, {"id", "value", "unit", "basis", "source"}, error);
  if (!captures) return std::nullopt;
  for (const auto& m : *captures) {
    CaptureRow c;
    c.id = m.at("id");
    c.unit = m.at("unit");
    c.basis = m.at("basis");
    c.source = m.at("source");
    if (!Number(m.at("value"), &c.value) || !(c.value > 0.0) || !bases.count(c.basis)) {
      *error = captures_path + ", " + c.id + ": a positive value and a basis are needed";
      return std::nullopt;
    }
    t.captures.push_back(c);
  }
  const auto kinds =
      Table(kinds_path, {"kind", "what", "shown_by", "outcome", "status", "needs"}, error);
  if (!kinds) return std::nullopt;
  for (const auto& m : *kinds) {
    FaultKindRow k{m.at("kind"), m.at("what"), m.at("shown_by"),
                   m.at("outcome"), m.at("status"), m.at("needs")};
    const bool outcome = k.outcome == "recovered" || k.outcome == "line_stops" || k.outcome == "spoilt";
    const bool status = k.status == "counted" || (k.status == "left_out" && !k.needs.empty());
    if (!outcome || !status) {
      *error = kinds_path + ", " + k.kind +
               ": outcome recovered, line_stops or spoilt; status counted, or left_out with what it needs";
      return std::nullopt;
    }
    t.kinds.push_back(k);
  }
  t.sha256 = Sha256OfFile(rows_path) + Sha256OfFile(captures_path) + Sha256OfFile(kinds_path);
  return t;
}

double UnitDraw(int seed, int bay, const DisturbanceRow& row, const std::string& instance,
                int axis) {
  if (row.distribution == "none") return 0.0;
  const std::uint64_t h = Hash(std::to_string(seed) + "/" + std::to_string(bay) + "/" + row.id +
                               "/" + instance + "/" + std::to_string(axis));
  std::seed_seq seq{static_cast<std::uint32_t>(h), static_cast<std::uint32_t>(h >> 32)};
  std::mt19937 rng(seq);
  if (row.distribution == "uniform") return UniformReal(rng, -1.0, 1.0);
  if (row.distribution == "bernoulli") return UniformReal(rng, 0.0, 1.0);
  if (row.distribution == "weibull") {
    // The inverse of the Weibull's distribution cut at the spread.
    if (!(row.spread > 0.0)) return 0.0;
    const double u = UniformReal(rng, 0.0, 1.0);
    const double top = 1.0 - std::exp(-std::pow(row.spread / row.scale, row.shape));
    return row.scale * std::pow(-std::log(1.0 - u * top), 1.0 / row.shape) / row.spread;
  }
  NormalDraw normal(0.0, 1.0 / 3.0);
  return normal(rng);
}

Draws::Draws(const FaultTables& tables, int seed, std::map<std::string, double> scale, bool zero,
             std::map<std::string, double> fixed)
    : tables_(tables), seed_(seed), scale_(std::move(scale)), zero_(zero), fixed_(std::move(fixed)) {}

double Draws::Uniform(const std::string& id, int bay, const std::string& instance, int axis) const {
  DisturbanceRow row;
  row.id = id;
  row.distribution = "uniform";
  return UnitDraw(seed_, bay, row, instance, axis);
}

double Draws::Scale(const std::string& id) const {
  if (zero_) return 0.0;
  const auto it = scale_.find(id);
  return it == scale_.end() ? 1.0 : it->second;
}

double Draws::Real(const std::string& id, int bay, const std::string& instance, int axis) const {
  const DisturbanceRow* row = tables_.Row(id);
  if (row == nullptr || row->EntersKind() == "left_out") return 0.0;
  const auto fixed = fixed_.find(id);
  if (fixed != fixed_.end()) return axis == 0 ? fixed->second : 0.0;
  const double scale = Scale(id);
  if (scale == 0.0 || row->spread == 0.0) return 0.0;
  const double unit = UnitDraw(seed_, bay, *row, instance, axis);
  if (row->distribution == "bernoulli") return unit < row->spread * scale ? 1.0 : 0.0;
  return unit * row->spread * scale;
}

double Draws::Of(const std::string& id, int bay, const std::string& instance, int axis) const {
  const DisturbanceRow* row = tables_.Row(id);
  if (row == nullptr || row->EntersKind() == "corrected" || row->EntersKind() == "left_out") {
    return 0.0;
  }
  const auto fixed = fixed_.find(id);
  if (fixed != fixed_.end()) return axis == 0 ? fixed->second : 0.0;
  const double scale = Scale(id);
  if (scale == 0.0 || row->spread == 0.0) return 0.0;
  const double unit = UnitDraw(seed_, bay, *row, instance, axis);
  if (row->distribution == "bernoulli") return unit < row->spread * scale ? 1.0 : 0.0;
  return unit * row->spread * scale;
}

std::vector<std::pair<std::string, double>> Draws::Terms(
    const std::string& enters, int bay, const std::map<std::string, std::string>& instances,
    int axis) const {
  std::vector<std::pair<std::string, double>> out;
  for (const DisturbanceRow& r : tables_.rows) {
    if (r.enters != enters) continue;
    const auto it = instances.find(r.per);
    if (it == instances.end()) continue;
    out.emplace_back(r.id, Of(r.id, bay, it->second, axis));
  }
  return out;
}

}  // namespace cell::layout
