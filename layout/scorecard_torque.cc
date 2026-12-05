// The motor torque gate of a scorecard. See layout/scorecard_torque.h.

#include "layout/scorecard_torque.h"

#include <algorithm>
#include <cmath>
#include <cstdio>
#include <map>
#include <memory>

#include "arm/arm_catalog.h"
#include "layout/layout_scene.h"
#include "layout/layout_torque.h"
#include "layout/scorecard.h"

namespace cell::layout {

namespace {

std::string AxisName(int axis) { return axis == 6 ? "track" : "j" + std::to_string(axis + 1); }

std::string SegmentName(const Segment& s) {
  return s.kind == "move" ? "move " + s.from + " -> " + s.to : s.kind;
}

}  // namespace

bool ModelHasTorqueLimits(const std::string& key) {
  const ArmModel* model = FindArmModel(key);
  return model != nullptr && model->source == "kuka";
}

std::optional<std::vector<ArmTorque>> ComputeArmTorque(const Layout& layout, const Plan& plan,
                                                       const ModelPaths& paths,
                                                       std::string* error) {
  std::map<int, int> bay_of;
  for (const StepTime& s : plan.steps) bay_of[s.number] = s.bay;
  std::unique_ptr<LayoutScene> scene;
  std::vector<ArmTorque> out;
  for (const ArmUse& arm : layout.arms) {
    ArmTorque t;
    t.arm = arm.name;
    t.model = arm.model;
    if (!ModelHasTorqueLimits(arm.model)) {
      t.why = "its model (" + arm.model + ") carries no motor torque limits";
      out.push_back(t);
      continue;
    }
    if (!arm.track) {
      t.why = "the torque model is of an arm on a track";
      out.push_back(t);
      continue;
    }
    t.gated = true;
    std::string why;
    if (!scene) {
      scene = LayoutScene::Load(layout, paths, plan.figures.joint_margin_deg, &why);
      if (!scene) {
        *error = "the torque gate: " + why;
        return std::nullopt;
      }
    }
    const std::unique_ptr<ArmDynamics> dynamics =
        ArmDynamics::Create(layout, paths, arm.name, &why);
    if (!dynamics) {
      *error = "the torque gate: " + arm.name + ": " + why;
      return std::nullopt;
    }
    const ArmMotion motion = MotionOf(*scene, scene->ArmIndex(arm.name), plan.figures);
    double worst = -1.0;
    for (const ArmPlan& ap : plan.arms) {
      if (ap.name != arm.name) continue;
      for (const Segment& s : ap.segments) {
        if (s.kind == "wait" || s.path.empty()) continue;
        TorqueDemand d;
        if (!dynamics->AlongSegment(s, motion, plan.figures, &d, &why)) {
          *error = "the torque gate: " + arm.name + ", step " + std::to_string(s.step) + " " +
                   s.kind + ": " + why;
          return std::nullopt;
        }
        ++t.segments;
        if (d.Worst() <= worst) continue;
        worst = d.Worst();
        t.axis = AxisName(d.WorstAxis());
        t.step = s.step;
        const auto it = bay_of.find(s.step);
        t.bay = it == bay_of.end() ? -1 : it->second;
        t.segment = SegmentName(s);
      }
    }
    t.exact = std::max(worst, 0.0);
    t.ratio = std::round(t.exact * 1e4) / 1e4;
    out.push_back(t);
  }
  return out;
}

Gate TorqueGate(const std::vector<ArmTorque>& arms) {
  Gate g;
  g.name = kTorqueGateName;
  g.limit = 1.0;
  g.unit = "1";
  g.holds = "<=";
  const ArmTorque* worst = nullptr;
  std::string not_gated;
  for (const ArmTorque& a : arms) {
    if (!a.gated) {
      not_gated += (not_gated.empty() ? "" : ", ") + a.arm + " (" + a.model + ")";
    } else if (a.segments > 0 && (worst == nullptr || a.exact > worst->exact)) {
      worst = &a;
    }
  }
  char buf[64];
  if (worst != nullptr) {
    g.figure = worst->ratio;
    std::snprintf(buf, sizeof(buf), "%.4f", worst->ratio);
    g.basis = "worst |torque| over the motor's limit, inverse dynamics along every segment "
              "of the plan's bays: " + worst->arm + " " + worst->axis + ", step " +
              std::to_string(worst->step) + " (bay " + std::to_string(worst->bay) + ", " +
              worst->segment + "), " + buf;
  } else {
    g.basis = "no arm with motor torque limits moves in the plan";
  }
  g.basis += not_gated.empty() ? "; every arm gated"
                               : "; not gated (no motor torque limits in their models): " +
                                     not_gated;
  // Held against the limit unrounded; rounded only for the output.
  g.pass = worst == nullptr || std::max(worst->exact, worst->ratio) <= g.limit;
  return g;
}

std::string TorqueText(const std::vector<ArmTorque>& arms) {
  std::string out =
      "# motor torque by arm: worst |force| over the motor's limit, inverse dynamics along "
      "every segment of the plan (layout/scorecard.md, \"The motor torque gate\")\n";
  size_t width = 0;
  for (const ArmTorque& a : arms) width = std::max(width, a.arm.size());
  for (const ArmTorque& a : arms) {
    out += "  " + a.arm + std::string(width - a.arm.size() + 2, ' ');
    if (!a.gated) {
      out += "not gated: " + a.why + "\n";
      continue;
    }
    char buf[64];
    std::snprintf(buf, sizeof(buf), "%.4f", a.ratio);
    out += std::string(buf) + " " + a.axis + ", step " + std::to_string(a.step) + " (bay " +
           std::to_string(a.bay) + ", " + a.segment + "), over " +
           std::to_string(a.segments) + " segments\n";
  }
  return out;
}

}  // namespace cell::layout
