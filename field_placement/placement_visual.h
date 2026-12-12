// Task 189: the placement scene's geometry for the picture only, added to
// placement_model.h's XML when ModelSettings::visual is set (never in a run's
// own scene): the bays' tubes, rails and modules along the bodies that carry
// them, the rover's body, wheels, masts and cradles, the piles under the
// saddles, the ground, lights and the offscreen buffer. Every geom here has
// contype and conaffinity 0 and mass 0, in bodies that state their inertia,
// and none adds a body or a joint: the scene's physics and its qpos are the
// same with or without it. Sizes the scene does not set are ours (a
// picture's): a rail 1.1 x 0.06 x 0.05 m on the tube's top, a module 2.382 x
// 1.134 x 0.035 m (parts.md) on the rails, a pile 0.15 x 0.10 m. The rover
// (its colours, chassis, wheels, masts and cradles) is the shared look's,
// viewer/rover_look.h (task 432), at this scene's dimensions.
#ifndef FIELD_PLACEMENT_PLACEMENT_VISUAL_H_
#define FIELD_PLACEMENT_PLACEMENT_VISUAL_H_

#include <string>

#include "field_placement/bay_figures.h"
#include "field_placement/placement_math.h"
#include "viewer/rover_look.h"

namespace cell::field_placement {

// <visual> (the offscreen buffer's size, shadows) and the assets (the
// skybox, materials).
std::string VisualHeadXml();
std::string VisualAssetXml();

// A bay's tube, rails and modules whose places lie in [lo, hi) metres from its
// plain end, in a body whose origin is `origin` metres from it along the
// body's +Y (the bay's axis toward its neck). The tube is drawn from the plain
// end to `tube_end`; past it, when `neck` is set, the bay's own neck (the new
// bay's far end; the placed bay's neck is the joint model's).
std::string BayVisualXml(const BayFigures& bay, double tube_end, bool neck, double origin,
                         double lo, double hi);

// Task 432: the rover's look (viewer/rover_look.h) at this scene's
// dimensions: its body (rover_machine.h's width, length, ground clearance and
// height), the envelope's track, wheelbase and steer lock, the look's wheel,
// the masts at -/+ HoldHalfSpan(). The three below draw it.
rover_look::Dims RoverLookDims();
// The rover's wheels in the drive's body (on the ground, along its heading).
std::string RoverWheelsXml();
// The rover's body and the masts' fixed stages in the body on the tyres.
std::string RoverBodyXml();
// The cradles under the tube at -/+ HoldHalfSpan() and the masts' moving
// stages below them, in the carriage's body (its origin on the tube's axis).
std::string CradlesXml();
// The ground and the piles under the saddles' seats (their tops kSeatAboveTop
// below the seats), and the scene's lights.
std::string WorldVisualXml(Vec3 seat_a, Vec3 seat_b, double seat_above_top);

}  // namespace cell::field_placement

#endif  // FIELD_PLACEMENT_PLACEMENT_VISUAL_H_
