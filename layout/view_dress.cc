#include "layout/view_dress.h"

#include <cstdio>
#include <fstream>
#include <set>
#include <sstream>

#include <nlohmann/json.hpp>

namespace cell::layout {
namespace {

using nlohmann::json;

bool Fail(std::string* error, const std::string& what) {
  if (error != nullptr) *error = what;
  return false;
}

template <size_t N, typename T>
bool ReadArray(const json& j, const std::string& path, std::array<T, N>* out,
               std::string* error) {
  if (!j.is_array() || j.size() != N) {
    return Fail(error, path + ": " + std::to_string(N) + " numbers");
  }
  for (size_t i = 0; i < N; ++i) {
    if (!j[i].is_number()) return Fail(error, path + ": " + std::to_string(N) + " numbers");
    (*out)[i] = j[i].get<T>();
  }
  return true;
}

bool KnownKeys(const json& j, const std::string& path, const std::set<std::string>& keys,
               std::string* error) {
  if (!j.is_object()) return Fail(error, path + ": an object");
  for (const auto& item : j.items()) {
    if (keys.count(item.key()) == 0) return Fail(error, path + ": unknown key " + item.key());
  }
  return true;
}

}  // namespace

bool ReadDressing(const std::string& path, Dressing* dressing, std::string* error) {
  std::ifstream in(path);
  if (!in) return Fail(error, "cannot read " + path);
  std::stringstream text;
  text << in.rdbuf();
  const json j = json::parse(text.str(), nullptr, /*allow_exceptions=*/false);
  if (j.is_discarded()) return Fail(error, path + ": not JSON");
  if (!KnownKeys(j, path, {"about", "hide_bodies", "hide_model", "moves", "geoms"}, error)) {
    return false;
  }
  *dressing = Dressing();
  for (const json& b : j.value("hide_bodies", json::array())) {
    if (!b.is_string()) return Fail(error, path + ": hide_bodies holds names");
    dressing->hide_bodies.push_back(b.get<std::string>());
  }
  dressing->hide_model = j.value("hide_model", false);
  for (const json& m : j.value("moves", json::array())) {
    const std::string at = path + ": moves";
    if (!KnownKeys(m, at, {"x_min", "x_max", "offset"}, error)) return false;
    DressMove move;
    move.x_min = m.value("x_min", 0.0);
    move.x_max = m.value("x_max", 0.0);
    if (!ReadArray<3>(m.value("offset", json()), at + " offset", &move.offset, error)) return false;
    dressing->moves.push_back(move);
  }
  const std::pair<const char*, int> kTypes[] = {{"box", mjGEOM_BOX},
                                                {"cylinder", mjGEOM_CYLINDER},
                                                {"capsule", mjGEOM_CAPSULE},
                                                {"sphere", mjGEOM_SPHERE},
                                                {"ellipsoid", mjGEOM_ELLIPSOID}};
  for (const json& g : j.value("geoms", json::array())) {
    const std::string at = path + ": geoms";
    if (!KnownKeys(g, at, {"type", "size", "pos", "axis", "rgba", "what"}, error)) return false;
    DressGeom geom;
    const std::string type = g.value("type", std::string("box"));
    bool known = false;
    for (const auto& [name, value] : kTypes) {
      if (type == name) geom.type = value, known = true;
    }
    if (!known) return Fail(error, at + ": unknown type " + type);
    if (!ReadArray<3>(g.value("size", json()), at + " size", &geom.size, error) ||
        !ReadArray<3>(g.value("pos", json()), at + " pos", &geom.pos, error)) {
      return false;
    }
    const std::string axis = g.value("axis", std::string("z"));
    if (axis != "x" && axis != "y" && axis != "z") return Fail(error, at + ": axis x, y or z");
    geom.axis = axis[0];
    if (g.contains("rgba") && !ReadArray<4>(g["rgba"], at + " rgba", &geom.rgba, error)) {
      return false;
    }
    dressing->geoms.push_back(geom);
  }
  return true;
}

void Dress(const Dressing& dressing, const mjModel& model, const mjData& data,
           mjvScene* scene) {
  std::set<int> hidden_bodies;
  for (const std::string& name : dressing.hide_bodies) {
    const int b = mj_name2id(&model, mjOBJ_BODY, name.c_str());
    if (b >= 0) hidden_bodies.insert(b);
  }
  int kept = 0;
  for (int i = 0; i < scene->ngeom; ++i) {
    mjvGeom& g = scene->geoms[i];
    if (g.objtype == mjOBJ_GEOM && g.objid >= 0 && g.objid < model.ngeom &&
        model.geom_type[g.objid] != mjGEOM_PLANE) {
      const int id = g.objid;
      if (dressing.hide_model || hidden_bodies.count(model.geom_bodyid[id]) > 0) continue;
      const double x = data.geom_xpos[3 * id];
      for (const DressMove& m : dressing.moves) {
        if (x >= m.x_min && x < m.x_max) {
          for (int k = 0; k < 3; ++k) g.pos[k] += static_cast<float>(m.offset[k]);
          break;
        }
      }
    }
    scene->geoms[kept++] = g;
  }
  scene->ngeom = kept;
  int dropped = 0;
  for (const DressGeom& d : dressing.geoms) {
    if (scene->ngeom >= scene->maxgeom) {
      ++dropped;
      continue;
    }
    // The geom's own z along the world axis named; x and y follow.
    mjtNum mat[9];
    if (d.axis == 'x') {
      const mjtNum m[9] = {0, 0, 1, 1, 0, 0, 0, 1, 0};
      mju_copy(mat, m, 9);
    } else if (d.axis == 'y') {
      const mjtNum m[9] = {0, 1, 0, 0, 0, 1, 1, 0, 0};
      mju_copy(mat, m, 9);
    } else {
      const mjtNum m[9] = {1, 0, 0, 0, 1, 0, 0, 0, 1};
      mju_copy(mat, m, 9);
    }
    // Model sizes: mjv_initGeom turns (r, half length) and (r) into the
    // scene's (r, r, half length) and (r, r, r) itself.
    mjtNum size[3], pos[3];
    for (int k = 0; k < 3; ++k) size[k] = d.size[k], pos[k] = d.pos[k];
    mjvGeom* g = scene->geoms + scene->ngeom;
    mjv_initGeom(g, d.type, size, pos, mat, d.rgba.data());
    g->category = mjCAT_DECOR;
    ++scene->ngeom;
  }
  static bool warned = false;
  if (dropped > 0 && !warned) {
    std::fprintf(stderr, "dressing: %d geoms past the scene's %d dropped\n", dropped,
                 scene->maxgeom);
    warned = true;
  }
}

}  // namespace cell::layout
