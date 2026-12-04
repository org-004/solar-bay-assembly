#include "field_placement/row_travel.h"

#include <cstddef>

#include "core/profile.h"

namespace cell::field_placement {

std::optional<double> RowTravelTime(const std::vector<double>& stations, double max_speed,
                                    double max_acceleration) {
  double total = 0.0;
  for (std::size_t i = 1; i < stations.size(); ++i) {
    const std::optional<Profile> leg =
        Profile::Trapezoid(stations[i] - stations[i - 1], max_speed, max_acceleration);
    if (!leg) return std::nullopt;
    total += leg->duration();
  }
  if (stations.size() < 2) {
    // Check the limits even when there is nothing to drive.
    if (!Profile::Trapezoid(0.0, max_speed, max_acceleration)) return std::nullopt;
  }
  return total;
}

}  // namespace cell::field_placement
