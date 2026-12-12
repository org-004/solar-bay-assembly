// The next bay's shapers from the sensed site; see site_shapers.h.
#include "field_placement/site_shapers.h"

#include <algorithm>

#include "field_placement/placement_run.h"

namespace cell::field_placement {
namespace {

using Row = double[kModelTyres];

// placement_sweep --modes at kModelTyreK (task 396; tyres' zeta TyreZetaFor):
// the rover's roll (tyre_roll), surge (tyre_y), bounce (tyre_z), the
// overhangs opposite in the world and the bay's first bending.
struct ModelRings {
  Row across, along, bounce, overhang, bay;
};
constexpr ModelRings kNine = {{1.029, 1.173, 1.252, 1.313, 1.358, 1.422, 1.520, 1.579, 1.634, 1.688,
                               1.724, 1.773, 1.836, 1.926},
                              {2.288, 2.391, 2.500, 2.667, 2.668, 2.837, 2.917, 2.989, 3.067, 3.151,
                               3.200, 3.261, 3.321, 3.441},
                              {2.737, 2.985, 3.084, 3.312, 3.420, 3.624, 3.712, 3.914, 3.989, 4.176,
                               4.227, 4.350, 4.338, 4.640},
                              {2.547, 2.519, 2.571, 2.732, 2.738, 2.727, 2.730, 2.747, 2.769, 2.791,
                               2.899, 2.908, 2.918, 2.937},
                              {6.438, 6.444, 6.443, 6.467, 6.461, 6.476, 6.502, 6.526, 6.540, 6.548,
                               6.706, 6.690, 6.704, 6.780}};
// The 8-module bay (--bay 8); its bending and its slide are the 9's figures,
// as on its tables (placement_run.cc's ShaperModesFor).
constexpr ModelRings kEight = {{1.058, 1.205, 1.284, 1.347, 1.394, 1.459, 1.558, 1.616, 1.673,
                                1.696, 1.764, 1.816, 1.879, 1.973},
                               {2.141, 2.321, 2.438, 2.544, 2.644, 2.738, 2.822, 2.895, 3.002,
                                3.055, 3.061, 3.112, 3.204, 3.297},
                               {2.734, 2.916, 3.078, 3.255, 3.363, 3.463, 3.557, 4.138, 4.263,
                                4.363, 4.520, 4.634, 4.778, 5.032},
                               {3.135, 3.143, 3.153, 3.095, 3.262, 3.309, 3.352, 3.390, 3.422,
                                3.447, 3.423, 3.429, 3.434, 3.439},
                               {6.438, 6.444, 6.443, 6.467, 6.461, 6.476, 6.502, 6.526, 6.540,
                                6.548, 6.706, 6.690, 6.704, 6.780}};

// Piecewise linear y(x) over increasing xs, clamped at the ends.
double Interp(double x, const double* xs, const double* ys, int n) {
  if (x <= xs[0]) return ys[0];
  for (int i = 1; i < n; ++i)
    if (x <= xs[i]) return ys[i - 1] + (x - xs[i - 1]) / (xs[i] - xs[i - 1]) * (ys[i] - ys[i - 1]);
  return ys[n - 1];
}

// The ring-down at k, shifted onto the tables' figures (t at kTableTyres).
double OnTables(double k, const Row& ring, const double (&t)[3]) {
  const double r = Interp(k, kModelTyreK, ring, kModelTyres);
  const double shift[3] = {t[0] - Interp(kTableTyres[0], kModelTyreK, ring, kModelTyres),
                           t[1] - Interp(kTableTyres[1], kModelTyreK, ring, kModelTyres),
                           t[2] - Interp(kTableTyres[2], kModelTyreK, ring, kModelTyres)};
  return r + Interp(k, kTableTyres, shift, 3);
}

}  // namespace

double SensedTyreK(const SiteSense& site) {
  return Interp(site.pitch.hz, kModelPitchHz, kModelTyreK, kModelTyres);
}

double SensedTyreZeta(const SiteSense& site) {
  constexpr double sensed[3] = {0.05, 0.105, 0.15}, tyre[3] = {0.05, 0.10, 0.14};
  return Interp(site.roll.zeta, sensed, tyre, 3);
}

ShaperModes ModelShaperModes(double k, double zeta, const BayFigures& bay) {
  const bool nine = bay.CgOffset() == 0.0 && bay.modules == 9;
  const ModelRings& m = nine ? kNine : kEight;
  ShaperModes t[3];
  for (int i = 0; i < 3; ++i) t[i] = ShaperModesFor(kTableTyres[i], bay);
  auto table = [&](double ShaperModes::* f, double (&out)[3]) {
    for (int i = 0; i < 3; ++i) out[i] = t[i].*f;
  };
  double a[3];
  ShaperModes s = t[1];
  table(&ShaperModes::across_hz, a), s.across_hz = OnTables(k, m.across, a);
  table(&ShaperModes::along_hz, a), s.along_hz = OnTables(k, m.along, a);
  table(&ShaperModes::bounce_hz, a), s.bounce_hz = OnTables(k, m.bounce, a);
  table(&ShaperModes::overhang_hz, a), s.overhang_hz = OnTables(k, m.overhang, a);
  table(&ShaperModes::bay_hz, a), s.bay_hz = OnTables(k, m.bay, a);
  table(&ShaperModes::yaw_hz, a), s.yaw_hz = Interp(k, kTableTyres, a, 3);
  table(&ShaperModes::slide_hz, a), s.slide_hz = OnTables(k, kNine.along, a);
  s.tyre_zeta = s.lo_zeta = zeta;
  return s;
}

ShaperModes SensedShaperModes(const SiteSense& site, const BayFigures& bay) {
  return ModelShaperModes(SensedTyreK(site), SensedTyreZeta(site), bay);
}

}  // namespace cell::field_placement
