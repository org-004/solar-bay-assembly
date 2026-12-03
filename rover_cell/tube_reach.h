// Whether the rover can hold a tube at a given height: the first figure the
// rover cell takes from the shared envelope (interfaces/rover_envelope.json).
//
// The rover holds a tube whose axis lies between tube_axis_height_min and
// tube_axis_height_max above the ground. While the owner has not set those
// figures the answer is not known, and TubeAxisReachable throws
// interfaces::NotSet rather than guess. It is small on purpose: it proves
// that a program's directory builds as a package of its own and uses
// interfaces/ (ADR 0026).
#ifndef ROVER_CELL_TUBE_REACH_H_
#define ROVER_CELL_TUBE_REACH_H_

#include "interfaces/rover_envelope.h"

namespace cell::rover_cell {

// Whether a tube axis `height` metres above the ground is within the rover's
// range, ends included. Throws interfaces::NotSet while either end of the
// range is not set.
bool TubeAxisReachable(const interfaces::RoverEnvelope& envelope, double height);

}  // namespace cell::rover_cell

#endif  // ROVER_CELL_TUBE_REACH_H_
