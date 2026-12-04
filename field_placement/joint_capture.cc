// R1: the joint alone; see joint_capture.h.
#include "field_placement/joint_capture.h"

#include <algorithm>
#include <cmath>
#include <cstdio>
#include <string>

#include <mujoco/mujoco.h>

#include "field_placement/joint_model.h"
#include "core/mj_handles.h"

namespace cell::field_placement {
namespace {

constexpr double kEndMass = 20.0;           // kg (ours)
constexpr double kLateralStiffness = 45.6e3;  // N/m (ours, 3EI/L^3 at 3.02 m)
constexpr double kSpeed = 0.1;              // m/s
constexpr double kStartGap = 0.010;         // m before the neck's tip
constexpr double kOvertravel = 0.005;       // m past the shoulder
constexpr double kHold = 0.3;               // s

std::string SceneXml(double clearance, double lead_in, double offset) {
  const double y0 = kNeckLength + kStartGap;
  const double damping = 2.0 * 0.3 * std::sqrt(kLateralStiffness * kEndMass);
  std::string xml =
      "<mujoco model=\"joint_capture\">\n"
      "<option timestep=\"0.0005\" integrator=\"implicitfast\" cone=\"elliptic\" "
      "gravity=\"0 0 0\"/>\n<asset>" +
      NeckAssetXml("leadin", clearance, lead_in) + "</asset>\n<worldbody>\n";
  xml += NeckGeomsXml("placed", 0.0, clearance, lead_in, "leadin",
                      "contype=\"1\" conaffinity=\"2\"");
  char body[1024];
  std::snprintf(body, sizeof(body),
                "<body name=\"end\" pos=\"%.7f %.7f 0\">\n"
                "<joint name=\"x\" type=\"slide\" axis=\"1 0 0\" stiffness=\"%.1f\" "
                "damping=\"%.2f\"/>\n"
                "<joint name=\"z\" type=\"slide\" axis=\"0 0 1\" stiffness=\"%.1f\" "
                "damping=\"%.2f\"/>\n"
                "<joint name=\"y\" type=\"slide\" axis=\"0 1 0\" damping=\"0\"/>\n"
                "<inertial pos=\"0 0.08 0\" mass=\"%.2f\" diaginertia=\"0.1 0.1 0.1\"/>\n",
                offset, y0, kLateralStiffness, damping, kLateralStiffness, damping,
                kEndMass);
  xml += body;
  xml += BoreGeomsXml("end", 0.0, "contype=\"2\" conaffinity=\"1\"");
  std::snprintf(body, sizeof(body),
                "</body>\n</worldbody>\n<actuator>\n"
                "<position name=\"push\" joint=\"y\" kp=\"2e6\" kv=\"4e3\" "
                "forcerange=\"%.1f %.1f\" forcelimited=\"true\" ctrlrange=\"-1 1\"/>\n"
                "</actuator>\n</mujoco>\n",
                -kInsertForceLimit, kInsertForceLimit);
  xml += body;
  return xml;
}

}  // namespace

Insertion InsertAtOffset(double clearance, double lead_in, double offset) {
  Insertion out;
  char error[1000] = "";
  mjSpec* spec = mj_parseXMLString(SceneXml(clearance, lead_in, offset).c_str(), nullptr,
                                   error, sizeof(error));
  if (spec == nullptr) {
    std::fprintf(stderr, "joint_capture: %s\n", error);
    return out;
  }
  ModelPtr model(mj_compile(spec, nullptr));
  mj_deleteSpec(spec);
  if (!model) return out;
  DataPtr data = MakeData(*model);
  const double y0 = kNeckLength + kStartGap;
  const double travel = y0 + kOvertravel;
  const double t_move = travel / kSpeed;
  const int steps = static_cast<int>((t_move + kHold) / model->opt.timestep);
  for (int i = 0; i < steps; ++i) {
    const double t = data->time;
    // ctrl is the y joint's target, relative to its start.
    data->ctrl[0] = -std::min(travel, kSpeed * t);
    mj_step(model.get(), data.get());
    for (int c = 0; c < data->ncon; ++c) out.penetration = std::max(out.penetration, -data->contact[c].dist);
    out.peak_axial_force = std::max(out.peak_axial_force, std::abs(data->actuator_force[0]));
  }
  // y joint is qpos[2]; the face is at y0 + qpos[2].
  out.face_gap = y0 + data->qpos[2];
  out.inserted = out.face_gap <= kAxialGate;
  return out;
}

Capture MeasureCapture(double clearance, double lead_in) {
  Capture out;
  for (int side = 0; side < 2; ++side) {
    const double sign = side == 0 ? 1.0 : -1.0;
    double good = 0.0;
    double bad = clearance / 2.0 + lead_in + 0.003;
    Insertion centre = InsertAtOffset(clearance, lead_in, 0.0);
    ++out.runs;
    if (!centre.inserted) return out;
    out.penetration = std::max(out.penetration, centre.penetration);
    out.penetration_all = std::max(out.penetration_all, centre.penetration);
    while (bad - good > 1e-5) {
      const double mid = 0.5 * (good + bad);
      const Insertion run = InsertAtOffset(clearance, lead_in, sign * mid);
      ++out.runs;
      out.penetration_all = std::max(out.penetration_all, run.penetration);
      if (run.inserted) {
        good = mid;
        out.penetration = std::max(out.penetration, run.penetration);
      } else {
        bad = mid;
      }
    }
    (side == 0 ? out.capture_plus : out.capture_minus) = good;
  }
  return out;
}

}  // namespace cell::field_placement
