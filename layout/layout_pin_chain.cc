#include "layout/layout_pin_chain.h"

#include <set>
#include <string>

#include "bay/bay_hardware.h"
#include "layout/pin_chain.h"

namespace cell::layout {
namespace {

bool IsHoleStep(const std::string& kind) {
  return kind == "locate" || kind == "pin" || kind == "swage";
}

}  // namespace

bool PinChainV1(const Layout& layout) { return layout.order.pin_chain == kPinChainV1; }

std::vector<int> HoleStepNeeds(const Layout& layout, const std::vector<BayStep>& steps, int i) {
  std::vector<int> needs;
  const BayStep& st = steps[i];
  if (!IsHoleStep(st.kind)) return needs;
  if (PinChainV1(layout)) {
    for (const auto& [kind, index] : V1Needs(st.kind, st.index, bay::kLocateOrder)) {
      for (const BayStep& q : steps) {
        if (q.kind == kind && q.index == index) {
          needs.push_back(q.number);
          break;
        }
      }
    }
    return needs;
  }
  const int m = st.index / 4;
  const bool after_pins = layout.swage_after_pins && st.kind == "swage";
  for (int k = i - 1; k >= 0; --k) {
    const BayStep& q = steps[k];
    if (q.index / 4 == m && (after_pins ? q.kind == "pin" : IsHoleStep(q.kind))) {
      needs.push_back(q.number);
      break;
    }
  }
  return needs;
}

bool DependsOn(int from, int to, const std::function<std::vector<int>(int)>& deps) {
  std::set<int> seen;
  std::vector<int> open = {from};
  while (!open.empty()) {
    const int k = open.back();
    open.pop_back();
    if (k == to) return true;
    if (!seen.insert(k).second) continue;
    for (int d : deps(k)) open.push_back(d);
  }
  return false;
}

}  // namespace cell::layout
