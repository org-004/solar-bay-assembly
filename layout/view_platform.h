// The cell's two platforms in the layout viewer drawn as they are to be built
// (picture only): run 325's steel skid as the mass rows count it
// (rover_cell/mass/rows.csv, category "skid"), each arm's fabricated pedestal,
// the rivet presenters, the rail magazine and the controls on each platform.
//
// The layout's model keeps its checked shapes (the flat racks'
// flat_rack_<a|b>_* members, the items' boxes) untouched, so every check, row
// and figure stays what it is. In the viewer's scene only, after each update,
// the flat racks' members and the boxes of the items drawn here are not drawn,
// and the shapes of this file are drawn in their place:
//
// - The skid (325, the rows' members): two W14x26 runners on shim packs, the
//   deck at the racks' deck height (0.370 m); a pair of cross members under
//   each pedestal (W14x30 under a KR 210, W8x10 under a KR 20, W6x9 under a
//   KR 10), W12x26 end headers, a W6x9 grating support wherever members are
//   more than 1.2 m apart; flush aluminium bar grating, L3x3 edge angles,
//   sled-nosed runner ends with a padeye, six levelling jacks backed off.
// - A pedestal on each pedestal item's box: base plate on the cross members,
//   the rows' square hollow section, gussets, the top plate at the arm's base.
// - A rivet presenter: a grey box bolted to the skid, in its checked box.
// - The rail magazine's lanes: walled boxes in the stock's colour, open at the
//   top, where each presents its top rail at the stock's pick place.
// - The controls (picture only, not checked: see kControls in the .cc): on
//   each platform a stand with the rows' controllers (KR C5, KR C5 micro, the
//   nutrunners' controllers), the power distribution and cell enclosures, an
//   e-stop and a stack light at the end away from the platform's module arm.
//
// Each added geom is marked as one of the model's geoms (objtype mjOBJ_GEOM):
// a skid's or a stand's shapes as its rack's deck, a pedestal's as its item
// box, so that a dressing (layout/view_dress.h) hides or moves them with what
// they stand on.
#ifndef LAYOUT_VIEW_PLATFORM_H_
#define LAYOUT_VIEW_PLATFORM_H_

#include <array>
#include <string>
#include <vector>

#include <mujoco/mujoco.h>

#include "layout/layout.h"

namespace cell::layout {

class PlatformPicture {
 public:
  // Finds the racks' members, the pedestals' and presenters' boxes and the
  // arms in `model` (the model of `layout`) and builds the fixed shapes. A
  // model without flat racks gives an inactive picture that draws nothing.
  PlatformPicture(const Layout& layout, const mjModel& model);

  bool active() const { return !fixed_.empty(); }
  // The model's geoms the picture hides.
  const std::vector<int>& hidden() const { return hidden_; }
  // The fixed shapes (skid, pedestals, presenters, magazine, controls).
  const std::vector<mjvGeom>& fixed() const { return fixed_; }

  // What the picture draws outside every checked box: each controls stand
  // with its stack light, as a box (lower and upper corners, world). viewer_layout
  // --unchecked-items prints them as layout items, so that a copy of the
  // layout with them can be checked (docs/rover-cell-look/README.md).
  struct Unchecked {
    std::string name;
    std::array<double, 3> lo, hi;
  };
  const std::vector<Unchecked>& unchecked() const { return unchecked_; }

  // Takes the hidden geoms out of `scene` (just updated from model and data)
  // and adds the fixed shapes. Shapes past the scene's capacity are dropped.
  void Draw(const mjModel& model, const mjData& data, mjvScene* scene) const;

 private:
  std::vector<mjvGeom> fixed_;
  std::vector<int> hidden_;
  std::vector<Unchecked> unchecked_;
};

}  // namespace cell::layout

#endif  // LAYOUT_VIEW_PLATFORM_H_
