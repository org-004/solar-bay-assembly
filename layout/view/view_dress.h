// Purpose: Describe the scene changes a picture can request, from moving the layout in the
// frame to adding nearby vehicles. These changes affect only the rendered view.
//
// The layout's model is not changed: the dressing acts on the viewer's scene
// after each update (cell::ViewerHooks::decorate), so every check, row and
// figure of the model stays what it is. A dressing file is JSON:
//
//   {"hide_bodies": ["two_flat_racks_frame"],   model bodies whose geoms
//                                               are not drawn
//    "hide_model": false,                       true: no model geom drawn but
//                                               planes (the floor)
//    "moves": [{"x_min": -20, "x_max": 0,       model geoms whose world centre
//               "offset": [0, 3.1, 0.94]}],     has x in [x_min, x_max) are
//                                               drawn moved by offset (the
//                                               first that matches); planes
//                                               never move
//    "geoms": [{"type": "box", "size": [hx, hy, hz], "pos": [x, y, z],
//               "axis": "z", "rgba": [r, g, b, a]}],
//    "rovers": [{"pos": [x, y, z],              a rover drawn with the rover's
//                "width": w, "length": l,       look (viewer/rover_look.h)
//                "body_bottom": b,              at these dimensions, its
//                "body_top": t, "track": tr,    centre on the ground (or deck)
//                "wheelbase": wb,               at pos, +Y along it; each
//                "steer_lock": rad,             cradle's tube axis tube_axis
//                "mast_y": [y0, y1],            over pos
//                "tube_axis": h,
//                "tube_radius": r}]}
//
// An added geom's type is box, cylinder, capsule, sphere or ellipsoid; its
// size is MuJoCo's (half sizes; a cylinder or capsule radius and half
// length); "axis" (x, y or z, default z) is the world axis its own z lies
// along. tools/video/transport.py writes the dressings of the transport
// pictures (trailers, trucks, skids, rovers, a person) from data; a rover's
// wheel is the look's (rover_look::kWheelRadius), as the cell's viewer draws.

#ifndef LAYOUT_VIEW_DRESS_H_
#define LAYOUT_VIEW_DRESS_H_

#include <array>
#include <string>
#include <vector>

#include <mujoco/mujoco.h>

#include "viewer/rover_look.h"

namespace cell::layout {

struct DressMove {
  double x_min = 0.0, x_max = 0.0;
  std::array<double, 3> offset = {0.0, 0.0, 0.0};
};

struct DressGeom {
  int type = mjGEOM_BOX;
  std::array<double, 3> size = {0.0, 0.0, 0.0};
  std::array<double, 3> pos = {0.0, 0.0, 0.0};
  char axis = 'z';
  std::array<float, 4> rgba = {0.5f, 0.5f, 0.5f, 1.0f};
};

struct DressRover {
  std::array<double, 3> pos = {0.0, 0.0, 0.0};
  rover_look::Dims dims;
  double tube_axis = 0.0, tube_radius = 0.0;
};

struct Dressing {
  std::vector<std::string> hide_bodies;
  bool hide_model = false;
  std::vector<DressMove> moves;
  std::vector<DressGeom> geoms;
  std::vector<DressRover> rovers;
};

// Reads a dressing file. Returns false with *error set on a file that cannot
// be read or a key, type or value it does not know.
bool ReadDressing(const std::string& path, Dressing* dressing, std::string* error);

// Applies `dressing` to `scene`, just updated from (model, data): hides and
// moves the model's geoms and adds the dressing's own. Geoms past the
// scene's capacity are dropped with one line on stderr.
void Dress(const Dressing& dressing, const mjModel& model, const mjData& data, mjvScene* scene);

}  // namespace cell::layout

#endif  // LAYOUT_VIEW_DRESS_H_
