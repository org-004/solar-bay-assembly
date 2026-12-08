// A line of fixed stations: the block "line" (layout/layout_line.h).

#include "layout/layout_line.h"

#include <algorithm>
#include <cmath>
#include <string>
#include <vector>

#include "layout/layout_read.h"

namespace cell::layout {

using Json = nlohmann::json;

void ReadLine(const Json& top, Layout* l) {
  if (!top.contains("line")) return;
  const Json& j = top.at("line");
  const std::string p = "line";
  Fields(j, p,
         {"pitch_m", "pitches_a_stop", "index_settle_s", "rivets_a_module", "rivet_heads",
          "rivet_set_s", "heads_clear_s", "hold_down_s", "back_to_back", "head_span_m", "heads_park_x_m",
          "head_size", "heads_drop_m", "hold_down_lift_m", "note", "basis"},
         {"rail", "takes_early"});
  Line line;
  line.pitch_m = Number(j.at("pitch_m"), Sub(p, "pitch_m"));
  line.pitches_a_stop = Integer(j.at("pitches_a_stop"), Sub(p, "pitches_a_stop"));
  line.index_settle_s = Number(j.at("index_settle_s"), Sub(p, "index_settle_s"));
  line.rivets_a_module = Integer(j.at("rivets_a_module"), Sub(p, "rivets_a_module"));
  line.rivet_heads = Integer(j.at("rivet_heads"), Sub(p, "rivet_heads"));
  line.rivet_set_s = Number(j.at("rivet_set_s"), Sub(p, "rivet_set_s"));
  line.heads_clear_s = Number(j.at("heads_clear_s"), Sub(p, "heads_clear_s"));
  line.hold_down_s = Number(j.at("hold_down_s"), Sub(p, "hold_down_s"));
  line.back_to_back = Bool(j.at("back_to_back"), Sub(p, "back_to_back"));
  line.head_span_m = Number(j.at("head_span_m"), Sub(p, "head_span_m"));
  line.heads_park_x_m = Number(j.at("heads_park_x_m"), Sub(p, "heads_park_x_m"));
  const Json& size = Array(j.at("head_size"), Sub(p, "head_size"));
  if (size.size() != 3) throw LayoutError(Sub(p, "head_size"), "expected 3 numbers");
  for (int k = 0; k < 3; ++k) line.head_size[k] = Number(size[k], At(Sub(p, "head_size"), k));
  line.heads_drop_m = Number(j.at("heads_drop_m"), Sub(p, "heads_drop_m"));
  line.hold_down_lift_m = Number(j.at("hold_down_lift_m"), Sub(p, "hold_down_lift_m"));
  if (j.contains("takes_early")) line.takes_early = Bool(j.at("takes_early"), Sub(p, "takes_early"));
  if (j.contains("rail")) {
    const Json& r = j.at("rail");
    const std::string rp = Sub(p, "rail");
    Fields(r, rp, {"length_m", "sheet_m", "mass_kg", "strap_mass_kg", "yaw_inertia_kgm2", "rivet_span_m",
                   "source", "basis"});
    line.rail_length_m = Number(r.at("length_m"), Sub(rp, "length_m"));
    line.rail_sheet_m = Number(r.at("sheet_m"), Sub(rp, "sheet_m"));
    line.rail_mass_kg = Number(r.at("mass_kg"), Sub(rp, "mass_kg"));
    line.rail_strap_mass_kg = Number(r.at("strap_mass_kg"), Sub(rp, "strap_mass_kg"));
    line.rail_yaw_inertia = Number(r.at("yaw_inertia_kgm2"), Sub(rp, "yaw_inertia_kgm2"));
    line.rail_span_m = Number(r.at("rivet_span_m"), Sub(rp, "rivet_span_m"));
    String(r.at("source"), Sub(rp, "source"));
    String(r.at("basis"), Sub(rp, "basis"));
    for (const char* k : {"length_m", "sheet_m", "mass_kg", "yaw_inertia_kgm2", "rivet_span_m"}) {
      if (!(Number(r.at(k), Sub(rp, k)) > 0.0)) throw LayoutError(Sub(rp, k), "is not positive");
    }
    if (line.rail_strap_mass_kg >= line.rail_mass_kg) {
      throw LayoutError(Sub(rp, "strap_mass_kg"), "is not less than the rail's mass");
    }
    if (line.rail_span_m >= line.rail_length_m) {
      throw LayoutError(Sub(rp, "rivet_span_m"), "is not within the rail's length");
    }
  }
  line.note = String(j.at("note"), Sub(p, "note"));
  line.basis = String(j.at("basis"), Sub(p, "basis"));
  if (!(line.pitch_m > 0.0)) throw LayoutError(Sub(p, "pitch_m"), "is not positive");
  if (line.pitches_a_stop < 1) throw LayoutError(Sub(p, "pitches_a_stop"), "is below 1");
  if (line.rivets_a_module < 1) throw LayoutError(Sub(p, "rivets_a_module"), "is below 1");
  if (line.rivet_heads < 1) throw LayoutError(Sub(p, "rivet_heads"), "is below 1");
  for (const char* k : {"index_settle_s", "rivet_set_s", "heads_clear_s", "hold_down_s",
                        "heads_drop_m", "hold_down_lift_m"}) {
    if (Number(j.at(k), Sub(p, k)) < 0.0) throw LayoutError(Sub(p, k), "is negative");
  }
  l->line = line;
}

double RivetSeconds(const Line& line) {
  const int sets = (line.rivets_a_module + line.rivet_heads - 1) / line.rivet_heads;
  return sets * line.rivet_set_s + line.heads_clear_s;
}

double IndexDistance(const Line& line) { return line.pitch_m * line.pitches_a_stop; }

void ApplyLine(Layout* l) {
  // Every pallet's points, if one has them: each point once.
  int total = 0;
  bool any = false;
  for (const Pallet& p : l->pallets) {
    total += p.modules;
    any = any || !p.points.empty();
  }
  if (any) {
    std::vector<int> seen(static_cast<size_t>(total), 0);
    for (size_t i = 0; i < l->pallets.size(); ++i) {
      const Pallet& p = l->pallets[i];
      const std::string path = At("pallets", i) + ".points";
      if (static_cast<int>(p.points.size()) != p.modules) {
        throw LayoutError(path, "names " + std::to_string(p.points.size()) +
                                    " points for " + std::to_string(p.modules) + " modules");
      }
      for (int n : p.points) {
        if (n >= total || seen[static_cast<size_t>(n)]++) {
          throw LayoutError(path, "the point " + std::to_string(n) +
                                      " is beyond the pallets' or named twice");
        }
      }
    }
  }
  if (!l->line) return;
  const Line& line = *l->line;
  if (!l->staging || l->staging->stages.size() < 2) {
    throw LayoutError("line", "a line works the bay in stages: one a stop");
  }
  const double index = IndexDistance(line);
  const std::vector<Stage>& st = l->staging->stages;
  for (size_t s = 1; s < st.size(); ++s) {
    const double step = st[s - 1].tube_offset_m - st[s].tube_offset_m;
    if (std::abs(step - index) > 1e-6) {
      throw LayoutError(At("staging.stages", s) + ".tube_offset_m",
                        "is not one index (" + std::to_string(index) +
                            " m toward -Y) after the stage before");
    }
  }
  for (Work& w : l->work) {
    if (w.kind == "module_set") w.process_s += RivetSeconds(line);
    if (w.kind == "rail_set" || w.kind == "strap_bolt") w.process_s += line.hold_down_s;
  }
}

void PalletPlaceOf(const Layout& l, int index, int* pallet, int* slot) {
  int before = 0;
  for (size_t i = 0; i < l.pallets.size(); ++i) {
    const Pallet& p = l.pallets[i];
    if (!p.points.empty()) {
      std::vector<int> pts = p.points;
      std::sort(pts.begin(), pts.end());
      const auto it = std::find(pts.begin(), pts.end(), index);
      if (it != pts.end()) {
        *pallet = static_cast<int>(i);
        *slot = static_cast<int>(it - pts.begin());
        return;
      }
    } else if (index < before + p.modules) {
      *pallet = static_cast<int>(i);
      *slot = index - before;
      return;
    }
    before += p.modules;
  }
  *pallet = -1;
  *slot = -1;
}

int LineOnPallets(const Layout& l, const ArmUse& arm, int on_pallets, int total) {
  if (!l.line || l.pallets.size() < 2) return on_pallets;
  int own = 0;
  double best = 1e18;
  for (size_t i = 0; i < l.pallets.size(); ++i) {
    const double dx = l.pallets[i].pos[0] - arm.base_pos[0];
    const double dy = l.pallets[i].pos[1] - arm.base_pos[1];
    if (dx * dx + dy * dy < best) {
      best = dx * dx + dy * dy;
      own = static_cast<int>(i);
    }
  }
  while (on_pallets < total) {
    int pallet = -1, slot = -1;
    PalletPlaceOf(l, total - on_pallets - 1, &pallet, &slot);
    if (pallet < 0 || pallet == own) break;
    ++on_pallets;
  }
  return on_pallets;
}

int NextOnPallet(const Layout& l, int index) {
  int pallet = -1, slot = -1;
  PalletPlaceOf(l, index, &pallet, &slot);
  if (pallet < 0) return index + 1;
  const Pallet& p = l.pallets[static_cast<size_t>(pallet)];
  if (p.points.empty()) return index + 1;
  return slot + 1 < static_cast<int>(p.points.size()) ? p.points[static_cast<size_t>(slot) + 1] : -1;
}

}  // namespace cell::layout
