// Purpose: Fit the shared rover drawing to the cell model. Use the chassis footprint, wheel
// dimensions and moving tube supports to position the visible parts during playback.

#include "layout/view/view_rover.h"

#include <cmath>
#include <cstdlib>
#include <map>
#include <string>

#include "interfaces/rover_envelope.h"
#include "layout/layout_rover.h"

namespace cell::layout {
namespace {

bool StartsWith(const std::string& s, const std::string& prefix) {
  return s.compare(0, prefix.size(), prefix) == 0;
}

// world = R local, R row-major.
void Rotate(const mjtNum* r, const double* v, mjtNum* out) {
  for (int i = 0; i < 3; ++i) out[i] = r[3 * i] * v[0] + r[3 * i + 1] * v[1] + r[3 * i + 2] * v[2];
}

}  // namespace

RoverPicture::RoverPicture(const mjModel& model) {
  std::map<int, Mast> masts;
  int wheel = -1;
  for (int g = 0; g < model.ngeom; ++g) {
    const char* raw = mj_id2name(&model, mjOBJ_GEOM, g);
    if (raw == nullptr) continue;
    // The model names the holder's boxes "holder_<box>" (layout/layout_model.cc).
    std::string name = raw;
    if (!StartsWith(name, "holder_rover_")) continue;
    name = name.substr(7);
    if (name == "rover_body") {
      body_ = g;
    } else if (StartsWith(name, "rover_saddle_")) {
      masts[std::atoi(name.c_str() + 13)].saddle = g;
    } else if (StartsWith(name, "rover_cheek_") && name.size() > 4 &&
               name.compare(name.size() - 4, 4, "_pos") == 0) {
      masts[std::atoi(name.c_str() + 12)].cheek = g;
    } else if (StartsWith(name, "rover_wheel_")) {
      wheel = g;
    } else if (!StartsWith(name, "rover_mast_") && !StartsWith(name, "rover_cheek_")) {
      continue;
    }
    hidden_.push_back(g);
  }
  if (body_ < 0) {
    hidden_.clear();
    return;
  }
  for (const auto& [k, m] : masts) {
    if (m.saddle >= 0 && m.cheek >= 0) masts_.push_back(m);
  }
  const char* path = std::getenv("ENVELOPE_PATH");
  const interfaces::RoverEnvelope env = interfaces::RoverEnvelope::Load(
      path != nullptr && path[0] != '\0' ? path : "interfaces/rover_envelope.json");
  const mjtNum* size = model.geom_size + 3 * body_;
  dims_.width = 2.0 * size[0];
  dims_.length = 2.0 * size[1];
  dims_.body_top = 2.0 * size[2];  // the checked box stands on the floor
  dims_.body_bottom = env.value("ground_clearance");
  dims_.track = env.value("track");
  dims_.wheelbase = env.value("wheelbase");
  dims_.steer_lock = env.value("steering_lock");
  // The wheel the checker checks (rover_wheel_*: the envelope's tyre),
  // else, for a cell without them, the look's.
  dims_.wheel_radius = wheel >= 0 ? model.geom_size[3 * wheel + 2] : rover_look::kWheelRadius;
  dims_.wheel_half_width = wheel >= 0 ? model.geom_size[3 * wheel] : rover_look::kWheelHalfWidth;
  // The saddles and the body are in one body (the holder): their Y apart.
  for (const Mast& m : masts_) {
    dims_.mast_y.push_back(model.geom_pos[3 * m.saddle + 1] - model.geom_pos[3 * body_ + 1]);
  }
}

void RoverPicture::Draw(const mjModel& model, const mjData& data, mjvScene* scene) const {
  if (!active()) return;
  std::vector<char> hide(model.ngeom, 0);
  for (int g : hidden_) hide[g] = 1;
  int category = mjCAT_STATIC, kept = 0;
  for (int i = 0; i < scene->ngeom; ++i) {
    const mjvGeom& g = scene->geoms[i];
    if (g.objtype == mjOBJ_GEOM && g.objid >= 0 && g.objid < model.ngeom && hide[g.objid] != 0) {
      if (g.objid == body_) category = g.category;
      continue;
    }
    scene->geoms[kept++] = g;
  }
  scene->ngeom = kept;

  const mjtNum* rot = data.geom_xmat + 9 * body_;
  const mjtNum* centre = data.geom_xpos + 3 * body_;
  const double half_up[3] = {0.0, 0.0, model.geom_size[3 * body_ + 2]};
  mjtNum ground[3];
  Rotate(rot, half_up, ground);
  for (int i = 0; i < 3; ++i) ground[i] = centre[i] - ground[i];

  auto add = [&](const rover_look::Shape& s, const mjtNum* origin) {
    if (scene->ngeom >= scene->maxgeom) return;
    // The shape's own axes in the frame (row-major, frame = A own), then the world's.
    mjtNum a[9] = {1, 0, 0, 0, 1, 0, 0, 0, 1};
    if (s.axis == 'x') {
      const mjtNum m[9] = {0, 0, 1, 1, 0, 0, 0, 1, 0};
      mju_copy(a, m, 9);
    } else if (s.axis == 'y') {
      const mjtNum m[9] = {0, 1, 0, 0, 0, 1, 1, 0, 0};
      mju_copy(a, m, 9);
    }
    mjtNum mat[9], pos[3], size[3];
    mju_mulMatMat(mat, rot, a, 3, 3, 3);
    Rotate(rot, s.pos.data(), pos);
    for (int i = 0; i < 3; ++i) pos[i] += origin[i], size[i] = s.size[i];
    const std::array<float, 4> rgba = rover_look::ColourOf(s.material);
    mjvGeom* g = scene->geoms + scene->ngeom;
    mjv_initGeom(g, s.kind == rover_look::Kind::kCylinder ? mjGEOM_CYLINDER : mjGEOM_BOX, size, pos,
                 mat, rgba.data());
    if (s.material == rover_look::Material::kBody || s.material == rover_look::Material::kMast) {
      g->specular = 0.3f;
    }
    g->objtype = mjOBJ_GEOM;
    g->objid = body_;
    g->category = category;
    ++scene->ngeom;
  };
  for (const rover_look::Shape& s : rover_look::Wheels(dims_)) add(s, ground);
  for (const rover_look::Shape& s : rover_look::Chassis(dims_)) add(s, ground);
  for (const Mast& m : masts_) {
    // The tube's radius from the cheek's place, its axis over the saddle.
    const mjtNum* saddle = data.geom_xpos + 3 * m.saddle;
    const mjtNum* cheek = data.geom_xpos + 3 * m.cheek;
    double apart = 0.0;
    for (int i = 0; i < 3; ++i)
      apart += rot[3 * i] * (cheek[i] - saddle[i]);  // along the rover's X
    const double radius = std::abs(apart) - kRoverCheekGap - kRoverCheekWidth / 2.0;
    const double up[3] = {0.0, 0.0, model.geom_size[3 * m.saddle + 2] + kRoverSaddleGap + radius};
    mjtNum axis[3];
    Rotate(rot, up, axis);
    for (int i = 0; i < 3; ++i) axis[i] += saddle[i];
    for (const rover_look::Shape& s : rover_look::Cradle(radius)) add(s, axis);
  }
}

}  // namespace cell::layout
