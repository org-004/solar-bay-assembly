// A line of fixed stations: the block "line" (layout/layout_line.h).

#include "layout/layout_line.h"

#include <algorithm>
#include <cmath>
#include <numbers>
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
         {"pitch_m", "pitches_a_stop", "index_settle_s", "rivets_a_module", "back_to_back", "note",
          "basis"},
         {"rail", "takes_early", "hold_down_s", "hold_down_lift_m", "rails_held",
          "held_after_swing", "rivet_arms", "rivets_held", "rivet_move_early", "fasten_at_seat",
          "wait_at_approach", "rivet_heads", "rivet_set_s", "heads_clear_s", "head_span_m",
          "heads_park_x_m", "head_size", "heads_drop_m"});
  Line line;
  if (j.contains("rivet_arms")) line.rivet_arms = Bool(j.at("rivet_arms"), Sub(p, "rivet_arms"));
  // The rivet units' fields: all of them without rivet_arms, none with them (run 304).
  for (const char* k : {"rivet_heads", "rivet_set_s", "heads_clear_s", "head_span_m",
                        "heads_park_x_m", "head_size", "heads_drop_m"}) {
    if (j.contains(k) == line.rivet_arms) {
      throw LayoutError(Sub(p, k), line.rivet_arms ? "the rivet arms have no heads" : "is missing");
    }
  }

  line.pitch_m = Number(j.at("pitch_m"), Sub(p, "pitch_m"));
  line.pitches_a_stop = Integer(j.at("pitches_a_stop"), Sub(p, "pitches_a_stop"));
  line.index_settle_s = Number(j.at("index_settle_s"), Sub(p, "index_settle_s"));
  line.rivets_a_module = Integer(j.at("rivets_a_module"), Sub(p, "rivets_a_module"));
  if (line.rivet_arms && line.rivets_a_module != bay::kPinsPerModule) {
    throw LayoutError(Sub(p, "rivets_a_module"), "rivet arms set one rivet a hole: 4");
  }
  if (!line.rivet_arms) {
    line.rivet_heads = Integer(j.at("rivet_heads"), Sub(p, "rivet_heads"));
    line.rivet_set_s = Number(j.at("rivet_set_s"), Sub(p, "rivet_set_s"));
    line.heads_clear_s = Number(j.at("heads_clear_s"), Sub(p, "heads_clear_s"));
  }
  if (j.contains("hold_down_s"))
    line.hold_down_s = Number(j.at("hold_down_s"), Sub(p, "hold_down_s"));
  line.back_to_back = Bool(j.at("back_to_back"), Sub(p, "back_to_back"));
  if (!line.rivet_arms) {
    line.head_span_m = Number(j.at("head_span_m"), Sub(p, "head_span_m"));
    line.heads_park_x_m = Number(j.at("heads_park_x_m"), Sub(p, "heads_park_x_m"));
    const Json& size = Array(j.at("head_size"), Sub(p, "head_size"));
    if (size.size() != 3) throw LayoutError(Sub(p, "head_size"), "expected 3 numbers");
    for (int k = 0; k < 3; ++k) line.head_size[k] = Number(size[k], At(Sub(p, "head_size"), k));
    line.heads_drop_m = Number(j.at("heads_drop_m"), Sub(p, "heads_drop_m"));
  }
  if (j.contains("hold_down_lift_m")) {
    line.hold_down_lift_m = Number(j.at("hold_down_lift_m"), Sub(p, "hold_down_lift_m"));
  }
  if (j.contains("rivets_held")) {
    const std::string hp = Sub(p, "rivets_held");
    if (!line.rivet_arms) throw LayoutError(hp, "needs rivet_arms");
    const Json& all = Array(j.at("rivets_held"), hp);
    const bool by_place = !all.empty() && all[0].is_array();
    for (size_t k = 0; k < (by_place ? all.size() : 1); ++k) {
      const std::string kp = by_place ? At(hp, k) : hp;
      const Json& holes = by_place ? Array(all[k], kp) : all;
      std::vector<int> held;
      for (size_t i = 0; i < holes.size(); ++i) {
        const int h = Integer(holes[i], At(kp, i));
        if (h < 0 || h >= bay::kPinsPerModule) throw LayoutError(At(kp, i), "is not a hole 0-3");
        if (std::find(held.begin(), held.end(), h) != held.end())
          throw LayoutError(At(kp, i), "is listed twice");
        held.push_back(h);
      }
      if (held.empty()) throw LayoutError(kp, "holds for no rivet");
      line.rivets_held.push_back(held);
    }
  }
  if (j.contains("rivet_move_early")) {
    line.rivet_move_early = Bool(j.at("rivet_move_early"), Sub(p, "rivet_move_early"));
    if (!line.rivet_arms) throw LayoutError(Sub(p, "rivet_move_early"), "needs rivet_arms");
  }
  if (j.contains("rails_held")) line.rails_held = Bool(j.at("rails_held"), Sub(p, "rails_held"));
  if (j.contains("held_after_swing")) {
    const Json& arms = Array(j.at("held_after_swing"), Sub(p, "held_after_swing"));
    for (size_t i = 0; i < arms.size(); ++i) {
      line.held_after_swing.push_back(String(arms[i], At(Sub(p, "held_after_swing"), i)));
    }
    if (!line.rails_held) throw LayoutError(Sub(p, "held_after_swing"), "needs rails_held");
  }
  if (line.rails_held && line.hold_down_s > 0.0) {
    throw LayoutError(Sub(p, "rails_held"), "the rail arms hold the rails: no hold_down_s");
  }
  if (j.contains("takes_early"))
    line.takes_early = Bool(j.at("takes_early"), Sub(p, "takes_early"));
  if (j.contains("fasten_at_seat"))
    line.fasten_at_seat = Bool(j.at("fasten_at_seat"), Sub(p, "fasten_at_seat"));
  if (j.contains("wait_at_approach"))
    line.wait_at_approach = Bool(j.at("wait_at_approach"), Sub(p, "wait_at_approach"));
  if (j.contains("rail")) {
    const Json& r = j.at("rail");
    const std::string rp = Sub(p, "rail");
    Fields(r, rp,
           {"length_m", "sheet_m", "mass_kg", "strap_mass_kg", "yaw_inertia_kgm2", "rivet_span_m",
            "source", "basis"},
           {"strap_width_m", "strap_thickness_m"});
    for (const char* k :
         {"strap_width_m", "strap_thickness_m"}) {  // Task 510: optional, both or neither.
      if (r.contains(k) != r.contains("strap_width_m") ||
          (r.contains(k) && !(Number(r.at(k), Sub(rp, k)) > 0.0))) {
        throw LayoutError(Sub(rp, k),
                          "is not positive, or not given with the other of the strap's band");
      }
    }
    if (r.contains("strap_width_m"))
      line.rail_strap_width_m = Number(r.at("strap_width_m"), Sub(rp, "strap_width_m"));
    if (r.contains("strap_width_m"))
      line.rail_strap_thickness_m = Number(r.at("strap_thickness_m"), Sub(rp, "strap_thickness_m"));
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
  if (line.rivets_held.size() > 1 &&
      static_cast<int>(line.rivets_held.size()) != line.pitches_a_stop) {
    throw LayoutError(Sub(p, "rivets_held"), "is not one list of holes, nor one a module place");
  }
  if (line.rivets_a_module < 1) throw LayoutError(Sub(p, "rivets_a_module"), "is below 1");
  if (!line.rivet_arms && line.rivet_heads < 1)
    throw LayoutError(Sub(p, "rivet_heads"), "is below 1");
  for (const char* k : {"index_settle_s", "rivet_set_s", "heads_clear_s", "hold_down_s",
                        "heads_drop_m", "hold_down_lift_m"}) {
    if (j.contains(k) && Number(j.at(k), Sub(p, k)) < 0.0)
      throw LayoutError(Sub(p, k), "is negative");
  }
  l->line = line;
}

double RivetSeconds(const Line& line) {
  if (line.rivet_arms) return 0.0;  // The arms' rivets are work of their own.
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
        throw LayoutError(path, "names " + std::to_string(p.points.size()) + " points for " +
                                    std::to_string(p.modules) + " modules");
      }
      for (int n : p.points) {
        if (n >= total || seen[static_cast<size_t>(n)]++) {
          throw LayoutError(
              path, "the point " + std::to_string(n) + " is beyond the pallets' or named twice");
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
      throw LayoutError(
          At("staging.stages", s) + ".tube_offset_m",
          "is not one index (" + std::to_string(index) + " m toward -Y) after the stage before");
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

Vec3 PalletLegDirection(const Layout& l, const std::string& kind, int index, const Vec3& dir) {
  if (kind != "module_take") return {0.0, 0.0, 0.0};
  int pallet = -1, slot = -1;
  PalletPlaceOf(l, index, &pallet, &slot);
  if (pallet < 0 || pallet >= static_cast<int>(l.pallets.size())) return {0.0, 0.0, 0.0};
  const double yaw = l.pallets[static_cast<size_t>(pallet)].yaw_deg * std::numbers::pi / 180.0;
  const double c = std::cos(yaw), s = std::sin(yaw);
  return {c * dir[0] - s * dir[1], s * dir[0] + c * dir[1], dir[2]};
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
  return slot + 1 < static_cast<int>(p.points.size()) ? p.points[static_cast<size_t>(slot) + 1]
                                                      : -1;
}

bool NameLineRunPoints(const std::vector<int>& counts, Layout* layout, Layout* twin) {
  if (!IsLine(*layout) || twin == nullptr || counts.empty()) return false;
  const size_t np = layout->pallets.size();
  if (np < 2 || twin->pallets.size() != np) return false;
  int total = 0;
  bool points = false;
  for (size_t i = 0; i < np; ++i) {
    if (layout->pallets[i].modules != twin->pallets[i].modules) return false;
    total += layout->pallets[i].modules;
    points = points || !layout->pallets[i].points.empty();
  }
  if (!points) return false;
  // Each layout's takes of one bay: the pallet of each, in its own numbering;
  // and the pallet of each of its module_take work entries.
  struct Takes {
    std::vector<int> pallet;
    std::vector<int> work;  // By entry of layout.work; -1 another kind.
  };
  auto takes_of = [&](const Layout& l, Takes* t) {
    for (int i = 0; i < BayModules(l); ++i) {
      int pallet = -1, slot = -1;
      PalletPlaceOf(l, i, &pallet, &slot);
      if (pallet < 0) return false;
      t->pallet.push_back(pallet);
    }
    std::vector<int> used(np, 0);
    for (const Work& w : l.work) {
      t->work.push_back(-1);
      if (w.kind != "module_take") continue;
      for (int n : PointsOf(l, w)) {
        int pallet = -1, slot = -1;
        PalletPlaceOf(l, n, &pallet, &slot);
        if (pallet < 0) return false;
        // A pair's one row over every pallet (run 331, layout/layout_pair.h): -2.
        t->work.back() = t->work.back() == -1 || t->work.back() == pallet ? pallet : -2;
      }
      // One entry a pallet, so that its points are the pallet's.
      if (t->work.back() >= 0 && used[static_cast<size_t>(t->work.back())]++) return false;
    }
    return true;
  };
  Takes own, other;
  if (!takes_of(*layout, &own) || !takes_of(*twin, &other)) return false;
  // The run's takes in turn, until a fresh set of pallets (BaysOf).
  std::vector<std::vector<int>> names(np);
  int next = 0;
  for (size_t b = 0; b < counts.size(); ++b) {
    const Takes& t = counts[b] == BayModules(*layout) ? own : other;
    if (next + static_cast<int>(t.pallet.size()) > total) break;
    for (int p : t.pallet) {
      std::vector<int>& on = names[static_cast<size_t>(p)];
      if (static_cast<int>(on.size()) >= layout->pallets[static_cast<size_t>(p)].modules)
        return false;
      on.push_back(next++);
    }
  }
  // The points no bay takes: each to the pallet with the most room.
  for (; next < total; ++next) {
    size_t best = 0;
    for (size_t i = 1; i < np; ++i) {
      const int room = layout->pallets[i].modules - static_cast<int>(names[i].size());
      if (room > layout->pallets[best].modules - static_cast<int>(names[best].size())) best = i;
    }
    names[best].push_back(next);
  }
  auto text = [](const std::vector<int>& v) {
    std::string s;
    for (int n : v) s += (s.empty() ? "" : ",") + std::to_string(n);
    return s;
  };
  for (auto [l, t] : {std::pair{layout, &own}, std::pair{twin, &other}}) {
    for (size_t i = 0; i < np; ++i) l->pallets[i].points = names[i];
    for (size_t k = 0; k < l->work.size(); ++k) {
      if (t->work[k] >= 0) l->work[k].points = text(names[static_cast<size_t>(t->work[k])]);
      if (t->work[k] == -2) {
        std::vector<int> all;
        for (const std::vector<int>& v : names) all.insert(all.end(), v.begin(), v.end());
        std::sort(all.begin(), all.end());
        l->work[k].points = text(all);
      }
    }
  }
  return true;
}

}  // namespace cell::layout
