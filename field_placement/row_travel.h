// How long the rover takes to drive from one tube's station to the next
// along a row: the first piece of tube placement in the field.
//
// Each leg between successive stations is a rest-to-rest trapezoid within a
// speed and an acceleration limit (core/profile.h, the same profile the arm
// uses). The limits are arguments: the rover's speeds come from
// interfaces/rover_envelope.json (speed_travel, accel_travel). It is small on
// purpose: it proves that a program's directory builds as a package of its
// own and uses an allowed group of src/ (ADR 0026).
#ifndef FIELD_PLACEMENT_ROW_TRAVEL_H_
#define FIELD_PLACEMENT_ROW_TRAVEL_H_

#include <optional>
#include <vector>

namespace cell::field_placement {

// The time, in seconds, to drive through `stations` (positions along the
// row, in metres, in the order visited), stopping at each. Zero for fewer
// than two stations. Nothing when a limit is not positive and finite or a
// station is not finite.
std::optional<double> RowTravelTime(const std::vector<double>& stations, double max_speed,
                                    double max_acceleration);

}  // namespace cell::field_placement

#endif  // FIELD_PLACEMENT_ROW_TRAVEL_H_
