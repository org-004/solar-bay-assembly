// Task 396: the next bay's shapers on a site between the model's tables,
// from what the rover sensed at its last release there (mode_sense.h), not
// from both tables of the bracket robustly (task 224's RobustShaperModes,
// about +0.8 s a bay at 200 and 400 kN/m and +1.5 s at 400 in `--mix`).
//
// The rover's own model, denser: its unladen pitch after a release (the
// "site:" line of placement_sweep at seed 1) and its laden modes
// (placement_sweep --modes, the ring-downs the tables came from) at 14 tyres,
// 150-500 kN/m. The sensed pitch gives the site's place on that model
// (SensedTyreK, piecewise linear between its tyres); each mode is the model's
// ring-down there, shifted so that at 150, 300 and 500 kN/m it is the table's
// own figure (ShaperModesFor; between them the shift is linear). The yaw,
// which no ring-down fits (3.0-7.3 Hz scatter), is the tables' figure
// interpolated. One ZV a mode, as on a table.
//
// The zeta: 224's interpolation failed on it (at 400 kN/m the across mode was
// shaped for 0.073 where the tyres gave 0.05: ~4 % of the move left ringing).
// The roll's ring-down after the release finds the tyres' zeta (unladen, seed
// 1-3: 0.14-0.15 on 150-224 kN/m tyres of 0.14, 0.10-0.12 on 226-399 of 0.10,
// 0.05-0.06 on 400-500 of 0.05), so the shapers take it from the sensed roll
// (SensedTyreZeta): it maps the model's three sensed figures to the tyres'.
//
// Nothing of the scene is read: the sensed roll and pitch, and the model.
#ifndef FIELD_PLACEMENT_SITE_SHAPERS_H_
#define FIELD_PLACEMENT_SITE_SHAPERS_H_

#include "field_placement/bay_figures.h"
#include "field_placement/mode_sense.h"
#include "field_placement/placement_control.h"

namespace cell::field_placement {

// The model's tyres (N/m) and the unladen pitch it rings at after a release
// on them (Hz; at 150, 300 and 500 kN/m kUnladenPitchHz).
inline constexpr int kModelTyres = 14;
inline constexpr double kModelTyreK[kModelTyres] = {150e3, 175e3, 200e3, 225e3, 250e3,
                                                    275e3, 300e3, 325e3, 350e3, 375e3,
                                                    400e3, 425e3, 450e3, 500e3};
inline constexpr double kModelPitchHz[kModelTyres] = {2.470, 2.605, 2.745, 2.940, 3.130,
                                                      3.245, 3.335, 3.450, 3.555, 3.645,
                                                      3.735, 3.780, 3.850, 4.065};

// The site's tyres as the rover's model places its sensed pitch (N/m),
// clamped to the model's 150-500 kN/m.
double SensedTyreK(const SiteSense& site);
// The tyres' zeta from the sensed roll's ring-down: 0.05 / 0.105 / 0.15
// sensed -> 0.05 / 0.10 / 0.14 (128's zetas), linear between, clamped.
double SensedTyreZeta(const SiteSense& site);
// The model's modes for the bay at tyres k (N/m), one ZV a mode, at zeta.
ShaperModes ModelShaperModes(double k, double zeta, const BayFigures& bay);
// The next bay's shapers from the sensed site: ModelShaperModes at
// SensedTyreK and SensedTyreZeta.
ShaperModes SensedShaperModes(const SiteSense& site, const BayFigures& bay);

}  // namespace cell::field_placement

#endif  // FIELD_PLACEMENT_SITE_SHAPERS_H_
