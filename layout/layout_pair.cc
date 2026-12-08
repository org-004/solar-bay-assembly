// A two-module gripper (layout/layout_pair.h, run 331).

#include "layout/layout_pair.h"

#include <algorithm>
#include <string>
#include <vector>

#include "layout/layout_line.h"

namespace cell::layout {

const Tool* PairToolOf(const Layout& l, const std::string& arm) {
  for (const Work& w : l.work) {
    if (w.kind != "module_set" || w.arm != arm) continue;
    for (const ArmUse& a : l.arms) {
      if (a.name != arm) continue;
      const Tool* t = FindTool(a, w.tool);
      if (t != nullptr && t->pair_pitch_m > 0.0) return t;
    }
  }
  return nullptr;
}

const Tool* PairToolFor(const Layout& l, const std::string& kind, int index) {
  const Work* w = FindWork(l, kind, index);
  return w == nullptr ? nullptr : PairToolOf(l, w->arm);
}

int PairPartner(const Layout& l, int m) {
  if (!l.staging || !IsLine(l)) return -1;
  const Work* w = FindWork(l, "module_set", m);
  if (w == nullptr || PairToolOf(l, w->arm) == nullptr) return -1;
  for (const Stage& s : StagesOf(l)) {
    const std::vector<int> mods = StageModules(s, BayModules(l));
    if (mods.size() != 2 || std::find(mods.begin(), mods.end(), m) == mods.end()) continue;
    const int other = mods[0] == m ? mods[1] : mods[0];
    const Work* o = FindWork(l, "module_set", other);
    return o != nullptr && o->arm == w->arm ? other : -1;
  }
  return -1;
}

bool PairFirst(const Layout& l, int m) {
  const int other = PairPartner(l, m);
  if (other < 0) return true;
  const std::vector<int> pos = ModulePositions(l);
  return pos[m] < pos[other];
}

bool HeldAtWorkStep(const Layout& l, const std::string& kind, int index) {
  if (!HeldAtWork(l, kind)) return false;
  return !(kind == "module_set" && PairPartner(l, index) >= 0 && PairFirst(l, index));
}

int PairFrameOfTake(const Layout& l, int index) {
  int pallet = -1, slot = -1;
  PalletPlaceOf(l, index, &pallet, &slot);
  if (pallet < 0 || pallet >= static_cast<int>(l.pallets.size())) return 1;
  return l.pallets[pallet].frame;
}

std::vector<int> PairTakes(const Layout& l, const std::vector<int>& order, int k) {
  const int m = order[k], other = PairPartner(l, m);
  if (other < 0) return {k};
  if (!PairFirst(l, m)) return {};
  const auto it = std::find(order.begin(), order.end(), other);
  return {k, static_cast<int>(it - order.begin())};
}

}  // namespace cell::layout
