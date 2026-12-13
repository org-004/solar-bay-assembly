// Purpose: Describe how the cell viewer replaces the rover’s collision boxes with a detailed
// drawing that follows the tube as it moves. The simulation keeps using the original boxes.
//
// The layout's model keeps its checked rover boxes (rover_body,
// rover_mast_<k>, rover_saddle_<k>, rover_cheek_<k>_*, rover_wheel_*; layout/layout_rover.h;
// geoms holder_<box> in the model)
// untouched, so every check, row and figure stays what it is. In the viewer's
// scene only, after each update, those boxes are not drawn and the look is
// drawn in their place: its chassis on rover_body's footprint and height, its
// masts and cradles at each saddle, the cradle at the tube's axis over it, so
// that the masts follow the tube's height through the plan. The track,
// wheelbase, ground clearance and steer lock are the envelope's
// (interfaces/rover_envelope.json, read from $ENVELOPE_PATH or that path
// from the working directory); the wheel is the checked wheel boxes' (the
// envelope's tyre), or the look's on a cell without them.
#ifndef LAYOUT_VIEW_ROVER_H_
#define LAYOUT_VIEW_ROVER_H_

#include <string>
#include <vector>

#include <mujoco/mujoco.h>

#include "viewer/rover_look.h"

namespace cell::layout {

class RoverPicture {
 public:
  // Finds the rover's checked boxes in `model`. A model with no rover_body
  // (no rover, or the portal) gives an inactive picture that draws nothing.
  // Throws when the envelope cannot be read.
  explicit RoverPicture(const mjModel& model);

  bool active() const { return body_ >= 0; }
  // The look's dimensions at this model's rover (the masts' Y as the model
  // stands, from rover_body's centre).
  const rover_look::Dims& dims() const { return dims_; }
  // The model's geoms the picture hides.
  const std::vector<int>& hidden() const { return hidden_; }

  // Takes the rover's boxes out of `scene` (just updated from model and
  // data) and adds the look's shapes in the order rover_look::Rover gives
  // them. Each added geom is marked as rover_body's (objtype mjOBJ_GEOM), so
  // that a dressing (layout/view/view_dress.h) hides or moves it with the rover.
  // Shapes past the scene's capacity are dropped.
  void Draw(const mjModel& model, const mjData& data, mjvScene* scene) const;

 private:
  struct Mast {
    int saddle = -1, cheek = -1;
  };
  int body_ = -1;
  std::vector<Mast> masts_;
  std::vector<int> hidden_;
  rover_look::Dims dims_;
};

}  // namespace cell::layout

#endif  // LAYOUT_VIEW_ROVER_H_
