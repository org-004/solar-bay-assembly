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
  if (model == nullptr) return false;
  return model->source == "kuka" || model->source == "kuka_kr20_r1810_2" ||
         model->source == "kuka_kr10_r1100_2";
}

std::optional<std::vector<StepTorque>> ComputeStepTorque(const Layout& layout, const Plan& plan,
                                                         const ModelPaths& paths,
                                                         std::string* error,
                                                         bool smooth_legs,
                                                         std::vector<SegmentTorque>* segments) {
  std::map<int, int> bay_of;
  for (const StepTime& s : plan.steps) bay_of[s.number] = s.bay;
  std::unique_ptr<LayoutScene> scene;
  std::vector<StepTorque> out;
  for (const ArmUse& arm : layout.arms) {
    // A line's arms stand fixed (run 291: physics beside them): taken without a track.
    if (!ModelHasTorqueLimits(arm.model) || (!arm.track && !layout.line)) continue;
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
    dynamics->set_smooth_legs(smooth_legs);
    const ArmMotion motion = MotionOf(*scene, scene->ArmIndex(arm.name), plan.figures);
    std::map<int, size_t> index;  // step -> out's entry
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
        auto it = index.find(s.step);
        if (it == index.end()) {
          StepTorque st;
          st.arm = arm.name;
          st.step = s.step;
          const auto b = bay_of.find(s.step);
          st.bay = b == bay_of.end() ? -1 : b->second;
          it = index.emplace(s.step, out.size()).first;
          out.push_back(st);
        }
        StepTorque& st = out[it->second];
        for (int j = 0; j < 7; ++j) st.ratio[j] = std::max(st.ratio[j], d.ratio[j]);
        ++st.segments;
        if (segments != nullptr) {
          segments->push_back({arm.name, s.kind, s.step, st.bay, s.t0,
                               (s.kind == "approach" || s.kind == "retreat") && !s.path_speed.empty(),
                               d.ratio});
        }
      }
    }
  }
  return out;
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
    // A line's arms stand fixed (run 284): ArmDynamics takes them without a track.
    if (!arm.track && !layout.line) {
      t.why = "the torque model is of an arm on a track";
      out.push_back(t);
      continue;
    }
    t.gated = true;
    t.limit = TorqueLimitOf(arm, "");
    t.pair_limit = HasPairTorqueLimit(arm);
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
    // Each segment against its own limit (a pair arm's off the flange's axis,
    // task 385): the arm's figure is the segment with the least margin.
    double worst = -1.0, worst_margin = -2.0, leg_margin = -2.0;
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
        if ((s.kind == "approach" || s.kind == "retreat") && !s.path_speed.empty()) {
          ++t.leg_segments;  // A time-optimal leg (task 268): against its own limit.
          const double leg_limit = LegToppLimitOf(arm, s.held);
          if (t.leg_segments > 1 && d.Worst() - leg_limit <= leg_margin) continue;
          leg_margin = d.Worst() - leg_limit;
          t.leg_limit = leg_limit;
          t.leg_exact = d.Worst();
          t.leg_axis = AxisName(d.WorstAxis());
          t.leg_step = s.step;
          const auto it = bay_of.find(s.step);
          t.leg_bay = it == bay_of.end() ? -1 : it->second;
          continue;
        }
        ++t.segments;
        const double limit = TorqueLimitOf(arm, s.held);
        if (d.Worst() - limit <= worst_margin) continue;
        worst_margin = d.Worst() - limit;
        t.limit = limit;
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
    t.leg_ratio = std::round(t.leg_exact * 1e4) / 1e4;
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
  // The arm with the least margin to its limit, held unrounded.
  const ArmTorque* worst = nullptr;
  bool pass = true, legs = false, pair = false;
  std::string not_gated, leg_text;
  for (const ArmTorque& a : arms) {
    if (!a.gated) {
      not_gated += (not_gated.empty() ? "" : ", ") + a.arm + " (" + a.model + ")";
      continue;
    }
    pair = pair || a.pair_limit;
    if (a.leg_segments > 0) {
      legs = true;
      const bool holds = std::max(a.leg_exact, a.leg_ratio) <= a.leg_limit;
      pass = pass && holds;
      char b[160];
      std::snprintf(b, sizeof(b), "%s%s %s %.4f %s %.2f (step %d, bay %d, %d legs)", leg_text.empty() ? "" : ", ",
                    a.arm.c_str(), a.leg_axis.c_str(), a.leg_ratio, holds ? "<=" : ">", a.leg_limit, a.leg_step, a.leg_bay, a.leg_segments);
      leg_text += b;
    }
    if (a.segments == 0) continue;
    pass = pass && std::max(a.exact, a.ratio) <= a.limit;
    if (worst == nullptr || a.exact - a.limit > worst->exact - worst->limit) worst = &a;
  }
  char buf[96];
  if (worst != nullptr) {
    g.figure = worst->ratio;
    g.limit = worst->limit;
    std::snprintf(buf, sizeof(buf), "%.4f against its limit %.2f", worst->ratio, worst->limit);
    g.basis = "worst |torque| over the motor's limit against the arm's limit, inverse dynamics "
              "along every segment of the plan's bays: " + worst->arm + " " + worst->axis +
              ", step " + std::to_string(worst->step) + " (bay " + std::to_string(worst->bay) +
              ", " + worst->segment + "), " + buf;
  } else {
    g.basis = "no arm with motor torque limits moves in the plan";
  }
  g.basis += not_gated.empty() ? "; every arm gated"
                               : "; not gated (no motor torque limits in their models): " +
                                     not_gated;
  g.basis += std::string("; ") + kTorqueLimitBasis;
  if (pair) g.basis += std::string("; ") + kTorqueLimitPairBasis;
  if (legs) g.basis += std::string("; ") + kLegToppLimitBasis + "; time-optimal legs: " + leg_text;
  g.pass = pass;
  return g;
}

std::string TorqueText(const std::vector<ArmTorque>& arms) {
  std::string out =
      "# motor torque by arm: worst |force| over the motor's limit, inverse dynamics along "
      "every segment of the plan, against the arm's limit (layout/scorecard.md, \"The motor "
      "torque gate\")\n";
  size_t width = 0;
  for (const ArmTorque& a : arms) width = std::max(width, a.arm.size());
  for (const ArmTorque& a : arms) {
    out += "  " + a.arm + std::string(width - a.arm.size() + 2, ' ');
    if (!a.gated) {
      out += "not gated: " + a.why + "\n";
      continue;
    }
    char buf[64];
    std::snprintf(buf, sizeof(buf), "%.4f %s %.2f", a.ratio,
                  std::max(a.exact, a.ratio) <= a.limit ? "<=" : "> ", a.limit);
    out += std::string(buf) + " " + a.axis + ", step " + std::to_string(a.step) + " (bay " +
           std::to_string(a.bay) + ", " + a.segment + "), over " +
           std::to_string(a.segments) + " segments\n";
    if (a.leg_segments == 0) continue;
    std::snprintf(buf, sizeof(buf), "%.4f %s %.2f", a.leg_ratio,
                  std::max(a.leg_exact, a.leg_ratio) <= a.leg_limit ? "<=" : "> ", a.leg_limit);
    out += "  " + std::string(width + 2, ' ') + std::string(buf) + " " + a.leg_axis + ", step " +
           std::to_string(a.leg_step) + " (bay " + std::to_string(a.leg_bay) + "), over " +
           std::to_string(a.leg_segments) + " time-optimal legs (task 268)\n";
  }
  return out;
}

}  // namespace cell::layout
