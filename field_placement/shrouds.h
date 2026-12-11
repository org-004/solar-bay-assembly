// Task 486: the sun shrouds of task 441 on the scene's carriage. J at the
// joint end (a trough under the tubes with a cap over the module slot on
// posts, three P1 skirts and a P1 tray) and F at the far saddle (a hood with
// a slotted floor on a boom and slide rail), each a body on the carriage
// with the envelope's mass (shroud_joint_mass, shroud_far_mass), and their
// rigid parts as boxes for C16 (shroud_clearance.h). The geometry is 441's
// (docs/field-placement-joint-shroud/ on branch org/441-design-the-sun-shroud-at,
// da43d38, shroud.py's J and far_parts), in the carriage's frame: x across
// (+ the aisle), y along the bay from its near (leading) end toward its far
// end, z up from the carried axis.
#ifndef FIELD_PLACEMENT_SHROUDS_H_
#define FIELD_PLACEMENT_SHROUDS_H_

#include <string>
#include <vector>

#include "field_placement/bay_figures.h"
#include "field_placement/placement_math.h"

namespace cell::field_placement {

// When a part is out: kAlways from the entry to release, kSkirt only from
// the end of the entry's motion through P1 (rolled up with P2, 441 R1).
enum class ShroudWhen { kAlways, kSkirt };

struct ShroudPart {
  std::string name;
  char shroud;      // 'J' or 'F'
  ShroudWhen when;
  Vec3 lo, hi;      // m, the box's corners in the carriage's frame
};

// 441's J: y from the placed end's face at the hand-over, which stands
// kShroudGap short of the carried near end (441's frames: 0.1708 m for the
// 9, 0.1711 for the 8; kArrivalGap 0.170 and the bay's droop).
inline constexpr double kShroudGap = 0.171;

// The parts of both shrouds for `bay` in the carriage's frame.
std::vector<ShroudPart> ShroudParts(const BayFigures& bay);

// Mass (kg), centre (carriage frame) and inertia about the carriage's
// origin: pitch (about x), roll (about y) and yaw (about z), kg m^2.
struct ShroudMass {
  double mass = 0;
  Vec3 centre;
  double pitch = 0, roll = 0, yaw = 0;
};
// One shroud ('J' or 'F'): the envelope's mass spread evenly over its
// parts' box volumes' centres (ours: the skins, frames and booms are thin).
ShroudMass ShroudMassOf(char shroud, const BayFigures& bay);
// Both.
ShroudMass ShroudsMass(const BayFigures& bay);

// The two bodies on the carriage (MuJoCo XML, inside car_roll): each its
// mass at its centre with its inertia; no geometry that collides.
std::string ShroudsXml(const BayFigures& bay);

}  // namespace cell::field_placement

#endif  // FIELD_PLACEMENT_SHROUDS_H_
