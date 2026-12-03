#include "rover_cell/tube_reach.h"

namespace cell::rover_cell {

bool TubeAxisReachable(const interfaces::RoverEnvelope& envelope, double height) {
  const double low = envelope.value("tube_axis_height_min");
  const double high = envelope.value("tube_axis_height_max");
  return height >= low && height <= high;
}

}  // namespace cell::rover_cell
